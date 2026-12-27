# Frugal Testing Assignment 5 — AI-Native Software Engineer Intern

Complete, modular, locally reproducible engineering submission covering **Section 0**, **Section A (Q1–Q3)**, **Section B (Q4–Q20)**, **Behavioral (A–D)**, **Q21 Technical Article (Topic B)**, **Q22 Profile & Social Evidence Checklist**, and **Q23 Video CV Script**.

> **Target Environment:** Python 3.11+ on Windows 11 (lightweight local execution, zero cloud infrastructure or paid APIs required).

## Repository Structure

```text
frugal-testing-assignment-5/
├── README.md
├── requirements.txt
├── .env.example
├── .gitignore
├── pytest.ini
├── FINAL_READINESS_REPORT.md
│
├── q1_canvas_automation/      # Dynamic HTML5 Canvas, WS Fibonacci jitter, rAF pixel monitor
├── q2_crypto_replay/          # FastAPI mock gateway, HMAC-SHA512, nonce & 409 replay protection
├── q3_shadow_dom/             # Nested open/closed Shadow DOM, CDP AXTree, A11y system prompt
│
├── section_b/                 # Q4–Q20 (≤150 words), Behavioral A–D, Q21 (Topic B), Q22, Q23
├── docs/                      # Architecture, setup, execution, test strategy, traceability
├── evidence/                  # Generated evidence copies, screenshots, reports, social proofs
├── drive_packages/            # Upload-ready Q1/Q2/Q3 folders + workflow video recording checklists
└── submission/                # final_assignment.md, final_assignment.pdf, checklists, scripts
```

## Quick Start (Windows PowerShell)

```powershell
# 1. Install dependencies
pip install -r requirements.txt
python -m playwright install chromium

# 2. Run all automated tests (Q1 + Q2 + Q3)
pytest --html=evidence/reports/full_report.html --self-contained-html --junitxml=evidence/reports/full_junit.xml

# 3. Run individual sections
pytest q1_canvas_automation/tests -m q1
pytest q2_crypto_replay/tests -m q2
pytest q3_shadow_dom/tests -m q3
```

## Manual Server Startup

- **Q1 Canvas Streaming Testbed:** `python -m q1_canvas_automation.websocket_server.server` → `http://127.0.0.1:8011/`
- **Q2 Payment Gateway Mock API:** `python -m q2_crypto_replay.app.main` → `http://127.0.0.1:8012/docs`
- **Q3 Shadow DOM Demo:** Serve `q3_shadow_dom/frontend/` (`python -m http.server 8013 --directory q3_shadow_dom/frontend`) → `http://127.0.0.1:8013/`

## Key Compliance Highlights
- **Zero fabricated data:** Candidate roll number, Drive links, social screenshots, and video link are explicitly marked `[ACTION REQUIRED]` where manual user input is needed.
- **Technical honesty:** Documents Playwright `page.route_web_socket()` vs. `page.route()` limitation and genuine `mode: "closed"` Shadow Root encapsulation accurately.
- **Word count verified:** All Section B descriptive answers (Q4–Q20) are strictly **≤ 150 words**; Q21 Topic B article is **1,356 words** (within **750–1500**).

