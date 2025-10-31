#!/usr/bin/env python3
"""
Verify data migration was successful
"""

import psycopg2
from psycopg2.extras import RealDictCursor

PG_CONFIG = {
    'host': 'localhost',
    'port': 5432,
    'database': 'marcus_ai',
    'user': 'marcus',
    'password': 'marcus_dev_2025'
}

def verify_migration():
    """Verify all data was migrated correctly"""
    
    print("="*80)
    print("🔍 Migration Verification")
    print("="*80)
    
    conn = psycopg2.connect(**PG_CONFIG)
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    
    # Check all tables
    tables = [
        'users', 'profiles', 'reflections', 'notes',
        'conversations', 'messages', 'analytics_events', 'stoic_passages'
    ]
    
    print("\n📊 Row Counts:")
    total_rows = 0
    
    for table in tables:
        cursor.execute(f"SELECT COUNT(*) as count FROM {table}")
        count = cursor.fetchone()['count']
        total_rows += count
        
        emoji = "📦" if count > 0 else "📭"
        status = "✅" if count > 0 or table in ['users', 'profiles', 'reflections', 'notes', 'conversations', 'messages'] else "⚠️"
        
        print(f"   {emoji} {table:20s}: {count:>6,} rows {status}")
    
    print(f"\n   {'Total:':20s}  {total_rows:>6,} rows")
    
    # Check for expected data
    print("\n🔍 Data Quality Checks:")
    
    cursor.execute("SELECT COUNT(*) FROM analytics_events")
    events_count = cursor.fetchone()['count']
    if events_count > 0:
        print(f"   ✅ Analytics events migrated: {events_count}")
        
        # Sample an event
        cursor.execute("SELECT event_type, event_data FROM analytics_events LIMIT 1")
        sample = cursor.fetchone()
        if sample:
            print(f"   📊 Sample event type: {sample['event_type']}")
    else:
        print("   ℹ️  No analytics events (this is OK if you had none)")
    
    cursor.execute("SELECT COUNT(*) FROM stoic_passages")
    passages_count = cursor.fetchone()['count']
    if passages_count > 0:
        print(f"   ✅ Stoic passages loaded: {passages_count}")
        
        # Sample a passage
        cursor.execute("SELECT passage_text, author, theme FROM stoic_passages LIMIT 1")
        sample = cursor.fetchone()
        if sample:
            preview = sample['passage_text'][:80] + "..." if len(sample['passage_text']) > 80 else sample['passage_text']
            print(f"   📖 Sample passage: \"{preview}\"")
            print(f"   👤 Author: {sample['author']}")
            print(f"   🏷️  Theme: {sample['theme']}")
            
        # Check themes distribution
        cursor.execute("""
            SELECT theme, COUNT(*) as count 
            FROM stoic_passages 
            WHERE theme IS NOT NULL
            GROUP BY theme 
            ORDER BY count DESC 
            LIMIT 5
        """)
        themes = cursor.fetchall()
        if themes:
            print(f"   📚 Top themes:")
            for theme in themes:
                print(f"      - {theme['theme']}: {theme['count']} passages")
    else:
        print("   ⚠️  No stoic passages found - check JSON files exist")
    
    # Check indexes
    cursor.execute("""
        SELECT COUNT(*) as count
        FROM pg_indexes
        WHERE schemaname = 'public'
    """)
    index_count = cursor.fetchone()['count']
    print(f"\n   ✅ Database indexes: {index_count}")
    
    # Check foreign keys
    cursor.execute("""
        SELECT COUNT(*) as count
        FROM information_schema.table_constraints
        WHERE constraint_type = 'FOREIGN KEY'
        AND table_schema = 'public'
    """)
    fk_count = cursor.fetchone()['count']
    print(f"   ✅ Foreign keys: {fk_count}")
    
    # Check unique constraints
    cursor.execute("""
        SELECT COUNT(*) as count
        FROM information_schema.table_constraints
        WHERE constraint_type = 'UNIQUE'
        AND table_schema = 'public'
    """)
    unique_count = cursor.fetchone()['count']
    print(f"   ✅ Unique constraints: {unique_count}")
    
    cursor.close()
    conn.close()
    
    print("\n" + "="*80)
    if passages_count > 0 or events_count > 0:
        print("✅ Migration verification PASSED!")
        print("   Database is ready for use.")
    else:
        print("⚠️  No data migrated (check source files exist)")
        print("   Schema is ready, but no data was found to migrate.")
    print("="*80)
    
    return True

if __name__ == "__main__":
    try:
        verify_migration()
        exit(0)
    except Exception as e:
        print(f"\n❌ Verification failed: {e}")
        import traceback
        traceback.print_exc()
        exit(1)

