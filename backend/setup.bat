@echo off
REM AP Automation Backend Setup Script for Windows
REM This script sets up the backend environment quickly

setlocal enabledelayedexpansion

echo ==================================
echo AP Automation Backend Setup
echo ==================================
echo.

REM Check Python version
echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo X Python is not installed. Please install Python 3.9 or higher.
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo [OK] Python version: %PYTHON_VERSION%
echo.

REM Navigate to backend directory
cd /d "%~dp0"
echo Working directory: %CD%
echo.

REM Create virtual environment
echo Creating virtual environment...
if exist "venv" (
    echo Virtual environment already exists.
    set /p response="Remove and recreate? (y/n): "
    if /i "!response!"=="y" (
        rmdir /s /q venv
        python -m venv venv
    )
) else (
    python -m venv venv
)
echo [OK] Virtual environment ready
echo.

REM Activate virtual environment
echo Activating virtual environment...
if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
    echo [OK] Virtual environment activated
) else (
    echo X Failed to activate virtual environment
    exit /b 1
)
echo.

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip setuptools wheel >nul 2>&1
echo [OK] pip upgraded
echo.

REM Install dependencies
echo Installing dependencies from requirements.txt...
if exist "requirements.txt" (
    pip install -r requirements.txt
    echo [OK] Dependencies installed
) else (
    echo X requirements.txt not found
    exit /b 1
)
echo.

REM Check for .env file
echo Checking .env file...
if exist ".env" (
    echo [!] .env file already exists
    set /p response="Overwrite with template? (y/n): "
    if /i "!response!"=="y" (
        copy .env.example .env
        echo [OK] .env updated from template
    )
) else (
    if exist ".env.example" (
        copy .env.example .env
        echo [OK] .env created from template
    ) else (
        echo X .env.example not found
        exit /b 1
    )
)
echo.

echo Next steps:
echo 1. Edit the .env file with your configuration:
echo    notepad .env
echo.
echo 2. Required settings to update:
echo    - DATABASE_URL: Your PostgreSQL connection string
echo    - CLAUDE_API_KEY: Your Anthropic Claude API key
echo    - SECRET_KEY: Generate a random string (32 characters)
echo.

set /p response="Open .env in editor now? (y/n): "
if /i "!response!"=="y" (
    start notepad .env
)
echo.

REM Test imports
echo Testing Python imports...
python -c "import fastapi; import sqlalchemy; import anthropic" 2>nul
if %errorlevel% equ 0 (
    echo [OK] All required packages imported successfully
) else (
    echo X Some packages failed to import
    exit /b 1
)
echo.

REM Final instructions
echo ==================================
echo [OK] Setup Complete!
echo ==================================
echo.
echo To start the development server, run:
echo.
echo   python main.py
echo.
echo Or with uvicorn directly:
echo   uvicorn main:app --reload --host 0.0.0.0 --port 8000
echo.
echo API will be available at: http://localhost:8000
echo API Documentation: http://localhost:8000/docs
echo.
echo Next: Edit .env with your configuration and start the server
echo.
