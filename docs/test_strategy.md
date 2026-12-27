# Test Strategy

## Test Pyramid & Coverage Scope

| Module | Unit Tests | Security / Negative Tests | Browser / Integration Tests | Evidence Artifacts |
|---|---|---|---|---|
| **Q1 Canvas** | Fibonacci curve (1000..8000 ms), coordinate DPR/scale/drift math, circuit-breaker recovery & open trip | Scientific notation (`"1e+7"`), fractional strings/floats (`"99.1234"`, `42.75`) rejected by Error Boundary | Real `ws://` streaming, `page.route_web_socket()`, `rAF` pixel transition, Hover → Drag 15px X → Click | `q1_canvas_active.png`, `q1_error_boundary.png`, `q1_race_evidence.json`, HTML/JUnit |
| **Q2 Crypto API** | Dynamic header extraction, canonical HMAC-SHA512 signing | Replay within 150 ms (`409 Conflict`), tampered body/ts/nonce/MAC (`401`), cross-tx nonce (`403`), missing headers (`401`), alert trigger on vulnerable endpoint | Full FastAPI TestClient request/response chaining + SHA-256 hash chain verification | `q2_replay_evidence.json`, HTML/JUnit |
| **Q3 Shadow DOM** | Reload obfuscation check | Closed root `shadowRoot === null` honesty check | CDP `Accessibility.getFullAXTree`, `aria-live` status verification, keyboard `Tab` → `Enter`, creation-time hook (`?enableTestHook=1`) | `q3_shadow_authorized.png`, `q3_a11y_evidence.json`, HTML/JUnit |

## Synchronization Policy
- **Zero** `time.sleep()` or `waitForTimeout()` used for state polling in Q1/Q3 tests.
- State readiness uses `requestAnimationFrame` pixel sampling (Q1) and `wait_for_function` / deterministic DOM/AXTree assertions (Q1/Q3).
- Delay injection in Q1 uses the requested Fibonacci backoff inside the WebSocket interceptor only (`scale_factor=0.02` during CI runs while logging nominal `1000..8000 ms` values).

