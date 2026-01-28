@echo off
REM ===================================================================
REM Outfit Recommender PWA - Quick Setup Script for Windows
REM ===================================================================

echo.
echo ╔════════════════════════════════════════════════════════════════╗
echo ║     👗 Outfit Recommender PWA - Installation Script           ║
echo ╚════════════════════════════════════════════════════════════════╝
echo.

REM Check Python installation
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

echo ✅ Python found
python --version
echo.

REM Navigate to backend
cd pwa_backend
echo 📁 Changed to: %cd%
echo.

REM Create virtual environment
echo 🔧 Creating virtual environment...
python -m venv venv
if errorlevel 1 (
    echo ❌ Failed to create virtual environment
    pause
    exit /b 1
)
echo ✅ Virtual environment created
echo.

REM Activate virtual environment
echo 🚀 Activating virtual environment...
call venv\Scripts\activate.bat
echo ✅ Virtual environment activated
echo.

REM Upgrade pip
echo ⬆️  Upgrading pip...
python -m pip install --upgrade pip >nul 2>&1
echo ✅ pip upgraded
echo.

REM Install dependencies
echo 📦 Installing dependencies from requirements.txt...
pip install -r requirements.txt
if errorlevel 1 (
    echo ❌ Failed to install dependencies
    echo Check your internet connection and try again
    pause
    exit /b 1
)
echo ✅ Dependencies installed
echo.

REM Setup .env file
echo 🔐 Setting up environment configuration...
if not exist .env (
    copy .env.example .env
    echo ✅ Created .env file (remember to add WEATHER_API_KEY)
) else (
    echo ℹ️  .env file already exists
)
echo.

REM Create uploads directory
if not exist ..\pwa_backend\uploads (
    mkdir ..\pwa_backend\uploads
    echo ✅ Created uploads directory
)

REM Done
echo.
echo ╔════════════════════════════════════════════════════════════════╗
echo ║               ✅ Installation Complete!                       ║
echo ╠════════════════════════════════════════════════════════════════╣
echo ║                                                                ║
echo ║  Next steps:                                                   ║
echo ║  1. Edit pwa_backend/.env and add your WEATHER_API_KEY       ║
echo ║     Get one free from: https://openweathermap.org/api        ║
echo ║                                                                ║
echo ║  2. Run the development server:                               ║
echo ║     python run.py                                             ║
echo ║                                                                ║
echo ║  3. Open in your browser:                                     ║
echo ║     http://localhost:5000                                     ║
echo ║                                                                ║
echo ║  Documentation:                                                ║
echo ║  - README.md - Overview and features                          ║
echo ║  - SETUP.md - Detailed installation guide                    ║
echo ║  - ARCHITECTURE.md - Technical architecture                   ║
echo ║  - API.md - API reference                                     ║
echo ║                                                                ║
echo ╚════════════════════════════════════════════════════════════════╝
echo.
pause
