@echo off
chcp 65001 >nul
echo ==================================================
echo  百炼 API Key 配置检查
echo ==================================================
echo.
echo 老师要求的展示命令：
echo.
echo 百炼 API Key 永久配置为：%DASHSCOPE_API_KEY:~0,10%*********
echo.
echo --------------------------------------------------
echo 完整变量名/长度检查（不泄露 Key 本体）：
powershell -NoProfile -Command "$k=$env:DASHSCOPE_API_KEY; if([string]::IsNullOrEmpty($k)){'未设置，请先运行 set_dashscope_key.ps1'}else{'DASHSCOPE_API_KEY 已设置，长度 ' + $k.Length}"
echo.
pause
