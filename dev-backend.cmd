@echo off
setlocal EnableExtensions
cd /d "%~dp0backend"

set "PYTHON=venv\Scripts\python.exe"
if not exist "%PYTHON%" (
  echo [TeamFlow] venv not found. Run setup.cmd first.
  exit /b 1
)

echo [TeamFlow] Backend: http://localhost:8000  ^(Swagger: /docs^)
"%PYTHON%" -m uvicorn app.main:app --reload --port 8000
