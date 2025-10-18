@echo off
REM Quick start script for Smart Vision Assistant on Windows

echo ============================================================
echo  Smart Vision Assistant - Windows Launcher
echo ============================================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found!
    echo Please install Python from https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation.
    pause
    exit /b 1
)

echo Starting Smart Vision Assistant...
echo.
echo Press Ctrl+C or 'q' in the window to quit.
echo.

REM Run the application
python main.py

echo.
echo Application closed.
pause

