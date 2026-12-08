@echo off
setlocal
cd /d "%~dp0"
title AI Resume Studio Setup

echo [1/3] Creating virtual environment...
if not exist "venv\Scripts\python.exe" py -m venv venv
if errorlevel 1 (
    echo Failed to create virtual environment. Check that Python is installed.
    pause
    exit /b 1
)

echo [2/3] Updating pip...
"venv\Scripts\python.exe" -m pip install --upgrade pip
if errorlevel 1 goto :error

echo [3/3] Installing dependencies...
"venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto :error

echo.
echo Setup complete. Double-click "Run App.bat" to start AI Resume Studio.
pause
exit /b 0

:error
echo.
echo Setup failed. Read the error above and try again.
pause
exit /b 1
