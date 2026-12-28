@echo off
setlocal DisableDelayedExpansion
chcp 65001 >nul
title Instalar Manhwa Resolve
pushd "%~dp0" || exit /b 1
echo Manhwa Resolve - instalacao local sem IA
if exist ".venv\Scripts\python.exe" goto deps
py -3 -c "import sys;sys.exit(not ((3,10) <= sys.version_info[:2] <= (3,14)))" >nul 2>&1
if not errorlevel 1 (
  py -3 -m venv .venv
  goto deps
)
python -c "import sys;sys.exit(not ((3,10) <= sys.version_info[:2] <= (3,14)))" >nul 2>&1
if not errorlevel 1 (
  python -m venv .venv
  goto deps
)
where winget >nul 2>&1 || goto python
echo Python em falta. A instalar Python 3.12 para este utilizador...
winget install -e --id Python.Python.3.12 --source winget --scope user || goto python
if not exist "%LocalAppData%\Programs\Python\Python312\python.exe" goto python
"%LocalAppData%\Programs\Python\Python312\python.exe" -m venv .venv
:deps
if not exist ".venv\Scripts\python.exe" goto python
echo A instalar dependencias, Node e FFmpeg na pasta .venv...
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check --only-binary=:all: -r windows.txt || goto failed
".venv\Scripts\python.exe" -X utf8 scripts\auto.py --install || goto failed
echo Instalacao concluida. Abre o Resolve, o projeto e Workspace - Scripts - resolve_free_mcp.
echo Depois executa Manhwa Automatico.bat
popd
if /i not "%~1"=="auto" pause
exit /b 0
:python
echo Instala Python 3.12 de 64 bits em https://www.python.org/downloads/windows/
echo Ativa Add Python to PATH e volta a executar INSTALAR.bat.
:failed
echo Instalacao incompleta. Verifica as mensagens acima.
popd
if /i not "%~1"=="auto" pause
exit /b 1
