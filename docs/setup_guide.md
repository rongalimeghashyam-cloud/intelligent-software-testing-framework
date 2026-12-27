# Setup Guide (Windows 11)

## Prerequisites
- Python **3.11+** (`python --version`)
- ~500 MB free disk space for Playwright Chromium binary
- No Docker, Java, paid API keys, or cloud credentials required

## Installation Steps

```powershell
# Navigate to project directory
cd "e:\frugal testing assignment"

# (Optional) Create isolated virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Install pinned dependencies
pip install -r requirements.txt

# Install Playwright Chromium browser
python -m playwright install chromium

# Copy environment configuration template
Copy-Item .env.example .env
```

## Verify Installation

```powershell
python -c "import fastapi, uvicorn, websockets, pydantic, httpx, playwright, pytest, reportlab; print('Environment OK')"
```

