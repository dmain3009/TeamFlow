@echo off
setlocal EnableExtensions
cd /d "%~dp0frontend"

if not exist "node_modules\" (
  echo [TeamFlow] node_modules not found. Run: cd frontend ^& npm install
  exit /b 1
)

echo [TeamFlow] Frontend dev server starting...
call npm.cmd run dev
