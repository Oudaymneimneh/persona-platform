#!/bin/bash

# Marcus Aurelius AI - Quick Start Script

echo "🏛️ Marcus Aurelius AI - Quick Start"
echo "=================================="

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found. Please run setup first."
    exit 1
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "📝 Creating .env file from template..."
    cp env.example .env
    echo "⚠️ Please edit .env file with your credentials before running the app."
    echo "   See PRODUCTION_SETUP.md for detailed instructions."
    exit 1
fi

# Run setup check
echo "🧪 Running setup check..."
python setup_check.py

if [ $? -eq 0 ]; then
    echo ""
    echo "🚀 Starting Marcus Aurelius AI..."
    echo "   Open your browser to: http://localhost:8501"
    echo "   Press Ctrl+C to stop the application"
    echo ""
    streamlit run main.py
else
    echo ""
    echo "⚠️ Setup incomplete. Please configure your credentials:"
    echo "   1. Edit .env file with your API keys"
    echo "   2. Set up Astra DB database"
    echo "   3. Run this script again"
    echo ""
    echo "📖 See PRODUCTION_SETUP.md for detailed instructions."
fi


