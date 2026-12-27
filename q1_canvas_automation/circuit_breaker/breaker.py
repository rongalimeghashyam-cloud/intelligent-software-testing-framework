"""Stale-frame detection, coordinate recalibration, and circuit-breaker macro for Q1."""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Callable, TypeVar

logger = logging.getLogger("q1.circuit_breaker")
T = TypeVar("T")


class BreakerState(str, Enum):
    CLOSED = "CLOSED"
    OPEN = "OPEN"
    HALF_OPEN = "HALF_OPEN"


class CircuitBreakerOpenError(RuntimeError):
    """Raised when the canvas interaction circuit breaker trips and blocks unsafe actions."""


@dataclass
class BreakerEvent:
    reason: str
    state: BreakerState
    attempt: int
    timestamp: float = field(default_factory=time.monotonic)


class CanvasCircuitBreaker:
    """Protects canvas pointer actions from stale frames, repaint lags, and coordinate drift."""

    def __init__(
        self,
        max_failures: int = 3,
        stale_frame_threshold_ms: float = 250.0,
        max_drift_px: float = 4.0,
        cooldown_ms: float = 50.0,
    ) -> None:
        self.max_failures = max_failures
        self.stale_frame_threshold_ms = stale_frame_threshold_ms
        self.max_drift_px = max_drift_px
        self.cooldown_ms = cooldown_ms

        self.state = BreakerState.CLOSED
        self.failure_count = 0
        self.recalibration_count = 0
        self.opened_at: float | None = None
        self.events: list[BreakerEvent] = []

    def is_frame_stale(self, frame_age_ms: float) -> bool:
        return frame_age_ms > self.stale_frame_threshold_ms

    def needs_recalibration(self, observed_drift_x: float, observed_drift_y: float) -> bool:
        return abs(observed_drift_x) > self.max_drift_px or abs(observed_drift_y) > self.max_drift_px

    def _record_event(self, reason: str, attempt: int) -> None:
        self.events.append(BreakerEvent(reason=reason, state=self.state, attempt=attempt))
        logger.warning("CircuitBreaker[%s] attempt=%d: %s", self.state.value, attempt, reason)

    def _trip(self, reason: str, attempt: int) -> None:
        self.state = BreakerState.OPEN
        self.opened_at = time.monotonic()
        self._record_event(f"TRIPPED: {reason}", attempt)

    def _reset(self) -> None:
        self.state = BreakerState.CLOSED
        self.failure_count = 0
        self.opened_at = None

    def execute(
        self,
        action: Callable[[], T],
        recalibrate: Callable[[], None] | None = None,
        frame_age_provider: Callable[[], float] | None = None,
    ) -> T:
        """Executes a canvas interaction guarded by stale-frame checks and recalibration."""
        if self.state == BreakerState.OPEN:
            elapsed_ms = (time.monotonic() - (self.opened_at or 0.0)) * 1000.0
            if elapsed_ms < self.cooldown_ms:
                raise CircuitBreakerOpenError(
                    f"Circuit breaker OPEN ({elapsed_ms:.1f}ms < {self.cooldown_ms:.1f}ms cooldown)"
                )
            self.state = BreakerState.HALF_OPEN

        last_exc: Exception | None = None
        for attempt in range(1, self.max_failures + 1):
            try:
                if frame_age_provider is not None:
                    age_ms = frame_age_provider()
                    if self.is_frame_stale(age_ms):
                        raise TimeoutError(f"Stale canvas frame detected ({age_ms:.1f}ms > {self.stale_frame_threshold_ms:.1f}ms)")
                result = action()
                self._reset()
                return result
            except Exception as exc:
                last_exc = exc
                self.failure_count += 1
                self._record_event(str(exc), attempt)
                if recalibrate is not None:
                    recalibrate()
                    self.recalibration_count += 1
                if self.failure_count >= self.max_failures:
                    self._trip(str(exc), attempt)
                    raise CircuitBreakerOpenError(f"Max retries ({self.max_failures}) exceeded: {exc}") from exc

        raise CircuitBreakerOpenError(f"Canvas action failed: {last_exc}")

