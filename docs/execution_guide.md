# Execution Guide

## 1. Run Complete Automated Test Suite
```powershell
pytest --html=evidence/reports/full_report.html --self-contained-html --junitxml=evidence/reports/full_junit.xml
```

## 2. Run Individual Modules with Standalone Reports

### Q1 — Dynamic HTML5 Canvas Automation
```powershell
# Automated suite
pytest q1_canvas_automation/tests -m q1 --html=q1_canvas_automation/reports/q1_report.html --self-contained-html --junitxml=q1_canvas_automation/reports/q1_junit.xml

# Interactive demo server (Ctrl+C to stop)
python -m q1_canvas_automation.websocket_server.server
# Open http://127.0.0.1:8011/ in browser
```

### Q2 — Cryptographic Replay Mock Payment Gateway
```powershell
# Automated suite
pytest q2_crypto_replay/tests -m q2 --html=q2_crypto_replay/reports/q2_report.html --self-contained-html --junitxml=q2_crypto_replay/reports/q2_junit.xml

# Interactive FastAPI server + Swagger docs
python -m q2_crypto_replay.app.main
# Open http://127.0.0.1:8012/docs in browser
```

### Q3 — Closed-Boundary Shadow DOM & Accessibility
```powershell
# Automated suite
pytest q3_shadow_dom/tests -m q3 --html=q3_shadow_dom/reports/q3_report.html --self-contained-html --junitxml=q3_shadow_dom/reports/q3_junit.xml

# Interactive browser demo
python -m http.server 8013 --directory q3_shadow_dom/frontend
# Open http://127.0.0.1:8013/ in browser
# Try http://127.0.0.1:8013/?enableTestHook=1 to observe creation-time instrumentation
```

## 3. Rebuild Final PDF
```powershell
python submission/generate_pdf.py
```

