#!/bin/bash
# Create new GitHub repo and push code

echo "============================================="
echo "Creating persona-platform on GitHub"
echo "============================================="
echo ""
echo "Option 1: Create repo via GitHub website (recommended)"
echo "1. Go to: https://github.com/new"
echo "2. Repository name: persona-platform"
echo "3. Description: Marcus AI extraction pipeline with GraphQL API"
echo "4. Keep it Private (or Public if you prefer)"
echo "5. DO NOT initialize with README/license"
echo "6. Click 'Create repository'"
echo ""
echo "Option 2: Create via GitHub CLI (if installed)"
echo "gh repo create Oudaymneimneh/persona-platform --private --source=. --remote=persona --push"
echo ""
read -p "Have you created the repo? (y/n) " -n 1 -r
echo ""

if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo ""
    echo "Adding new remote..."
    
    # Check if remote already exists
    if git remote get-url persona &> /dev/null; then
        echo "Remote 'persona' already exists"
    else
        echo "Please enter your GitHub username (should be Oudaymneimneh):"
        read GITHUB_USER
        
        git remote add persona https://github.com/${GITHUB_USER}/persona-platform.git
        
        echo ""
        echo "Pushing to new repo..."
        git push -u persona main
        
        echo ""
        echo "✓ Done! Repository: https://github.com/${GITHUB_USER}/persona-platform"
        echo ""
        echo "Now go to Railway and you should see 'persona-platform' in the list!"
    fi
else
    echo "After creating the repo, run:"
    echo "  git remote add persona https://github.com/Oudaymneimneh/persona-platform.git"
    echo "  git push -u persona main"
fi


