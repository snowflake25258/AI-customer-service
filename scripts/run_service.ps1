# 启动客服 Agent（默认 8123 端口）
$root = Split-Path $PSScriptRoot -Parent
$py = Join-Path $root "lc\.venv\Scripts\python.exe"
$svc = Join-Path $root "customer-service"
Push-Location $svc
Write-Host "启动 http://127.0.0.1:8123 ..." -ForegroundColor Cyan
& $py -m uvicorn app.main:app --host 127.0.0.1 --port 8123
Pop-Location