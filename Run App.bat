@echo off
setlocal
cd /d "%~dp0"
title AI Resume Studio

if not exist "venv\Scripts\python.exe" (
    echo Virtual environment not found. Run setup.bat first.
    pause
    exit /b 1
)

echo Starting AI Resume Studio...
"venv\Scripts\python.exe" -m streamlit run app.py
if errorlevel 1 (
    echo.
    echo The application stopped with an error. Read the terminal output above.
    pause
)
