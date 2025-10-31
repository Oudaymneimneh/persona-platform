#!/bin/bash
# Install requirements.txt

echo "📥 Installing requirements..."
echo "======================================"

# Check if .venv exists
if [ ! -d ".venv" ]; then
    echo "❌ .venv not found!"
    echo "   Run task '02: Create .venv + Upgrade pip' first"
    exit 1
fi

# Check if requirements.txt exists
if [ ! -f "requirements.txt" ]; then
    echo "❌ requirements.txt not found!"
    exit 1
fi

# Activate virtual environment
echo "Activating .venv..."
source .venv/bin/activate

# Install requirements
echo ""
echo "Installing packages from requirements.txt..."
echo "(This may take a few minutes...)"
echo ""

pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo ""
    echo "❌ Failed to install some packages"
    echo "   Check the error messages above"
    exit 1
fi

echo ""
echo "✅ All packages installed successfully!"
echo ""
echo "Installed packages:"
pip list | head -20
echo "... (run 'pip list' to see all)"

exit 0

