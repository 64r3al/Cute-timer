@echo off
setlocal
cd /d "%~dp0"
title Cute Timer - Study Club

if exist "dist\CuteTimer\CuteTimer.exe" (
    start "Cute Timer" "dist\CuteTimer\CuteTimer.exe"
    exit /b 0
)

where py >nul 2>nul
if errorlevel 1 (
    echo Python 3.10 or newer was not found.
    echo Install Python from https://www.python.org/downloads/ and enable the Python Launcher.
    echo Then double-click START_CUTE_TIMER.bat again.
    pause
    exit /b 1
)

py -3 -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)"
if errorlevel 1 (
    echo Python 3.10 or newer is required. Install it from https://www.python.org/downloads/.
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo [1/3] Creating the Cute Timer environment...
    py -3 -m venv .venv
    if errorlevel 1 goto :failed
)

.venv\Scripts\python.exe -c "import PySide6" >nul 2>nul
if errorlevel 1 (
    echo [2/3] Installing Cute Timer's required packages...
    .venv\Scripts\python.exe -m pip install --disable-pip-version-check -r requirements.txt
    if errorlevel 1 goto :failed
)

echo [3/3] Starting Cute Timer...
.venv\Scripts\python.exe -m app.main
if errorlevel 1 goto :failed
exit /b 0

:failed
echo.
echo Cute Timer could not start. The error above may help identify the issue.
pause
exit /b 1
