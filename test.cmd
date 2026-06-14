@echo off
setlocal EnableExtensions
call "%~dp0_env.cmd"
cd /d "%~dp0backend"

set "PYTHON=venv\Scripts\python.exe"
if not exist "%PYTHON%" (
  echo [TeamFlow] venv not found. Run setup.cmd first.
  exit /b 1
)

if /i "%~1"=="verify" goto verify

echo [TeamFlow] import check...
"%PYTHON%" -c "from app.main import app; print('import OK')"
if errorlevel 1 exit /b 1

echo [TeamFlow] pytest...
"%PYTHON%" -m pytest tests/ -v
exit /b %ERRORLEVEL%

:verify
"%PYTHON%" scripts\verify_demo.py
exit /b %ERRORLEVEL%
