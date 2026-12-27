# Q1 — Dynamic HTML5 Canvas State Drifts & Asynchronous Race Interceptions

## Overview
Local HTML5 Canvas streaming testbed implementing:
- Real-time `ws://` WebSocket state broadcasting (loading gray `rgb(110, 114, 122)` → active emerald `rgb(16, 185, 129)`).
- Playwright WebSocket frame interception (`page.route_web_socket()`) with dynamically scaling Fibonacci jitter (`1000 ms × fib(n)`, capped at `8000 ms`).
- `requestAnimationFrame` pixel-state monitor (`pixel_detection/pixel_monitor.js`) — **zero** fixed sleeps, visibility polls, or bounding-box state validation.
- DPR, viewport-scale, canvas-offset, and drift-aware coordinate calculation engine (`coordinate_engine/coords.py`).
- Race-chain execution (`Hover → Drag 15px X-axis → Click`) wrapped inside a stale-frame circuit breaker and recalibration macro (`circuit_breaker/breaker.py`).
- Structured frontend Error Boundary rejecting scientific-notation (`"1e+7"`) and fractional (`"99.1234"`, `42.75`) state payloads without silent UI corruption.

## Architecture Note on Playwright WebSocket Interception
`page.route()` only intercepts HTTP(S) requests and **cannot** intercept frames on an already-established WebSocket connection. This project uses Playwright's supported `page.route_web_socket()` API on the browser proxy boundary. When targeting environments or older runners lacking `route_web_socket()`, `apply_async_jitter_delay()` provides the identical Fibonacci jitter contract at the controlled WebSocket server/proxy boundary.

## Directory Structure
- `frontend/index.html`, `frontend/app.js` — Canvas UI, WebSocket client, Error Boundary
- `websocket_server/server.py` — HTTP static server + `websockets` stream server
- `interception/ws_interceptor.py` — Fibonacci jitter model + Playwright WS interceptor
- `pixel_detection/pixel_monitor.js` — `requestAnimationFrame` RGBA pixel transition monitor
- `coordinate_engine/coords.py` — DPR/viewport/offset/drift coordinate solver
- `circuit_breaker/breaker.py` — Stale-frame detector + circuit breaker macro
- `tests/test_canvas_automation.py` — Unit & Playwright E2E tests

## Run Manually
```powershell
python -m q1_canvas_automation.websocket_server.server
```
Then open `http://127.0.0.1:8011/`.

## Run Automated Tests
```powershell
pytest q1_canvas_automation/tests -m q1 --html=q1_canvas_automation/reports/q1_report.html --self-contained-html --junitxml=q1_canvas_automation/reports/q1_junit.xml
```

## Notes on Timing
- In unit tests, `FibonacciDelayModel(base_ms=1000, cap_ms=8000)` asserts the exact nominal curve: `[1000, 1000, 2000, 3000, 5000, 8000, 8000, 8000]`.
- In automated CI integration tests, `scale_factor=0.02` compresses real wall-clock waiting while logging both nominal and effective delays so the test suite stays fast and reproducible on limited-RAM Windows machines.

