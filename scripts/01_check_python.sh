#!/bin/bash
# Check Python version (>=3.10)

echo "🐍 Checking Python version..."
echo "======================================"

# Check if python3 exists
if ! command -v python3 &> /dev/null; then
    echo "❌ python3 not found!"
    echo "   Please install Python 3.10 or higher"
    exit 1
fi

# Get Python version
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo "✅ Found Python: $PYTHON_VERSION"

# Extract major and minor version
MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)

# Check if version >= 3.10
if [ "$MAJOR" -lt 3 ] || ([ "$MAJOR" -eq 3 ] && [ "$MINOR" -lt 10 ]); then
    echo "❌ Python version must be >= 3.10"
    echo "   Current version: $PYTHON_VERSION"
    exit 1
fi

echo "✅ Python version check passed!"
echo ""
echo "Python location: $(which python3)"
echo "Pip location: $(which pip3)"

exit 0

