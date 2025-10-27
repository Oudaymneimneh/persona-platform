#!/bin/bash
# Verify installed packages match requirements.txt

echo "🔍 Verifying dependencies..."
echo "======================================"

# Check if .venv exists
if [ ! -d ".venv" ]; then
    echo "❌ .venv not found!"
    echo "   Run task '02: Create .venv + Upgrade pip' first"
    exit 1
fi

# Activate virtual environment
source .venv/bin/activate

echo ""
echo "📋 Checking requirements.txt against installed packages..."
echo ""

# Extract package names from requirements.txt (ignore comments and version specifiers)
MISSING=0
WARNINGS=0

while IFS= read -r line; do
    # Skip empty lines and comments
    if [[ -z "$line" ]] || [[ "$line" =~ ^#.*$ ]]; then
        continue
    fi
    
    # Extract package name (before >=, ==, etc.)
    PKG=$(echo "$line" | sed 's/[><=!].*//' | xargs)
    
    # Skip if empty
    if [[ -z "$PKG" ]]; then
        continue
    fi
    
    # Check if package is installed
    if pip show "$PKG" &> /dev/null; then
        VERSION=$(pip show "$PKG" | grep "^Version:" | awk '{print $2}')
        echo "✅ $PKG ($VERSION)"
    else
        echo "❌ $PKG - NOT INSTALLED"
        MISSING=$((MISSING + 1))
    fi
done < requirements.txt

echo ""
echo "======================================"

if [ $MISSING -gt 0 ]; then
    echo "❌ $MISSING package(s) missing!"
    echo "   Run task '03: Install requirements.txt'"
    exit 1
fi

echo "✅ All required packages are installed!"
echo ""

# Check for PostgreSQL
echo "🔍 Checking PostgreSQL connection..."
if docker ps | grep -q marcus-postgres; then
    echo "✅ PostgreSQL container is running"
else
    echo "⚠️  PostgreSQL container not running"
    echo "   Run: docker-compose up -d postgres"
fi

echo ""
echo "📊 Summary:"
echo "   - Python: $(python3 --version | awk '{print $2}')"
echo "   - Pip: $(pip --version | awk '{print $2}')"
echo "   - Installed packages: $(pip list | wc -l | xargs)"
echo "   - Virtual environment: .venv"

exit 0

