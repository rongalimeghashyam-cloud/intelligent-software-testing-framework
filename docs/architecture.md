# System Architecture Overview

## Design Goals
1. **Zero Paid / Cloud Dependencies:** Everything runs on `127.0.0.1` using lightweight Python 3.11+ services, standard HTML5/JS, and headless Chromium via Playwright.
2. **Strict Module Isolation:** Q1, Q2, and Q3 execute independently, have separate test suites, reports, READMEs, and upload-ready Drive packages.
3. **Engineering Honesty:** Explicitly distinguishes real browser/security platform boundaries from workarounds (e.g., `page.route_web_socket()` vs. HTTP `page.route()`, closed Shadow Root `shadowRoot === null` vs. Accessibility Tree / authorized creation-time hook).

## Section A Component Architecture

```mermaid
flowchart LR
    subgraph Q1["Q1: Canvas Streaming Testbed"]
        WS["Python websockets\nserver.py"] -->|"ws:// frames"| INT["Playwright\nroute_web_socket\n+ Fibonacci Jitter"]
        INT -->|"JSON/Corrupt"| FE["Canvas UI +\nError Boundary"]
        FE -->|"rAF getImageData"| PM["pixel_monitor.js"]
        PM -->|"transition ts"| CB["Coordinate Engine\n+ Circuit Breaker"]
    end

    subgraph Q2["Q2: Cryptographic Replay API"]
        C["pytest / httpx\nClient"] -->|"POST /transactions"| API["FastAPI Gateway"]
        API -->|"tx_id, nonce, ts, salt"| C
        C -->|"PUT + X-Frugal-Mac\n(HMAC-SHA512)"| API
        API --> NM["Stateful Nonce Manager\n+ SHA-256 Chain"]
        NM -->|"Replay <= 150ms"| R409["409 Conflict"]
    end

    subgraph Q3["Q3: Shadow DOM & A11y"]
        DOM["enterprise-portal (open)\n-> payment-terminal (closed)\n-> security-sandbox (open)"]
        DOM -->|"shadowRoot === null"| BLOCK["Honest Boundary\nDetection"]
        DOM -->|"AXTree / Keyboard"| AX["CDP getFullAXTree\n+ Tab/Enter"]
    end
```

## Security & Determinism Principles
- **Q1:** Rejects fractional balances, scientific notation (`"1e+7"`), `NaN`/`Infinity`, and out-of-bounds indices inside a structured Error Boundary prior to state mutation.
- **Q2:** Constant-time HMAC comparison (`hmac.compare_digest`), thread-safe nonce locking (`threading.Lock`), raw-body SHA-256 canonical signing, localized microsecond timestamp drift checks, and CRITICAL alert emission if a replay is ever erroneously accepted.
- **Q3:** Avoids brittle obfuscated class selectors, IDs, and absolute XPaths; relies on semantic roles, `aria-live` state transitions, and keyboard navigation.

