# 一键准备环境：uv sync + 生成数据
$ErrorActionPreference = "Stop"
$root = Split-Path $PSScriptRoot -Parent
Write-Host "=== 1/3 安装依赖 ===" -ForegroundColor Cyan
Push-Location (Join-Path $root "lc")
uv sync
Pop-Location

Write-Host "=== 2/3 生成客服演示数据 ===" -ForegroundColor Cyan
$py = Join-Path $root "lc\.venv\Scripts\python.exe"
& $py (Join-Path $root "customer-service\make_data.py")

Write-Host "=== 3/3 环境自检 ===" -ForegroundColor Cyan
& $py (Join-Path $root "scripts\check_env.py")

Write-Host "`n完成！下一步：scripts\run_service.ps1 启动客服系统" -ForegroundColor Green