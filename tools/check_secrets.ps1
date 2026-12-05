# 安全检查：扫描工作区 + Git 历史中的密钥泄露
# 用法：powershell -ExecutionPolicy Bypass -File tools\check_secrets.ps1

$ErrorActionPreference = "Continue"
$root = Split-Path $PSScriptRoot -Parent
Set-Location $root

Write-Host "==============================================" -ForegroundColor Cyan
Write-Host " 仓库密钥安全检查" -ForegroundColor Cyan
Write-Host "==============================================" -ForegroundColor Cyan
Write-Host ""

$problem = 0

# ---------- 1. 跟踪文件里的 .env ----------
Write-Host "[1/4] 检查是否有 .env 被跟踪..." -ForegroundColor Yellow
$trackedEnv = git ls-files | Where-Object { $_ -match '(^|/)\.env$' -or $_ -match '\.env\.' } |
              Where-Object { $_ -notmatch '\.env\.(example|sample|template)$' }
if ($trackedEnv) {
    Write-Host "  ❌ 发现:" -ForegroundColor Red
    $trackedEnv | ForEach-Object { Write-Host "     $_" }
    $problem++
} else {
    Write-Host "  ✅ 没有 .env 被跟踪" -ForegroundColor Green
}

# ---------- 2. 当前文件中疑似真实 Key ----------
Write-Host ""
Write-Host "[2/4] 扫描工作区文件中的 Key 形态..." -ForegroundColor Yellow
$hits = git grep -n -I -E 'sk-[A-Za-z0-9._-]{24,}' -- . 2>$null |
        Where-Object { $_ -notmatch 'sk-x{8,}|sk-your|sk-xxx|sk-你的' }
if ($hits) {
    Write-Host "  ❌ 发现疑似真实 Key:" -ForegroundColor Red
    $hits | Select-Object -First 10 | ForEach-Object { Write-Host "     $_" }
    $problem++
} else {
    Write-Host "  ✅ 未发现真实 Key（.env.example 里的占位符不算）" -ForegroundColor Green
}

# ---------- 3. 历史提交里的 .env ----------
Write-Host ""
Write-Host "[3/4] 检查 Git 历史..." -ForegroundColor Yellow
$histEnv = git log --all --oneline -- '*.env' 2>$null
if ($histEnv) {
    Write-Host "  ❌ 历史上提交过 .env:" -ForegroundColor Red
    $histEnv | ForEach-Object { Write-Host "     $_" }
    $problem++
} else {
    Write-Host "  ✅ 历史中从未提交过 .env" -ForegroundColor Green
}

# ---------- 4. 大于 10MB 的跟踪文件 ----------
Write-Host ""
Write-Host "[4/4] 检查大文件（>10MB）..." -ForegroundColor Yellow
$big = @()
foreach ($f in (git ls-files)) {
    if (Test-Path $f) {
        $len = (Get-Item $f).Length
        if ($len -gt 10MB) { $big += ("{0}  {1:N1} MB" -f $f, ($len / 1MB)) }
    }
}
if ($big) {
    Write-Host "  ⚠️ 有较大文件:" -ForegroundColor Yellow
    $big | ForEach-Object { Write-Host "     $_" }
} else {
    Write-Host "  ✅ 没有超过 10MB 的文件" -ForegroundColor Green
}

# ---------- 汇总 ----------
Write-Host ""
Write-Host "==============================================" -ForegroundColor Cyan
if ($problem -eq 0) {
    Write-Host " 结论：未发现密钥泄露，可以安全推送" -ForegroundColor Green
} else {
    Write-Host " 结论：发现 $problem 类问题，先处理再推送！" -ForegroundColor Red
    Write-Host ""
    Write-Host " 处理步骤：" -ForegroundColor Yellow
    Write-Host "  1) 立刻去百炼控制台删除并重建 API Key（旧的作废）"
    Write-Host "  2) git rm --cached <文件>"
    Write-Host "  3) 若已推送，需要从历史中清除（见手册）"
}
Write-Host "==============================================" -ForegroundColor Cyan
