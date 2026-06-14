@echo off
setlocal EnableExtensions
call "%~dp0_env.cmd"
cd /d "%~dp0"

set "PYTHON=backend\venv\Scripts\python.exe"
set "HELPER=%~dp0backend\scripts\wait_and_open.py"
if not exist "%PYTHON%" (
  echo [TeamFlow] venv not found. Run setup.cmd first.
  pause
  exit /b 1
)

"%PYTHON%" "%HELPER%" --check
if not errorlevel 1 (
  echo [TeamFlow] Server is already running. Browser opened.
  timeout /t 3 >nul
  exit /b 0
)
if errorlevel 2 (
  pause
  exit /b 1
)

cd /d "%~dp0frontend"
if not exist "node_modules\" (
  echo [TeamFlow] node_modules not found. Run setup.cmd first.
  pause
  exit /b 1
)
echo [TeamFlow] Building frontend...
call npm.cmd run build
if errorlevel 1 (
  pause
  exit /b 1
)
echo [TeamFlow] Frontend build OK: frontend\dist\

echo [TeamFlow] Starting server at http://127.0.0.1:8000
start "" /b "%PYTHON%" "%HELPER%"

cd /d "%~dp0backend"
echo [TeamFlow] Press Ctrl+C to stop the server.
"%PYTHON%" -m uvicorn app.main:app --host 127.0.0.1 --port 8000
