@echo off
setlocal EnableExtensions
cd /d "%~dp0backend"

echo [TeamFlow] Setting up backend...

if not exist "venv\Scripts\python.exe" (
  echo Creating virtual environment...
  python -m venv venv
  if errorlevel 1 (
    echo Failed to create venv. Is Python 3.11+ installed?
    exit /b 1
  )
)

set "PYTHON=venv\Scripts\python.exe"
echo Installing dependencies...
"%PYTHON%" -m pip install -r requirements.txt
if errorlevel 1 exit /b 1

if not exist ".env" (
  copy .env.example .env >nul
  echo Created .env from .env.example
)

echo Seeding database...
"%PYTHON%" seed.py
if errorlevel 1 exit /b 1

cd /d "%~dp0frontend"
if not exist "node_modules\" (
  echo Installing frontend dependencies...
  call npm.cmd install
  if errorlevel 1 exit /b 1
)

echo.
echo [TeamFlow] Setup complete.
echo   Backend:  dev-backend.cmd
echo   Frontend: dev-frontend.cmd
