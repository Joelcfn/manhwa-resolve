@echo off
setlocal DisableDelayedExpansion
chcp 65001 >nul
title Manhwa Automatico - Sem IA
pushd "%~dp0" || exit /b 1
if not exist ".venv\manhwa.ok" call INSTALAR.bat auto
if not exist ".venv\manhwa.ok" goto failed
".venv\Scripts\python.exe" -X utf8 -u scripts\auto.py
if errorlevel 1 goto failed
popd
pause
exit /b 0
:failed
popd
pause
exit /b 1
