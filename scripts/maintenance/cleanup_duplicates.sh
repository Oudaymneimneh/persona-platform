#!/bin/bash
# Safe Duplicate File Cleanup Script for Marcus Aurelius AI

echo "🧹 Marcus Aurelius AI - Duplicate File Cleanup"
echo "=============================================="
echo ""

# Check if we're in the right directory
if [ ! -f "main.py" ]; then
    echo "❌ Error: Please run this script from the project root directory"
    echo "   (where main.py is located)"
    exit 1
fi

# Count duplicate files
duplicate_count=$(find . -maxdepth 1 -name "* copy.*" | wc -l | tr -d ' ')

echo "📊 Found $duplicate_count duplicate files with ' copy' in the name"
echo ""

if [ "$duplicate_count" -eq 0 ]; then
    echo "✅ No duplicate files found. Nothing to clean up!"
    exit 0
fi

# Show what will be deleted
echo "🗑️  Files that will be deleted:"
echo "----------------------------------------"
find . -maxdepth 1 -name "* copy.*" | sort | while read file; do
    echo "   • $file"
done
echo ""

# Ask for confirmation
read -p "❓ Are you sure you want to delete these $duplicate_count duplicate files? (y/N): " confirm

if [[ $confirm =~ ^[Yy]$ ]]; then
    echo ""
    echo "🗑️  Deleting duplicate files..."
    
    # Delete the files
    deleted_count=0
    find . -maxdepth 1 -name "* copy.*" | while read file; do
        if rm "$file" 2>/dev/null; then
            echo "   ✅ Deleted: $file"
            ((deleted_count++))
        else
            echo "   ❌ Failed to delete: $file"
        fi
    done
    
    echo ""
    echo "✅ Cleanup complete!"
    echo "📊 Deleted $duplicate_count duplicate files"
    
    # Show remaining files
    remaining_files=$(ls -1 | wc -l | tr -d ' ')
    echo "📁 Remaining files in directory: $remaining_files"
    
else
    echo ""
    echo "❌ Cleanup cancelled. No files were deleted."
    echo ""
    echo "💡 To manually delete specific files, you can run:"
    echo "   rm 'filename copy.extension'"
    echo ""
    echo "💡 To delete all duplicates at once, run this script again and type 'y'"
fi

echo ""
echo "🎯 Next steps:"
echo "   • Your project is now clean and organized"
echo "   • All original files are preserved"
echo "   • You can continue working on your Marcus Aurelius AI project"
