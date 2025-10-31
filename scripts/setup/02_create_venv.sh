#!/bin/bash
# Create virtual environment and upgrade pip

echo "📦 Creating virtual environment..."
echo "======================================"

# Check if .venv already exists
if [ -d ".venv" ]; then
    echo "⚠️  .venv already exists"
    read -p "Do you want to recreate it? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Skipping venv creation"
        exit 0
    fi
    echo "🗑️  Removing old .venv..."
    rm -rf .venv
fi

# Create virtual environment
echo "Creating .venv with python3..."
python3 -m venv .venv

if [ $? -ne 0 ]; then
    echo "❌ Failed to create virtual environment"
    exit 1
fi

echo "✅ Virtual environment created"

# Activate and upgrade pip
echo ""
echo "⬆️  Upgrading pip..."
source .venv/bin/activate
pip install --upgrade pip

if [ $? -ne 0 ]; then
    echo "⚠️  Failed to upgrade pip, but continuing..."
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "To activate the virtual environment, run:"
echo "  source .venv/bin/activate"

exit 0

