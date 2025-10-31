#!/bin/bash
# =====================================================
# Supabase Setup Script
# =====================================================
# This script guides you through setting up Supabase
# for the Marcus AI platform

set -e

echo "============================================="
echo "Marcus AI - Supabase Setup"
echo "============================================="
echo ""

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${BLUE}Step 1: Create Supabase Project${NC}"
echo "1. Go to https://supabase.com"
echo "2. Click 'New Project'"
echo "3. Choose a name, region, and database password"
echo "4. Wait for provisioning (~2 minutes)"
echo ""
read -p "Press Enter when project is created..."

echo ""
echo -e "${BLUE}Step 2: Get Project Credentials${NC}"
echo "1. Go to Settings → API"
echo "2. Copy your Project URL"
echo "3. Copy your 'anon public' key"
echo "4. Copy your 'service_role' key (keep this secret!)"
echo ""
read -p "Enter your Project URL: " SUPABASE_URL
read -p "Enter your anon key: " SUPABASE_ANON_KEY
read -sp "Enter your service_role key: " SUPABASE_SERVICE_KEY
echo ""

echo ""
echo -e "${BLUE}Step 3: Save to .env file${NC}"

if [ -f .env ]; then
    echo -e "${YELLOW}Warning: .env file exists. Creating backup...${NC}"
    cp .env .env.backup
fi

cat > .env << EOF
# Supabase Configuration (Generated $(date))
SUPABASE_URL=${SUPABASE_URL}
SUPABASE_ANON_KEY=${SUPABASE_ANON_KEY}
SUPABASE_SERVICE_KEY=${SUPABASE_SERVICE_KEY}

# API Configuration
NEXT_PUBLIC_GRAPHQL_URL=http://localhost:8000/graphql
NEXT_PUBLIC_GRAPHQL_WS_URL=ws://localhost:8000/graphql
NEXT_PUBLIC_API_KEY=$(openssl rand -hex 32)

# Pipeline Configuration
SEMANTIC_SIMILARITY_THRESHOLD=0.75
LLM_RELEVANCE_THRESHOLD=8.5
MIN_CONFIDENCE_SCORE=0.80
CHUNK_SIZE=512
CHUNK_OVERLAP=50
REQUIRE_ENTITY_MATCH=true
DEDUPLICATE=true
MIN_CHUNK_LENGTH=100

# Optional: Anthropic API for LLM validation
# ANTHROPIC_API_KEY=sk-ant-your-key-here
# ENABLE_LLM_EXTRACTOR=false

# Storage
DATA_DIR=./data
OUTPUT_DIR=./output

# Server
HOST=0.0.0.0
PORT=8000
LOG_LEVEL=info
EOF

echo -e "${GREEN}✓ .env file created${NC}"

echo ""
echo -e "${BLUE}Step 4: Run Database Schema Migration${NC}"
echo "1. Go to your Supabase Dashboard → SQL Editor"
echo "2. Click 'New Query'"
echo "3. Copy the contents of database/supabase_schema.sql"
echo "4. Paste and click 'Run'"
echo ""
echo "Schema file location: $(pwd)/database/supabase_schema.sql"
echo ""
read -p "Press Enter when schema is applied..."

echo ""
echo -e "${BLUE}Step 5: Create Storage Buckets${NC}"
echo "1. Go to Storage in Supabase Dashboard"
echo "2. Create these buckets:"
echo "   - documents (Private)"
echo "   - exports (Private)"
echo "   - models (Private, optional)"
echo ""
read -p "Press Enter when buckets are created..."

echo ""
echo -e "${BLUE}Step 6: Enable Realtime${NC}"
echo "Run this in SQL Editor:"
echo ""
echo "ALTER PUBLICATION supabase_realtime ADD TABLE jobs;"
echo "ALTER PUBLICATION supabase_realtime ADD TABLE metrics;"
echo "ALTER PUBLICATION supabase_realtime ADD TABLE chunks;"
echo ""
read -p "Press Enter when realtime is enabled..."

echo ""
echo -e "${GREEN}=============================================${NC}"
echo -e "${GREEN}✓ Supabase setup complete!${NC}"
echo -e "${GREEN}=============================================${NC}"
echo ""
echo "Next steps:"
echo "1. Deploy backend: ./scripts/deploy_backend.sh"
echo "2. Wire frontend: ./scripts/setup_frontend.sh"
echo "3. Test: python scripts/test_integration.py"
echo ""

