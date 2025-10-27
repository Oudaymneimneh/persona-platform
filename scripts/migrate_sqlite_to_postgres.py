#!/usr/bin/env python3
"""
Migrate events from SQLite to PostgreSQL
"""

import sqlite3
import psycopg2
from datetime import datetime
import json
import os

# PostgreSQL config
PG_CONFIG = {
    'host': 'localhost',
    'port': 5432,
    'database': 'marcus_ai',
    'user': 'marcus',
    'password': 'marcus_dev_2025'
}

# SQLite path
SQLITE_PATH = "data/production/events.db"

def migrate_events():
    """Migrate analytics events from SQLite to PostgreSQL"""
    
    print("="*80)
    print("🔄 SQLite → PostgreSQL Migration")
    print("="*80)
    
    # Check if SQLite database exists
    if not os.path.exists(SQLITE_PATH):
        print(f"\n⚠️  SQLite database not found at: {SQLITE_PATH}")
        print("   This is OK if you don't have any events yet.")
        print("   Skipping SQLite migration.")
        return True
    
    # Connect to SQLite
    print(f"\n📂 Reading from: {SQLITE_PATH}")
    sqlite_conn = sqlite3.connect(SQLITE_PATH)
    sqlite_cursor = sqlite_conn.cursor()
    
    # Check if events table exists
    sqlite_cursor.execute("""
        SELECT name FROM sqlite_master 
        WHERE type='table' AND name='events'
    """)
    
    if not sqlite_cursor.fetchone():
        print("   ℹ️  No 'events' table found in SQLite")
        print("   Nothing to migrate - skipping.")
        sqlite_conn.close()
        return True
    
    # Get column names from events table
    sqlite_cursor.execute("PRAGMA table_info(events)")
    columns = [col[1] for col in sqlite_cursor.fetchall()]
    print(f"   Found columns: {', '.join(columns)}")
    
    # Get all events
    sqlite_cursor.execute("SELECT * FROM events")
    events = sqlite_cursor.fetchall()
    
    print(f"   Found {len(events)} events")
    
    if len(events) == 0:
        print("   ✅ No events to migrate")
        sqlite_conn.close()
        return True
    
    # Connect to PostgreSQL
    print("\n📊 Writing to PostgreSQL...")
    pg_conn = psycopg2.connect(**PG_CONFIG)
    pg_cursor = pg_conn.cursor()
    
    migrated = 0
    errors = 0
    
    # Create a mapping based on common SQLite schema patterns
    for event in events:
        try:
            # Handle different SQLite schema possibilities
            if len(columns) >= 5:
                # Full schema: id, event_type, event_data, session_id, created_at
                event_type = event[1] if len(event) > 1 else 'unknown'
                event_data = event[2] if len(event) > 2 else None
                session_id = event[3] if len(event) > 3 else None
                created_at = event[4] if len(event) > 4 else None
            else:
                # Minimal schema
                event_type = event[1] if len(event) > 1 else 'unknown'
                event_data = None
                session_id = None
                created_at = None
            
            # Parse event_data if it's a string
            if event_data and isinstance(event_data, str):
                try:
                    event_data = json.loads(event_data)
                except:
                    event_data = {"raw": event_data}
            elif event_data is None:
                event_data = {}
            
            # Parse created_at
            if created_at and isinstance(created_at, str):
                try:
                    created_at = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
                except:
                    created_at = datetime.now()
            elif not created_at:
                created_at = datetime.now()
            
            # Insert into PostgreSQL
            pg_cursor.execute("""
                INSERT INTO analytics_events 
                (event_type, event_data, session_id, created_at)
                VALUES (%s, %s, %s, %s)
            """, (
                event_type,
                json.dumps(event_data),
                session_id,
                created_at
            ))
            migrated += 1
            
            if migrated % 100 == 0:
                print(f"   ✓ Migrated {migrated}/{len(events)} events...")
                
        except Exception as e:
            print(f"   ⚠️  Error migrating event: {e}")
            errors += 1
    
    pg_conn.commit()
    
    print(f"\n✅ Migration complete!")
    print(f"   Migrated: {migrated}/{len(events)} events")
    if errors > 0:
        print(f"   Errors: {errors}")
    
    # Verify
    pg_cursor.execute("SELECT COUNT(*) FROM analytics_events")
    pg_count = pg_cursor.fetchone()[0]
    print(f"   PostgreSQL total: {pg_count} events")
    
    sqlite_conn.close()
    pg_cursor.close()
    pg_conn.close()
    
    return True

if __name__ == "__main__":
    try:
        success = migrate_events()
        if success:
            print("\n🎉 SQLite migration successful!")
        exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ Migration failed: {e}")
        import traceback
        traceback.print_exc()
        exit(1)

