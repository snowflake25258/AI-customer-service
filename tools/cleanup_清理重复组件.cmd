@echo off
chcp 65001 >nul
title 清理重复组件（需管理员）
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -Command "Start-Process powershell -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-File','%~dp0cleanup_清理重复组件.ps1' -Verb RunAs"
