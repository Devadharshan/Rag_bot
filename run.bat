@echo off
REM Quick start script for RAG Chatbot on Windows

echo.
echo 🤖 RAG Chatbot Quick Start
echo ==========================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed. Please install Python 3.8 or higher.
    echo Visit: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo ✓ Python found

REM Check if pip is installed
pip --version >nul 2>&1
if errorlevel 1 (
    echo ❌ pip is not installed.
    pause
    exit /b 1
)

echo ✓ pip found

REM Create virtual environment
echo.
echo 📦 Creating virtual environment...
python -m venv venv

echo 🔌 Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo 📥 Installing dependencies...
pip install -r requirements.txt

REM Create .env file from template
if not exist .env (
    echo.
    echo ⚙️  Creating .env file...
    copy .env.example .env
    echo ❌ ERROR: You need to add your OpenAI API key to .env file
    echo.
    echo Steps:
    echo 1. Get API key from: https://platform.openai.com/api-keys
    echo 2. Edit .env file and replace 'your_openai_api_key_here' with your actual key
    echo 3. Run: python main.py
    pause
    exit /b 1
)

REM Check if .env has API key
findstr "your_openai_api_key_here" .env >nul
if not errorlevel 1 (
    echo.
    echo ❌ ERROR: OpenAI API key not configured
    echo.
    echo Please edit .env file and add your API key from:
    echo https://platform.openai.com/api-keys
    pause
    exit /b 1
)

echo.
echo ✓ All dependencies installed
echo.
echo 🚀 Starting RAG Chatbot...
echo.
echo API will be available at: http://127.0.0.1:8000
echo API Documentation: http://127.0.0.1:8000/docs
echo.
echo Press Ctrl+C to stop the server
echo.

REM Start the application
python main.py

pause
