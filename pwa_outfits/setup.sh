#!/bin/bash

# ===================================================================
# Outfit Recommender PWA - Quick Setup Script for macOS/Linux
# ===================================================================

echo ""
echo "╔════════════════════════════════════════════════════════════════╗"
echo "║     👗 Outfit Recommender PWA - Installation Script           ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

# Check Python installation
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 is not installed"
    echo "Please install Python 3.8+ using:"
    echo "  macOS: brew install python3"
    echo "  Ubuntu: sudo apt-get install python3"
    exit 1
fi

echo "✅ Python found"
python3 --version
echo ""

# Navigate to backend
cd pwa_backend || exit
echo "📁 Changed to: $(pwd)"
echo ""

# Create virtual environment
echo "🔧 Creating virtual environment..."
python3 -m venv venv
if [ $? -ne 0 ]; then
    echo "❌ Failed to create virtual environment"
    exit 1
fi
echo "✅ Virtual environment created"
echo ""

# Activate virtual environment
echo "🚀 Activating virtual environment..."
source venv/bin/activate
echo "✅ Virtual environment activated"
echo ""

# Upgrade pip
echo "⬆️  Upgrading pip..."
python -m pip install --upgrade pip > /dev/null 2>&1
echo "✅ pip upgraded"
echo ""

# Install dependencies
echo "📦 Installing dependencies from requirements.txt..."
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "❌ Failed to install dependencies"
    echo "Check your internet connection and try again"
    exit 1
fi
echo "✅ Dependencies installed"
echo ""

# Setup .env file
echo "🔐 Setting up environment configuration..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo "✅ Created .env file (remember to add WEATHER_API_KEY)"
else
    echo "ℹ️  .env file already exists"
fi
echo ""

# Create uploads directory
mkdir -p uploads
echo "✅ Created uploads directory"
echo ""

# Done
echo ""
echo "╔════════════════════════════════════════════════════════════════╗"
echo "║               ✅ Installation Complete!                       ║"
echo "╠════════════════════════════════════════════════════════════════╣"
echo "║                                                                ║"
echo "║  Next steps:                                                   ║"
echo "║  1. Edit pwa_backend/.env and add your WEATHER_API_KEY       ║"
echo "║     Get one free from: https://openweathermap.org/api        ║"
echo "║                                                                ║"
echo "║  2. Run the development server:                               ║"
echo "║     python run.py                                             ║"
echo "║                                                                ║"
echo "║  3. Open in your browser:                                     ║"
echo "║     http://localhost:5000                                     ║"
echo "║                                                                ║"
echo "║  Documentation:                                                ║"
echo "║  - README.md - Overview and features                          ║"
echo "║  - SETUP.md - Detailed installation guide                    ║"
echo "║  - ARCHITECTURE.md - Technical architecture                   ║"
echo "║  - API.md - API reference                                     ║"
echo "║                                                                ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""
