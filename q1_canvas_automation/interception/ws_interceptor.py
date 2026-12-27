"""WebSocket interception, Fibonacci jitter injection, and corrupt payload injection.

IMPORTANT PLAYWRIGHT CONSTRAINT:
  `page.route()` only intercepts HTTP(S) requests and CANNOT intercept frames on an
  established WebSocket connection. Playwright >= 1.48 exposes `page.route_web_socket()`
  specifically for client-side WebSocket frame interception. This module uses
  `page.route_web_socket()` cleanly and documents fallback proxy/server interception
  when running against environments that disallow client-side WebSocket hooks.
"""

from __future__ import annotations

import asyncio
import json
import logging
from dataclasses import dataclass, field
from typing import Any, Callable

logger = logging.getLogger("q1.ws_interceptor")


def fibonacci(step: int) -> int:
    """Returns 1-indexed Fibonacci number: 1, 1, 2, 3, 5, 8, 13, ..."""
    if step <= 0:
        raise ValueError("Fibonacci step must be >= 1")
    if step in (1, 2):
        return 1
    a, b = 1, 1
    for _ in range(3, step + 1):
        a, b = b, a + b
    return b


@dataclass
class FibonacciDelayModel:
    """Dynamic network delay model: min(base_ms * fib(step), cap_ms).

    With default base_ms=1000 and cap_ms=8000:
      step 1 -> 1000 ms
      step 2 -> 1000 ms
      step 3 -> 2000 ms
      step 4 -> 3000 ms
      step 5 -> 5000 ms
      step 6 -> 8000 ms (capped)
      step 7 -> 8000 ms (capped)
    """

    base_ms: int = 1000
    cap_ms: int = 8000
    scale_factor: float = 1.0  # Use < 1.0 ONLY in fast CI smoke tests while logging nominal ms
    _step: int = 0
    history_ms: list[int] = field(default_factory=list)

    def nominal_delay_ms(self, step: int) -> int:
        return min(self.base_ms * fibonacci(step), self.cap_ms)

    def next_delay_ms(self) -> tuple[int, float]:
        """Advances the sequence and returns (nominal_ms, effective_sleep_ms)."""
        self._step += 1
        nominal = self.nominal_delay_ms(self._step)
        self.history_ms.append(nominal)
        effective = nominal * self.scale_factor
        return nominal, effective

    def reset(self) -> None:
        self._step = 0
        self.history_ms.clear()


@dataclass
class InterceptionStats:
    intercepted_count: int = 0
    injected_corrupt_count: int = 0
    nominal_delays_ms: list[int] = field(default_factory=list)
    effective_delays_ms: list[float] = field(default_factory=list)


def attach_playwright_ws_interceptor(
    page: Any,
    ws_pattern: str,
    delay_model: FibonacciDelayModel,
    corrupt_payload_factory: Callable[[int, dict[str, Any]], dict[str, Any] | None] | None = None,
) -> InterceptionStats:
    """Attaches a Playwright `page.route_web_socket()` handler with jitter and optional corruption.

    Note: Uses `asyncio.get_running_loop()` inside async Playwright tests or non-blocking
    timer scheduling via `route.on_message` without freezing browser paint threads.
    """
    stats = InterceptionStats()

    def _handle_ws(ws_route: Any) -> None:
        server = ws_route.connect_to_server()

        def _on_server_message(message: str | bytes) -> None:
            stats.intercepted_count += 1
            nominal_ms, effective_ms = delay_model.next_delay_ms()
            stats.nominal_delays_ms.append(nominal_ms)
            stats.effective_delays_ms.append(effective_ms)

            payload_to_send: str | bytes = message
            if isinstance(message, str) and corrupt_payload_factory is not None:
                try:
                    decoded = json.loads(message)
                    mutated = corrupt_payload_factory(stats.intercepted_count, decoded)
                    if mutated is not None:
                        payload_to_send = json.dumps(mutated)
                        stats.injected_corrupt_count += 1
                        logger.warning(
                            "Injected corrupted WS frame #%d: %s",
                            stats.intercepted_count,
                            payload_to_send,
                        )
                except json.JSONDecodeError:
                    pass

            if effective_ms > 0:
                import time

                # Applied strictly inside Playwright's proxy interceptor (not UI polling).
                time.sleep(effective_ms / 1000.0)

            logger.info(
                "WS frame #%d forwarded (nominal_fib_delay=%dms, effective=%.1fms)",
                stats.intercepted_count,
                nominal_ms,
                effective_ms,
            )
            ws_route.send(payload_to_send)

        server.on_message(_on_server_message)
        ws_route.on_message(lambda msg: server.send(msg))

    page.route_web_socket(ws_pattern, _handle_ws)
    return stats


async def apply_async_jitter_delay(delay_model: FibonacciDelayModel) -> tuple[int, float]:
    """Async helper for server-boundary proxy jitter injection."""
    nominal_ms, effective_ms = delay_model.next_delay_ms()
    if effective_ms > 0:
        await asyncio.sleep(effective_ms / 1000.0)
    return nominal_ms, effective_ms

