#!/bin/bash

# Marcus Aurelius Unified AI - Setup Script
# This script sets up the complete environment

set -e  # Exit on error

echo "=========================================="
echo "Marcus Aurelius AI - Unified Setup"
echo "=========================================="
echo ""

# Check Python version
echo "📋 Checking Python version..."
python3 --version || { echo "❌ Python 3 not found. Please install Python 3.8+"; exit 1; }
echo "✅ Python OK"
echo ""

# Create virtual environment
echo "🔧 Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment already exists"
fi
echo ""

# Activate virtual environment
echo "⚡ Activating virtual environment..."
source venv/bin/activate
echo "✅ Virtual environment activated"
echo ""

# Upgrade pip
echo "📦 Upgrading pip..."
pip install --upgrade pip
echo "✅ pip upgraded"
echo ""

# Install requirements
echo "📦 Installing requirements..."
pip install -r requirements.txt
echo "✅ Requirements installed"
echo ""

# Create .env if it doesn't exist
echo "⚙️  Setting up configuration..."
if [ ! -f "config/.env" ]; then
    cp config/.env.template config/.env
    echo "✅ Created config/.env from template"
    echo "⚠️  IMPORTANT: Edit config/.env and add your API keys!"
else
    echo "✅ config/.env already exists"
fi
echo ""

# Create data directories
echo "📁 Creating data directories..."
mkdir -p data/chroma_db
mkdir -p data/conversations
mkdir -p logs
echo "✅ Data directories created"
echo ""

# Check if knowledge chunks exist
echo "📚 Checking knowledge base..."
if [ -f "data/final/semantic_chunks.json" ]; then
    chunk_count=$(python3 -c "import json; data=json.load(open('data/final/semantic_chunks.json')); print(len(data) if isinstance(data, list) else len(data.get('chunks', [])))")
    echo "✅ Knowledge base found: $chunk_count chunks"
else
    echo "⚠️  Knowledge base not found at data/final/semantic_chunks.json"
fi
echo ""

# Check if character YAML exists
echo "🎭 Checking character definition..."
if [ -f "characters/marcus_aurelius.yaml" ]; then
    echo "✅ Character definition found"
else
    echo "❌ Character definition not found at characters/marcus_aurelius.yaml"
fi
echo ""

# Check Ollama
echo "🤖 Checking Ollama (optional)..."
if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "✅ Ollama is running"
    echo "   Available models:"
    curl -s http://localhost:11434/api/tags | python3 -c "import json, sys; models = json.load(sys.stdin).get('models', []); [print(f\"   - {m['name']}\") for m in models]" 2>/dev/null || echo "   (unable to list models)"
else
    echo "⚠️  Ollama not running (optional - start with: ollama serve)"
    echo "   To install: https://ollama.ai"
fi
echo ""

echo "=========================================="
echo "✅ Setup Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Edit config/.env and add your API keys (at least one recommended)"
echo "2. If using Ollama: ollama pull llama3.1:70b"
echo "3. Run: source venv/bin/activate"
echo "4. Test: python3 -c 'from core import UnifiedReasoningEngine; engine = UnifiedReasoningEngine()'"
echo ""
echo "To start using Marcus:"
echo "  python3 -m core.reasoning_engine"
echo ""


