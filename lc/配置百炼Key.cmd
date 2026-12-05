@echo off
chcp 65001 >nul
title 配置百炼 API Key
cd /d "%~dp0"
powershell -NoLogo -ExecutionPolicy Bypass -File "%~dp0set_dashscope_key.ps1"
