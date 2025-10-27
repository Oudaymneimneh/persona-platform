#!/bin/bash
# Project Organization Script for Marcus Aurelius AI

echo "🏗️ Marcus Aurelius AI - Project Organization"
echo "============================================="
echo ""

# Check if we're in the right directory
if [ ! -f "main.py" ]; then
    echo "❌ Error: Please run this script from the project root directory"
    exit 1
fi

echo "📊 Current state: $(ls -1 | wc -l | tr -d ' ') files in root directory"
echo ""

# Create organized directory structure
echo "🏗️ Creating organized directory structure..."

# Documentation directory
mkdir -p docs/
echo "   ✅ Created docs/ directory"

# Scripts directory
mkdir -p scripts/
echo "   ✅ Created scripts/ directory"

# Tools directory
mkdir -p tools/
echo "   ✅ Created tools/ directory"

# Examples directory
mkdir -p examples/
echo "   ✅ Created examples/ directory"

# Tests directory (if it doesn't exist)
mkdir -p tests/
echo "   ✅ Created tests/ directory"

echo ""
echo "📁 Moving files to organized structure..."

# Move documentation files
echo "📄 Moving documentation files..."
mv ARCHITECTURE.md docs/ 2>/dev/null && echo "   ✅ Moved ARCHITECTURE.md"
mv BACKEND_VISUALIZATION.md docs/ 2>/dev/null && echo "   ✅ Moved BACKEND_VISUALIZATION.md"
mv BACKEND_VISUALIZATION_SUMMARY.md docs/ 2>/dev/null && echo "   ✅ Moved BACKEND_VISUALIZATION_SUMMARY.md"
mv CHANGES_SUMMARY.md docs/ 2>/dev/null && echo "   ✅ Moved CHANGES_SUMMARY.md"
mv CLAUDE_GPT4_ONLY.md docs/ 2>/dev/null && echo "   ✅ Moved CLAUDE_GPT4_ONLY.md"
mv DEPLOYMENT_GUIDE.md docs/ 2>/dev/null && echo "   ✅ Moved DEPLOYMENT_GUIDE.md"
mv IMPLEMENTATION_SUMMARY.md docs/ 2>/dev/null && echo "   ✅ Moved IMPLEMENTATION_SUMMARY.md"
mv MIGRATION_COMPLETE.md docs/ 2>/dev/null && echo "   ✅ Moved MIGRATION_COMPLETE.md"
mv MIGRATION_STATUS.md docs/ 2>/dev/null && echo "   ✅ Moved MIGRATION_STATUS.md"
mv PRODUCTION_SETUP.md docs/ 2>/dev/null && echo "   ✅ Moved PRODUCTION_SETUP.md"
mv QUICKSTART.md docs/ 2>/dev/null && echo "   ✅ Moved QUICKSTART.md"
mv README_MARCUS_AI.md docs/ 2>/dev/null && echo "   ✅ Moved README_MARCUS_AI.md"
mv README_STREAMLIT.md docs/ 2>/dev/null && echo "   ✅ Moved README_STREAMLIT.md"
mv START_HERE.md docs/ 2>/dev/null && echo "   ✅ Moved START_HERE.md"
mv VISUALIZATION_ISSUES_FIXED.md docs/ 2>/dev/null && echo "   ✅ Moved VISUALIZATION_ISSUES_FIXED.md"
mv VISUALIZATION_README.md docs/ 2>/dev/null && echo "   ✅ Moved VISUALIZATION_README.md"

# Move scripts
echo "🔧 Moving scripts..."
mv quick_start.sh scripts/ 2>/dev/null && echo "   ✅ Moved quick_start.sh"
mv setup.sh scripts/ 2>/dev/null && echo "   ✅ Moved setup.sh"
mv setup_streamlit.sh scripts/ 2>/dev/null && echo "   ✅ Moved setup_streamlit.sh"
mv cleanup_duplicates.sh scripts/ 2>/dev/null && echo "   ✅ Moved cleanup_duplicates.sh"
mv organize_project.sh scripts/ 2>/dev/null && echo "   ✅ Moved organize_project.sh"

# Move tools
echo "🛠️ Moving tools..."
mv run_visualization.sh tools/ 2>/dev/null && echo "   ✅ Moved run_visualization.sh"
mv visualize_backend.py tools/ 2>/dev/null && echo "   ✅ Moved visualize_backend.py"
mv backend_dashboard.py tools/ 2>/dev/null && echo "   ✅ Moved backend_dashboard.py"
mv simple_backend_viewer.py tools/ 2>/dev/null && echo "   ✅ Moved simple_backend_viewer.py"

# Move examples
echo "📚 Moving examples..."
mv demo_backend.py examples/ 2>/dev/null && echo "   ✅ Moved demo_backend.py"
mv quick_backend_demo.py examples/ 2>/dev/null && echo "   ✅ Moved quick_backend_demo.py"
mv example.py examples/ 2>/dev/null && echo "   ✅ Moved example.py"

# Move test files
echo "🧪 Moving test files..."
mv test_app.py tests/ 2>/dev/null && echo "   ✅ Moved test_app.py"
mv test_streamlit_app.py tests/ 2>/dev/null && echo "   ✅ Moved test_streamlit_app.py"
mv test_system.py tests/ 2>/dev/null && echo "   ✅ Moved test_system.py"
mv setup_check.py tests/ 2>/dev/null && echo "   ✅ Moved setup_check.py"

# Move utility files
echo "🔧 Moving utility files..."
mv create_collections.py scripts/ 2>/dev/null && echo "   ✅ Moved create_collections.py"

echo ""
echo "📊 Organization complete!"
echo ""

# Show new structure
echo "📁 New project structure:"
echo "========================="
echo ""
echo "📄 docs/ - All documentation"
ls docs/ | head -5 | sed 's/^/   • /'
if [ $(ls docs/ | wc -l) -gt 5 ]; then
    echo "   ... and $(($(ls docs/ | wc -l) - 5)) more files"
fi

echo ""
echo "🔧 scripts/ - Setup and utility scripts"
ls scripts/ | head -5 | sed 's/^/   • /'
if [ $(ls scripts/ | wc -l) -gt 5 ]; then
    echo "   ... and $(($(ls scripts/ | wc -l) - 5)) more files"
fi

echo ""
echo "🛠️ tools/ - Visualization and monitoring tools"
ls tools/ | head -5 | sed 's/^/   • /'
if [ $(ls tools/ | wc -l) -gt 5 ]; then
    echo "   ... and $(($(ls tools/ | wc -l) - 5)) more files"
fi

echo ""
echo "📚 examples/ - Demo and example files"
ls examples/ | head -5 | sed 's/^/   • /'
if [ $(ls examples/ | wc -l) -gt 5 ]; then
    echo "   ... and $(($(ls examples/ | wc -l) - 5)) more files"
fi

echo ""
echo "🧪 tests/ - Test files"
ls tests/ | head -5 | sed 's/^/   • /'
if [ $(ls tests/ | wc -l) -gt 5 ]; then
    echo "   ... and $(($(ls tests/ | wc -l) - 5)) more files"
fi

echo ""
echo "📊 Root directory now has: $(ls -1 | wc -l | tr -d ' ') files"
echo ""

# Show remaining files in root
echo "📁 Remaining files in root directory:"
echo "====================================="
ls -1 | grep -v "^\.$" | grep -v "^\.\.$" | head -10 | sed 's/^/   • /'
if [ $(ls -1 | grep -v "^\.$" | grep -v "^\.\.$" | wc -l) -gt 10 ]; then
    echo "   ... and $(($(ls -1 | grep -v "^\.$" | grep -v "^\.\.$" | wc -l) - 10)) more files"
fi

echo ""
echo "✅ Project organization complete!"
echo ""
echo "🎯 Benefits of this structure:"
echo "   • 📄 docs/ - All documentation in one place"
echo "   • 🔧 scripts/ - Setup and utility scripts organized"
echo "   • 🛠️ tools/ - Visualization tools separated"
echo "   • 📚 examples/ - Demo files clearly marked"
echo "   • 🧪 tests/ - Test files organized"
echo "   • 🏠 Root directory - Only essential project files"
echo ""
echo "🚀 Next steps:"
echo "   • Update any scripts that reference moved files"
echo "   • Your project is now clean and professional"
echo "   • Easy to navigate and maintain"
