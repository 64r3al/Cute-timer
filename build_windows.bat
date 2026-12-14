@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" py -3 -m venv .venv
if errorlevel 1 goto :failed
.venv\Scripts\python.exe -m pip install --disable-pip-version-check -r requirements-dev.txt
if errorlevel 1 goto :failed
.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean --windowed --name CuteTimer --paths . --collect-all PySide6 app\main.py
if errorlevel 1 goto :failed
echo.
echo Build complete: dist\CuteTimer\CuteTimer.exe
echo Share the full dist\CuteTimer folder, not just the EXE.
pause
exit /b 0
:failed
echo Build failed. Review the error above.
pause
exit /b 1
