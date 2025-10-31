#!/bin/bash
# =====================================================
# Frontend Setup Script (Replit)
# =====================================================

set -e

GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo "============================================="
echo "Marcus AI - Frontend Setup (Replit)"
echo "============================================="
echo ""

echo -e "${BLUE}Step 1: Copy Files to Replit${NC}"
echo ""
echo "Copy these directories to your Replit project:"
echo ""
echo "1. replit-client/lib/ → <replit-root>/lib/"
echo "2. replit-client/hooks/ → <replit-root>/hooks/"
echo "3. replit-client/components/ → <replit-root>/components/"
echo "4. replit-client/pages/ → <replit-root>/pages/"
echo "5. replit-client/styles/ → <replit-root>/styles/"
echo "6. replit-client/package.json → <replit-root>/package.json (merge)"
echo "7. replit-client/tailwind.config.js → <replit-root>/"
echo ""
echo "Files to copy:"
echo "  lib/apolloClient.ts"
echo "  hooks/useDashboard.ts"
echo "  components/Dashboard.tsx"
echo "  pages/_app.tsx"
echo "  pages/index.tsx"
echo "  styles/globals.css"
echo ""
read -p "Press Enter when files are copied..."

echo ""
echo -e "${BLUE}Step 2: Install Dependencies in Replit${NC}"
echo ""
echo "Run in Replit Shell:"
echo "  npm install @apollo/client graphql graphql-ws"
echo "  npm install -D tailwindcss postcss autoprefixer"
echo "  npm install -D @types/node @types/react @types/react-dom"
echo ""
read -p "Press Enter when dependencies are installed..."

echo ""
echo -e "${BLUE}Step 3: Configure Environment Variables${NC}"
echo ""
echo "Add these Secrets in Replit (Tools → Secrets):"
echo ""

# Read backend URL if available
if [ -f .railway-url ]; then
    BACKEND_URL=$(cat .railway-url)
else
    read -p "Enter your backend URL (from Railway/Render): " BACKEND_URL
fi

echo "NEXT_PUBLIC_GRAPHQL_URL=https://${BACKEND_URL}/graphql"
echo "NEXT_PUBLIC_GRAPHQL_WS_URL=wss://${BACKEND_URL}/graphql"
echo "NEXT_PUBLIC_API_KEY=$(openssl rand -hex 32)"
echo ""
read -p "Press Enter when secrets are added..."

echo ""
echo -e "${BLUE}Step 4: Initialize Tailwind CSS${NC}"
echo ""
echo "Run in Replit Shell:"
echo "  npx tailwindcss init -p"
echo ""
echo "Then replace tailwind.config.js with the one we provided."
echo ""
read -p "Press Enter when Tailwind is configured..."

echo ""
echo -e "${BLUE}Step 5: Test Locally${NC}"
echo ""
echo "Run in Replit:"
echo "  npm run dev"
echo ""
echo "Visit the Replit preview URL. You should see:"
echo "  - Dashboard header with gradient"
echo "  - 6 metric cards (Active Modules, Conversations, etc.)"
echo "  - Recent jobs list"
echo ""
read -p "Press Enter when local test is successful..."

echo ""
echo -e "${GREEN}=============================================${NC}"
echo -e "${GREEN}✓ Frontend setup complete!${NC}"
echo -e "${GREEN}=============================================${NC}"
echo ""
echo "Next: Test the full pipeline"
echo "  python scripts/test_integration.py"
echo ""

