# Starts all three local testing apps (Q1, Q2, Q3) in separate PowerShell windows.
# Close each window (or press Ctrl+C inside it) to stop the server.

$root = Split-Path -Parent $PSScriptRoot

Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$root'; python -m q1_canvas_automation.websocket_server.server"
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$root'; python -m q2_crypto_replay.app.main"
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$root'; python -m http.server 8013 --bind 127.0.0.1 --directory q3_shadow_dom/frontend"

Write-Host ""
Write-Host "All three local testing apps launched:" -ForegroundColor Green
Write-Host "  Q1 Canvas Stream UI     : http://127.0.0.1:8011/"
Write-Host "  Q2 Crypto Replay API UI : http://127.0.0.1:8012/docs"
Write-Host "  Q3 Shadow DOM UI        : http://127.0.0.1:8013/"
Write-Host "  Q3 With Test Hook       : http://127.0.0.1:8013/?enableTestHook=1"

