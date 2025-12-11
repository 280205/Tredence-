@echo off
echo ================================================
echo Workflow Engine - Quick Start Script
echo ================================================
echo.

echo Checking Python installation...
python --version
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    pause
    exit /b 1
)

echo.
echo Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo Error: Failed to install dependencies
    pause
    exit /b 1
)

echo.
echo ================================================
echo Starting FastAPI Server...
echo ================================================
echo The server will start on http://localhost:8000
echo Press Ctrl+C to stop the server
echo.
echo API Documentation: http://localhost:8000/docs
echo.

python -m uvicorn app.main:app --reload
