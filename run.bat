@echo off
cd /d "%~dp0"

echo Starting Disaster Rescue Management System...
echo.

if not exist "venv\Scripts\python.exe" (
    echo ERROR: Python virtual environment not found.
    pause
    exit /b 1
)

start "" http://127.0.0.1:5000

venv\Scripts\python.exe app.py

pause