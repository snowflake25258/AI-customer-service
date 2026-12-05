# 清理重复/多余的开发组件（需要管理员权限，脚本会自己提权）
$ErrorActionPreference = 'Continue'

$items = @(
    [pscustomobject]@{ Path = 'C:\Program Files\JetBrains\PyCharm 2024.2.3';                              Name = 'PyCharm Professional 2024.2.3（从没启动过，无配置目录）' },
    [pscustomobject]@{ Path = 'C:\Program Files\JetBrains\PyCharm Community Edition 2024.2.1';            Name = 'PyCharm Community 2024.2.1（从没启动过，无配置目录）' },
    [pscustomobject]@{ Path = "$env:USERPROFILE\.vscode\extensions\ms-toolsai.jupyter-2025.2.0-win32-x64"; Name = '旧版 Jupyter 扩展 2025.2.0（已有 2025.9.1）' }
)

$optional = @(
    [pscustomobject]@{ Path = "$env:LOCALAPPDATA\Programs\Microsoft VS Code"; Name = '第二个 VS Code（用户级安装；系统级 C:\Program Files 那个在用）' }
)

function Get-SizeMB($p) {
    if (Test-Path -LiteralPath $p) {
        [math]::Round(((Get-ChildItem -LiteralPath $p -Recurse -Force -ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum / 1MB), 0)
    } else { -1 }
}

Write-Host ''
Write-Host '========== 将删除以下重复组件 ==========' -ForegroundColor Cyan
$total = 0
foreach ($i in $items) {
    $mb = Get-SizeMB $i.Path
    if ($mb -ge 0) { $total += $mb; Write-Host ("  [删除] {0,-70} {1,6} MB" -f $i.Name, $mb) }
    else { Write-Host ("  [跳过] {0}（不存在）" -f $i.Name) -ForegroundColor DarkGray }
}

Write-Host ''
Write-Host '========== 可选：第二个 VS Code ==========' -ForegroundColor Yellow
foreach ($i in $optional) {
    $mb = Get-SizeMB $i.Path
    if ($mb -ge 0) { Write-Host ("  {0}`n     路径: {1}`n     大小: {2} MB" -f $i.Name, $i.Path, $mb) }
}
$delVSCode = Read-Host '是否也删掉这个第二个 VS Code？(y/N)'

Write-Host ''
Write-Host ("合计可释放约 {0:N0} MB" -f $total) -ForegroundColor Green
$ok = Read-Host '确认删除以上标[删除]的项目？输入 Y 继续'
if ($ok -notmatch '^[Yy]') { Write-Host '已取消，什么都没删。' -ForegroundColor Yellow; pause; exit }

$freed = 0
foreach ($i in $items) {
    $mb = Get-SizeMB $i.Path
    if ($mb -lt 0) { continue }
    Write-Host ("删除 {0} ..." -f (Split-Path $i.Path -Leaf))
    Remove-Item -LiteralPath $i.Path -Recurse -Force -ErrorAction SilentlyContinue
    if (Test-Path -LiteralPath $i.Path) { Write-Host '  失败：可能被占用（关掉对应程序再试）' -ForegroundColor Red }
    else { $freed += $mb; Write-Host '  完成' -ForegroundColor Green }
}

if ($delVSCode -match '^[Yy]') {
    foreach ($i in $optional) {
        $mb = Get-SizeMB $i.Path
        if ($mb -lt 0) { continue }
        Write-Host ("删除第二个 VS Code（{0} MB）..." -f $mb)
        Remove-Item -LiteralPath $i.Path -Recurse -Force -ErrorAction SilentlyContinue
        if (Test-Path -LiteralPath $i.Path) { Write-Host '  失败：可能被占用' -ForegroundColor Red }
        else { $freed += $mb; Write-Host '  完成' -ForegroundColor Green }
    }
}

Write-Host ''
Write-Host ("本次共释放约 {0:N0} MB" -f $freed) -ForegroundColor Green
Write-Host '提示：如果 PATH 里还有指向已删目录的条目，可忽略（不影响使用）。' -ForegroundColor DarkGray
Read-Host '按回车退出'
