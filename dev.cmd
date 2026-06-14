@echo off
setlocal EnableExtensions
call "%~dp0_env.cmd"

if /i "%~1"=="backend" goto backend
if /i "%~1"=="frontend" goto frontend

echo Usage: dev.cmd backend ^| frontend
echo   dev.cmd backend   — uvicorn :8000 with reload
echo   dev.cmd frontend  — Vite dev server
exit /b 1

:backend
cd /d "%~dp0backend"
set "PYTHON=venv\Scripts\python.exe"
if not exist "%PYTHON%" (
  echo [TeamFlow] venv not found. Run setup.cmd first.
  exit /b 1
)
echo [TeamFlow] Backend: http://localhost:8000  ^(Swagger: /docs^)
"%PYTHON%" -m uvicorn app.main:app --reload --port 8000
exit /b %ERRORLEVEL%

:frontend
cd /d "%~dp0frontend"
if exist "node_modules\.bin\vite.cmd" (
  echo [TeamFlow] Frontend dev server starting...
  call node_modules\.bin\vite.cmd
  exit /b %ERRORLEVEL%
)
if not exist "node_modules\" (
  echo [TeamFlow] node_modules not found. Run setup.cmd first.
  exit /b 1
)
where npm.cmd >nul 2>&1
if errorlevel 1 (
  echo [TeamFlow] npm not in PATH. Run setup.cmd or install Node.js.
  exit /b 1
)
echo [TeamFlow] Frontend dev server starting...
call npm.cmd run dev
exit /b %ERRORLEVEL%
