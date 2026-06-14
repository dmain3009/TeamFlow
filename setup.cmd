@echo off
setlocal EnableExtensions
call "%~dp0_env.cmd"

if /i "%~1"=="shortcut" goto shortcut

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
echo   Prod:     start.cmd
echo   Dev:      dev.cmd backend  ^&  dev.cmd frontend
echo   Shortcut: setup.cmd shortcut
goto :eof

:shortcut
set "ROOT=%~dp0"
set "ROOT=%ROOT:~0,-1%"
set "TARGET=%ROOT%\start.cmd"

powershell -NoProfile -Command ^
  "$root='%ROOT%';" ^
  "$target='%TARGET%';" ^
  "$desktop=[Environment]::GetFolderPath('Desktop');" ^
  "if (-not $desktop -or -not (Test-Path -LiteralPath $desktop)) { $desktop=$root };" ^
  "$link=Join-Path $desktop 'TeamFlow.lnk';" ^
  "$icon=Join-Path $root 'assets\teamflow-icon.ico';" ^
  "$s=(New-Object -ComObject WScript.Shell).CreateShortcut($link);" ^
  "$s.TargetPath=$target;" ^
  "$s.WorkingDirectory=$root;" ^
  "$s.Description='TeamFlow — запуск приложения';" ^
  "if (Test-Path -LiteralPath $icon) { $s.IconLocation=$icon };" ^
  "$s.Save();" ^
  "Write-Output $link"

if errorlevel 1 (
  echo [TeamFlow] Failed to create shortcut.
  exit /b 1
)

echo [TeamFlow] Shortcut created. Double-click it to build, start, and open the app.
exit /b 0
