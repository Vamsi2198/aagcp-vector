@echo off
REM AAGCP-Vector API Quick Start (Windows)

echo ======================================
echo AAGCP-Vector API Server
echo ======================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python not found. Please install Python 3.9+
    pause
    exit /b 1
)

REM Check if requirements are installed
python -c "import fastapi" >nul 2>&1
if %errorlevel% neq 0 (
    echo.
    echo Installing dependencies...
    pip install -r requirements-api.txt
    if %errorlevel% neq 0 (
        echo ERROR: Failed to install dependencies
        pause
        exit /b 1
    )
)

echo.
echo Starting AAGCP-Vector API Server...
echo.
echo API will be available at: http://localhost:8000
echo Interactive Docs: http://localhost:8000/docs
echo.
echo Press Ctrl+C to stop the server
echo.

python -m uvicorn api:app --reload --host 0.0.0.0 --port 8000

pause
