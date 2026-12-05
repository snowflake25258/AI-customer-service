# 打开 Jupyter Lab（课程 notebook）
$root = Split-Path $PSScriptRoot -Parent
$py = Join-Path $root "lc\.venv\Scripts\python.exe"
Push-Location (Join-Path $root "lc")
& $py -m jupyter lab
Pop-Location