#!/bin/bash
# Remove Frontend Components from Marcus Aurelius AI

echo "🗑️ Marcus Aurelius AI - Frontend Removal"
echo "========================================"
echo ""

# Check if we're in the right directory
if [ ! -f "main.py" ]; then
    echo "❌ Error: Please run this script from the project root directory"
    exit 1
fi

echo "📊 Current project structure:"
echo "   • Components: $(ls components/ 2>/dev/null | wc -l | tr -d ' ') files"
echo "   • Pages: $(ls pages/ 2>/dev/null | wc -l | tr -d ' ') files"
echo "   • Assets: $(ls assets/ 2>/dev/null | wc -l | tr -d ' ') files"
echo ""

echo "🗑️ Removing frontend components..."

# Remove frontend directories
echo "📁 Removing frontend directories..."
rm -rf components/
echo "   ✅ Removed components/ directory"

rm -rf pages/
echo "   ✅ Removed pages/ directory"

rm -rf assets/
echo "   ✅ Removed assets/ directory"

# Remove frontend-related files
echo "📄 Removing frontend-related files..."
rm -f requirements_streamlit.txt
echo "   ✅ Removed requirements_streamlit.txt"

rm -f main.py
echo "   ✅ Removed main.py (Streamlit app entry point)"

# Remove frontend-related scripts
echo "🔧 Removing frontend-related scripts..."
rm -f scripts/setup_streamlit.sh 2>/dev/null
echo "   ✅ Removed setup_streamlit.sh"

# Remove frontend-related tests
echo "🧪 Removing frontend-related tests..."
rm -f tests/test_streamlit_app.py 2>/dev/null
echo "   ✅ Removed test_streamlit_app.py"

# Remove frontend-related examples
echo "📚 Removing frontend-related examples..."
rm -f examples/demo_backend.py 2>/dev/null
echo "   ✅ Removed demo_backend.py"

# Update requirements.txt to remove streamlit
echo "📋 Updating requirements.txt..."
if [ -f "requirements.txt" ]; then
    # Remove streamlit and related packages
    sed -i '' '/streamlit/d' requirements.txt
    sed -i '' '/streamlit-option-menu/d' requirements.txt
    sed -i '' '/streamlit-aggrid/d' requirements.txt
    echo "   ✅ Removed Streamlit dependencies from requirements.txt"
fi

# Remove frontend-related documentation
echo "📚 Removing frontend-related documentation..."
rm -f docs/README_STREAMLIT.md 2>/dev/null
echo "   ✅ Removed README_STREAMLIT.md"

# Clean up any remaining frontend references in remaining files
echo "🧹 Cleaning up frontend references..."

# Update PROJECT_STRUCTURE.md
if [ -f "PROJECT_STRUCTURE.md" ]; then
    sed -i '' '/components\//d' PROJECT_STRUCTURE.md
    sed -i '' '/pages\//d' PROJECT_STRUCTURE.md
    sed -i '' '/assets\//d' PROJECT_STRUCTURE.md
    sed -i '' '/main\.py/d' PROJECT_STRUCTURE.md
    sed -i '' '/requirements_streamlit/d' PROJECT_STRUCTURE.md
    echo "   ✅ Updated PROJECT_STRUCTURE.md"
fi

# Update README.md
if [ -f "README.md" ]; then
    sed -i '' '/Streamlit/d' README.md
    sed -i '' '/streamlit/d' README.md
    sed -i '' '/Web Application/d' README.md
    sed -i '' '/UI Components/d' README.md
    echo "   ✅ Updated README.md"
fi

echo ""
echo "📊 Frontend removal complete!"
echo ""

# Show remaining structure
echo "📁 Remaining project structure:"
echo "==============================="
echo ""
echo "🧠 Core AI System:"
ls core/ 2>/dev/null | sed 's/^/   • /' || echo "   (core/ directory)"
echo ""

echo "🤖 AI Processing:"
ls ai/ 2>/dev/null | sed 's/^/   • /' || echo "   (ai/ directory)"
echo ""

echo "🎭 Character System:"
ls characters/ 2>/dev/null | sed 's/^/   • /' || echo "   (characters/ directory)"
echo ""

echo "⚙️ Configuration:"
ls config/ 2>/dev/null | sed 's/^/   • /' || echo "   (config/ directory)"
echo ""

echo "💾 Data & Database:"
ls data/ 2>/dev/null | sed 's/^/   • /' || echo "   (data/ directory)"
ls db/ 2>/dev/null | sed 's/^/   • /' || echo "   (db/ directory)"
echo ""

echo "🛠️ Tools & Scripts:"
ls tools/ 2>/dev/null | sed 's/^/   • /' || echo "   (tools/ directory)"
ls scripts/ 2>/dev/null | sed 's/^/   • /' || echo "   (scripts/ directory)"
echo ""

echo "📚 Documentation:"
ls docs/ 2>/dev/null | wc -l | xargs echo "   • $(cat) documentation files"
echo ""

echo "✅ Frontend removal complete!"
echo ""
echo "🎯 What remains:"
echo "   • 🧠 Core AI system (RAG, personality, reasoning)"
echo "   • 🤖 AI processing components"
echo "   • 🎭 Marcus Aurelius character system"
echo "   • 💾 Knowledge base and database"
echo "   • 🛠️ Development tools and scripts"
echo "   • 📚 Complete documentation"
echo ""
echo "🚀 Your project is now a pure backend AI system!"
echo "   • No web interface"
echo "   • No Streamlit dependencies"
echo "   • Focus on AI core functionality"
echo "   • Ready for API or CLI integration"
