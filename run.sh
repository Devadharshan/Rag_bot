#!/bin/bash
# Quick start script for the RAG Chatbot

echo "🤖 RAG Chatbot Quick Start"
echo "=========================="
echo ""

# Check if Python is installed
if ! command -v python &> /dev/null; then
    echo "❌ Python is not installed. Please install Python 3.8 or higher."
    exit 1
fi

echo "✓ Python found"

# Check if pip is installed
if ! command -v pip &> /dev/null; then
    echo "❌ pip is not installed."
    exit 1
fi

echo "✓ pip found"

# Create virtual environment
echo ""
echo "📦 Creating virtual environment..."
python -m venv venv

# Activate virtual environment
echo "🔌 Activating virtual environment..."
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    source venv/Scripts/activate
else
    source venv/bin/activate
fi

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Create .env file from template
if [ ! -f .env ]; then
    echo ""
    echo "⚙️  Creating .env file..."
    cp .env.example .env
    echo "❌ ERROR: You need to add your OpenAI API key to .env file"
    echo ""
    echo "Steps:"
    echo "1. Get API key from: https://platform.openai.com/api-keys"
    echo "2. Edit .env file and replace 'your_openai_api_key_here' with your actual key"
    echo "3. Run: python main.py"
    exit 1
fi

# Check if .env has API key
if grep -q "your_openai_api_key_here" .env; then
    echo ""
    echo "❌ ERROR: OpenAI API key not configured"
    echo ""
    echo "Please edit .env file and add your API key from:"
    echo "https://platform.openai.com/api-keys"
    exit 1
fi

echo ""
echo "✓ All dependencies installed"
echo ""
echo "🚀 Starting RAG Chatbot..."
echo ""
echo "API will be available at: http://127.0.0.1:8000"
echo "API Documentation: http://127.0.0.1:8000/docs"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Start the application
python main.py
