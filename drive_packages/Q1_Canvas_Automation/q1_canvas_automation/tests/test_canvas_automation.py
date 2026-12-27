"""Q1 automated tests: Fibonacci jitter, coordinate engine, circuit breaker, Playwright Canvas E2E."""

from __future__ import annotations

import asyncio
import json
import threading
import time
from collections.abc import Generator
from pathlib import Path

import pytest
import websockets
from playwright.sync_api import sync_playwright

from q1_canvas_automation.circuit_breaker.breaker import (
    BreakerState,
    CanvasCircuitBreaker,
    CircuitBreakerOpenError,
)
from q1_canvas_automation.coordinate_engine.coords import CanvasMetrics, CoordinateEngine
from q1_canvas_automation.interception.ws_interceptor import (
    FibonacciDelayModel,
    attach_playwright_ws_interceptor,
    fibonacci,
)
from q1_canvas_automation.websocket_server.server import start_http_server, stream_handler

REPORTS_DIR = Path(__file__).resolve().parent.parent / "reports"


@pytest.mark.q1
class TestFibonacciDelayModel:
    def test_fibonacci_sequence_values(self) -> None:
        assert [fibonacci(i) for i in range(1, 8)] == [1, 1, 2, 3, 5, 8, 13]

    def test_delay_curve_capped_at_8000ms(self) -> None:
        model = FibonacciDelayModel(base_ms=1000, cap_ms=8000, scale_factor=0.0)
        nominal = [model.next_delay_ms()[0] for _ in range(8)]
        assert nominal == [1000, 1000, 2000, 3000, 5000, 8000, 8000, 8000]

    def test_invalid_step_raises(self) -> None:
        with pytest.raises(ValueError):
            fibonacci(0)


@pytest.mark.q1
class TestCoordinateEngine:
    def test_dpr_and_viewport_scaling(self) -> None:
        engine = CoordinateEngine()
        metrics = CanvasMetrics(
            logical_width=720,
            logical_height=420,
            backing_width=1440,
            backing_height=840,
            css_left=32,
            css_top=96,
            css_width=540,
            css_height=315,
            device_pixel_ratio=2.0,
        )
        pt = engine.cell_center_viewport(col=1, row=1, metrics=metrics, drift_x=6.0, drift_y=-4.0)
        # Logical center of cell (1,1) without drift: x=40 + 1*(148+16) + 74 = 278; +6 drift = 284
        # Scale = 540/720 = 0.75 -> client_x = 32 + 284*0.75 = 245.0
        assert pt.logical_x == 284.0
        assert pt.client_x == 245.0
        # Backing width is 2x logical
        assert pt.backing_x == 568
        drag_end = engine.drag_target_x(pt, delta_logical_x=15.0, metrics=metrics)
        assert drag_end == round(245.0 + 15.0 * 0.75, 2)


@pytest.mark.q1
class TestCircuitBreaker:
    def test_recalibrates_and_recovers_on_stale_frame(self) -> None:
        ages = [400.0, 20.0]  # First frame stale (>250ms), second healthy
        breaker = CanvasCircuitBreaker(max_failures=3, stale_frame_threshold_ms=250.0)
        recalibrated = []

        result = breaker.execute(
            action=lambda: "CLICK_OK",
            recalibrate=lambda: recalibrated.append("recalibrated"),
            frame_age_provider=lambda: ages.pop(0),
        )
        assert result == "CLICK_OK"
        assert len(recalibrated) == 1
        assert breaker.state == BreakerState.CLOSED

    def test_trips_open_after_max_failures(self) -> None:
        breaker = CanvasCircuitBreaker(max_failures=2, stale_frame_threshold_ms=100.0, cooldown_ms=500.0)
        with pytest.raises(CircuitBreakerOpenError):
            breaker.execute(action=lambda: "NEVER", frame_age_provider=lambda: 999.0)
        assert breaker.state == BreakerState.OPEN
        with pytest.raises(CircuitBreakerOpenError):
            breaker.execute(action=lambda: "BLOCKED")


class _BackgroundWSServer:
    """Runs an isolated websockets server on a daemon thread for pytest."""

    def __init__(self, port: int, initial_delay_s: float = 0.12, drift_x: float = 6.0, drift_y: float = 3.0) -> None:
        self.port = port
        self.initial_delay_s = initial_delay_s
        self.drift_x = drift_x
        self.drift_y = drift_y
        self._loop: asyncio.AbstractEventLoop | None = None
        self._stop_event: asyncio.Event | None = None
        self._thread: threading.Thread | None = None
        self._ready = threading.Event()

    def start(self) -> None:
        def _runner() -> None:
            self._loop = asyncio.new_event_loop()
            asyncio.set_event_loop(self._loop)
            self._stop_event = asyncio.Event()
            self._loop.run_until_complete(self._serve())

        self._thread = threading.Thread(target=_runner, daemon=True)
        self._thread.start()
        assert self._ready.wait(timeout=5.0), "WS server failed to start"

    async def _serve(self) -> None:
        async def _conn(ws: websockets.asyncio.server.ServerConnection) -> None:
            await stream_handler(
                ws,
                initial_delay_s=self.initial_delay_s,
                tick_interval_s=0.18,
                drift_x=self.drift_x,
                drift_y=self.drift_y,
                max_ticks=8,
            )

        async with websockets.serve(_conn, "127.0.0.1", self.port):
            self._ready.set()
            assert self._stop_event is not None
            await self._stop_event.wait()

    def stop(self) -> None:
        if self._loop and self._stop_event:
            self._loop.call_soon_threadsafe(self._stop_event.set)
        if self._thread:
            self._thread.join(timeout=3.0)


@pytest.fixture(scope="module")
def q1_servers() -> Generator[tuple[str, str], None, None]:
    http_port = 18011
    ws_port = 18765
    http_server, _ = start_http_server("127.0.0.1", http_port)
    ws_server = _BackgroundWSServer(ws_port, initial_delay_s=0.12, drift_x=6.0, drift_y=3.0)
    ws_server.start()
    try:
        yield f"http://127.0.0.1:{http_port}/", f"ws://127.0.0.1:{ws_port}"
    finally:
        ws_server.stop()
        http_server.shutdown()


@pytest.mark.q1
@pytest.mark.integration
def test_canvas_pixel_transition_and_race_chain(q1_servers: tuple[str, str]) -> None:
    """Monitors pixel transition via rAF, intercepts WS with Fibonacci curve, executes Hover->Drag 15px->Click."""
    http_url, ws_url = q1_servers
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    # Scaled by 0.02 in automated test so nominal 1000..8000ms curve runs briskly while verifying real delay hook
    delay_model = FibonacciDelayModel(base_ms=1000, cap_ms=8000, scale_factor=0.02)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1280, "height": 800}, device_scale_factor=2)
        page = context.new_page()

        stats = attach_playwright_ws_interceptor(page, f"{ws_url}*", delay_model)
        page.goto(f"{http_url}?wsUrl={ws_url}", wait_until="domcontentloaded")

        # Pure requestAnimationFrame pixel monitoring (zero fixed sleeps, zero DOM visibility polling)
        transition = page.evaluate("() => window.__q1PixelMonitor.waitForPixelTransition('stream-canvas', 1, 1, 600)")
        assert transition["transitioned"] is True
        assert transition["sawGray"] is True, "Expected cell to transition from gray loading threshold to active color"

        # Recalculate coordinates dynamically accounting for DPR, viewport scale, canvas offset, and drift
        engine = CoordinateEngine()
        breaker = CanvasCircuitBreaker(max_failures=3, stale_frame_threshold_ms=500.0)

        def _compute_metrics() -> tuple[CanvasMetrics, float, float]:
            raw = page.evaluate(
                """() => {
                    const c = document.getElementById('stream-canvas');
                    const r = c.getBoundingClientRect();
                    return {
                        logicalWidth: window.__q1Geometry.logicalWidth,
                        logicalHeight: window.__q1Geometry.logicalHeight,
                        backingWidth: c.width,
                        backingHeight: c.height,
                        cssLeft: r.left,
                        cssTop: r.top,
                        cssWidth: r.width,
                        cssHeight: r.height,
                        dpr: window.devicePixelRatio || 1,
                        driftX: window.__q1Telemetry.driftX,
                        driftY: window.__q1Telemetry.driftY,
                    };
                }"""
            )
            return (
                CanvasMetrics(
                    logical_width=raw["logicalWidth"],
                    logical_height=raw["logicalHeight"],
                    backing_width=raw["backingWidth"],
                    backing_height=raw["backingHeight"],
                    css_left=raw["cssLeft"],
                    css_top=raw["cssTop"],
                    css_width=raw["cssWidth"],
                    css_height=raw["cssHeight"],
                    device_pixel_ratio=raw["dpr"],
                ),
                raw["driftX"],
                raw["driftY"],
            )

        # Pre-compute DPR/viewport/drift-corrected target coordinates
        metrics, drift_x, drift_y = _compute_metrics()
        pt = engine.cell_center_viewport(1, 1, metrics, drift_x=drift_x, drift_y=drift_y)
        drag_x = engine.drag_target_x(pt, delta_logical_x=15.0, metrics=metrics)

        # Execute Hover -> Drag 15px X-axis -> Click atomically inside the browser to avoid
        # 5x Python->CDP IPC roundtrip latency (~115-148ms) and land cleanly inside the 30-100ms window.
        def _perform_race_chain() -> dict[str, float]:
            return page.evaluate(
                """async ({ startX, dragX, y, transitionTs }) => {
                    const canvas = document.getElementById('stream-canvas');
                    // Wait via requestAnimationFrame until >=30ms post-transition (no setTimeout sleep)
                    await new Promise((resolve) => {
                        function tick() {
                            if (performance.now() - transitionTs >= 30) resolve();
                            else requestAnimationFrame(tick);
                        }
                        requestAnimationFrame(tick);
                    });
                    const t0 = performance.now();
                    const fire = (cls, type, x, buttons) =>
                        canvas.dispatchEvent(new cls(type, {
                            bubbles: true, cancelable: true, view: window,
                            clientX: x, clientY: y, button: 0, buttons,
                        }));
                    fire(PointerEvent, 'pointermove', startX, 0);
                    fire(PointerEvent, 'pointerdown', startX, 1);
                    fire(PointerEvent, 'pointermove', dragX, 1);
                    fire(PointerEvent, 'pointerup', dragX, 0);
                    fire(MouseEvent, 'click', startX, 0);
                    const doneTs = performance.now();
                    return {
                        elapsed_ms: doneTs - transitionTs,
                        chain_exec_ms: doneTs - t0,
                        start_x: startX,
                        drag_x: dragX,
                        y,
                    };
                }""",
                {
                    "startX": pt.client_x,
                    "dragX": drag_x,
                    "y": pt.client_y,
                    "transitionTs": transition["transitionTs"],
                },
            )

        chain_result = breaker.execute(_perform_race_chain, recalibrate=_compute_metrics)
        telemetry = page.evaluate("() => window.__q1Telemetry")

        assert stats.intercepted_count >= 2
        assert stats.nominal_delays_ms[0] == 1000
        assert stats.nominal_delays_ms[1] == 1000
        assert 30.0 <= chain_result["elapsed_ms"] <= 100.0, (
            f"Expected chain within 30-100ms of pixel transition, got {chain_result['elapsed_ms']:.2f}ms"
        )
        assert telemetry["clickedCount"] >= 1
        assert abs(telemetry["lastCompletedDragX"]) >= 14.0, (
            f"Expected >=14px X-axis drag (target 15px), got {telemetry['lastCompletedDragX']}"
        )

        # Capture visual evidence screenshot
        page.screenshot(path=str(REPORTS_DIR / "q1_canvas_active.png"), full_page=True)
        browser.close()

    # Log timing evidence (30-100ms window telemetry)
    evidence = {
        "transition_frames": transition["frames"],
        "saw_gray": transition["sawGray"],
        "pixel_rgb": [transition["pixel"]["r"], transition["pixel"]["g"], transition["pixel"]["b"]],
        "intercepted_frames": stats.intercepted_count,
        "nominal_delays_ms": stats.nominal_delays_ms,
        "chain_duration_ms": round(chain_result["elapsed_ms"], 2),
        "drag_delta_x": telemetry["lastCompletedDragX"],
        "clicked_count": telemetry["clickedCount"],
    }
    (REPORTS_DIR / "q1_race_evidence.json").write_text(json.dumps(evidence, indent=2), encoding="utf-8")


@pytest.mark.q1
@pytest.mark.security
@pytest.mark.integration
def test_corrupted_state_rejected_by_error_boundary(q1_servers: tuple[str, str]) -> None:
    """Injects scientific-notation ('1e+7') and fractional ('99.1234') payloads via intercepted WS."""
    http_url, ws_url = q1_servers
    delay_model = FibonacciDelayModel(base_ms=1000, cap_ms=8000, scale_factor=0.0)
    corrupt_values = ["1e+7", "99.1234", 42.75]

    def _corrupt(frame_idx: int, decoded: dict) -> dict | None:
        if 2 <= frame_idx <= 4:
            decoded["cells"][0]["balance"] = corrupt_values[frame_idx - 2]
            return decoded
        return None

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        stats = attach_playwright_ws_interceptor(page, f"{ws_url}*", delay_model, corrupt_payload_factory=_corrupt)
        page.goto(f"{http_url}?wsUrl={ws_url}", wait_until="domcontentloaded")

        # Wait deterministically until error boundary records all 3 corrupted frames
        page.wait_for_function("() => window.__q1ErrorBoundary.errors.length >= 3", timeout=10000)

        boundary = page.evaluate("() => window.__q1ErrorBoundary")
        telemetry = page.evaluate("() => window.__q1Telemetry")
        codes = [e["code"] for e in boundary["errors"]]

        assert stats.injected_corrupt_count == 3
        assert boundary["hasError"] is True
        assert "CORRUPTED_SCIENTIFIC_NOTATION" in codes
        assert codes.count("CORRUPTED_FRACTIONAL_BALANCE") == 2
        # Valid balance must remain an integer and never be silently mutated to float/scientific
        assert isinstance(telemetry["lastValidBalance"], int)

        page.screenshot(path=str(REPORTS_DIR / "q1_error_boundary.png"), full_page=True)
        browser.close()
