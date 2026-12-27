# Troubleshooting Guide (Windows 11)

## 1. Playwright Chromium Missing
**Symptom:** `playwright._impl._errors.Error: Executable doesn't exist`  
**Fix:** Run `python -m playwright install chromium` and verify network access completes the download.

## 2. Port Already in Use (`8011`, `8765`, `8012`, `8013`)
**Symptom:** `OSError: [WinError 10048] Only one usage of each socket address is normally permitted`  
**Fix:** Automated pytest fixtures bind to high ephemeral-style ports (`18011`, `18765`, `18013`) to avoid conflicts. For manual servers, inspect with `Get-NetTCPConnection -LocalPort 8011` and stop the stale process or override via `.env`.

## 3. PowerShell Command Syntax Issues
Windows PowerShell 5.1 does not support bash `&&` chaining or POSIX `grep`/`head`. Use `;` to chain statements and run commands as documented in `docs/execution_guide.md`.

## 4. `ModuleNotFoundError` When Running Individual Modules
Always invoke commands from the repository root (`e:\frugal testing assignment`) using `python -m ...` or `pytest ...`.

## 5. Slow Q1 Jitter During Local Demo
In standalone manual demo mode, `Q1_FIB_BASE_MS` defaults to `1000` and caps at `8000`. Automated tests assert the exact nominal curve while using `scale_factor=0.02` so CI execution finishes in seconds.

