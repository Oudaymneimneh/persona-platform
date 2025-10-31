#!/bin/bash
set -e

echo "🚀 Starting PostgreSQL Data Migration"
echo "===================================="

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found!"
    echo "   Please run: python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
    exit 1
fi

# Activate venv
echo ""
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Check if PostgreSQL is running
echo ""
echo "🔍 Checking PostgreSQL connection..."
if ! docker ps | grep -q marcus-postgres; then
    echo "⚠️  PostgreSQL container not running!"
    echo "   Starting PostgreSQL..."
    docker-compose up -d postgres
    echo "   Waiting 5 seconds for PostgreSQL to be ready..."
    sleep 5
fi

# Step 1: SQLite migration
echo ""
echo "📊 Step 1/3: Migrating SQLite events..."
echo "----------------------------------------"
python3 scripts/migrate_sqlite_to_postgres.py
if [ $? -ne 0 ]; then
    echo "❌ SQLite migration failed!"
    exit 1
fi

# Step 2: JSON passages
echo ""
echo "📚 Step 2/3: Loading stoic passages..."
echo "----------------------------------------"
python3 scripts/load_stoic_passages.py
if [ $? -ne 0 ]; then
    echo "❌ Stoic passages loading failed!"
    exit 1
fi

# Step 3: Verify
echo ""
echo "🔍 Step 3/3: Verifying migration..."
echo "----------------------------------------"
python3 scripts/verify_migration.py
if [ $? -ne 0 ]; then
    echo "❌ Verification failed!"
    exit 1
fi

echo ""
echo "🎉 Phase 2 Complete!"
echo "===================="
echo ""
echo "✅ All data migrated successfully!"
echo "✅ Next: Phase 3 - Update application code"
echo ""
echo "To verify your data:"
echo "  docker exec -it marcus-postgres psql -U marcus marcus_ai -c 'SELECT COUNT(*) FROM analytics_events;'"
echo "  docker exec -it marcus-postgres psql -U marcus marcus_ai -c 'SELECT COUNT(*) FROM stoic_passages;'"

