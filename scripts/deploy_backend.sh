#!/bin/bash
# =====================================================
# Backend Deployment Script (Railway)
# =====================================================

set -e

GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo "============================================="
echo "Marcus AI - Backend Deployment (Railway)"
echo "============================================="
echo ""

# Check if Railway CLI is installed
if ! command -v railway &> /dev/null; then
    echo -e "${YELLOW}Railway CLI not found. Installing...${NC}"
    npm install -g @railway/cli
fi

echo -e "${BLUE}Step 1: Login to Railway${NC}"
railway login

echo ""
echo -e "${BLUE}Step 2: Initialize Railway Project${NC}"
if [ ! -f railway.toml ]; then
    railway init
else
    echo -e "${YELLOW}Railway already initialized${NC}"
fi

echo ""
echo -e "${BLUE}Step 3: Load Environment Variables${NC}"

if [ ! -f .env ]; then
    echo -e "${YELLOW}Warning: .env not found. Run ./scripts/setup_supabase.sh first${NC}"
    exit 1
fi

# Load .env
export $(cat .env | grep -v '^#' | xargs)

echo "Setting Railway environment variables..."
railway variables set SUPABASE_URL="$SUPABASE_URL"
railway variables set SUPABASE_SERVICE_KEY="$SUPABASE_SERVICE_KEY"
railway variables set SEMANTIC_SIMILARITY_THRESHOLD="$SEMANTIC_SIMILARITY_THRESHOLD"
railway variables set LLM_RELEVANCE_THRESHOLD="$LLM_RELEVANCE_THRESHOLD"
railway variables set MIN_CONFIDENCE_SCORE="$MIN_CONFIDENCE_SCORE"
railway variables set CHUNK_SIZE="$CHUNK_SIZE"
railway variables set CHUNK_OVERLAP="$CHUNK_OVERLAP"
railway variables set LOG_LEVEL="$LOG_LEVEL"

if [ ! -z "$ANTHROPIC_API_KEY" ]; then
    railway variables set ANTHROPIC_API_KEY="$ANTHROPIC_API_KEY"
fi

echo -e "${GREEN}✓ Environment variables set${NC}"

echo ""
echo -e "${BLUE}Step 4: Deploy to Railway${NC}"
railway up

echo ""
echo -e "${BLUE}Step 5: Get Deployment URL${NC}"
RAILWAY_URL=$(railway domain)

if [ -z "$RAILWAY_URL" ]; then
    echo -e "${YELLOW}No domain assigned. Generating...${NC}"
    railway domain
    RAILWAY_URL=$(railway domain)
fi

echo ""
echo -e "${GREEN}=============================================${NC}"
echo -e "${GREEN}✓ Backend deployed successfully!${NC}"
echo -e "${GREEN}=============================================${NC}"
echo ""
echo "GraphQL Endpoint: https://${RAILWAY_URL}/graphql"
echo "WebSocket Endpoint: wss://${RAILWAY_URL}/graphql"
echo ""
echo "Update your Replit frontend with these URLs:"
echo "NEXT_PUBLIC_GRAPHQL_URL=https://${RAILWAY_URL}/graphql"
echo "NEXT_PUBLIC_GRAPHQL_WS_URL=wss://${RAILWAY_URL}/graphql"
echo ""
echo "Next: ./scripts/setup_frontend.sh"
echo ""

