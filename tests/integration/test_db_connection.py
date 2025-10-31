#!/usr/bin/env python3
"""
Test PostgreSQL connection for Marcus AI
"""

import os
import sys
from sqlalchemy import create_engine, text

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://marcus:marcus_dev_2025@localhost:5432/marcus_ai"
)

print("\n" + "="*70)
print("🧪 PostgreSQL Connection Test")
print("="*70)

try:
    print(f"\n📍 Connecting to: {DATABASE_URL.split('@')[1]}")
    engine = create_engine(DATABASE_URL)
    
    with engine.connect() as conn:
        # Test 1: Version check
        result = conn.execute(text("SELECT version();"))
        version = result.fetchone()[0]
        print(f"\n✅ Connected!")
        print(f"   PostgreSQL: {version.split(',')[0]}")
        
        # Test 2: List tables
        result = conn.execute(text(
            "SELECT table_name FROM information_schema.tables WHERE table_schema='public' ORDER BY table_name;"
        ))
        tables = [row[0] for row in result.fetchall()]
        print(f"\n✅ Tables found: {len(tables)}")
        for table in tables:
            print(f"   • {table}")
        
        # Test 3: Check row counts
        print(f"\n📊 Row counts:")
        for table in tables:
            result = conn.execute(text(f"SELECT COUNT(*) FROM {table};"))
            count = result.fetchone()[0]
            print(f"   {table}: {count} rows")
        
        print(f"\n" + "="*70)
        print("✅ ALL TESTS PASSED!")
        print("="*70 + "\n")
        
except Exception as e:
    print(f"\n❌ Connection failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
