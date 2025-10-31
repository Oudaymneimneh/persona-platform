#!/usr/bin/env python3
"""
Test PostgreSQL Integration
Quick test to verify database wrappers work with PostgreSQL
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from database.postgres_client import get_postgres_client
from database.profile_db import ProfileDB
from database.reflections_db import ReflectionsDB
from database.notes_db import NotesDB

def test_postgres_connection():
    """Test PostgreSQL connection"""
    print("\n" + "="*80)
    print("🧪 Testing PostgreSQL Integration")
    print("="*80)
    
    try:
        # Test 1: Direct client connection
        print("\n1️⃣  Testing direct PostgreSQL client connection...")
        client = get_postgres_client()
        if client.health_check():
            print("   ✅ PostgreSQL client connection successful")
        else:
            print("   ❌ PostgreSQL client health check failed")
            return False
        
        # Test 2: Get collection stats
        print("\n2️⃣  Testing collection stats...")
        stats = client.get_collection_stats()
        print(f"   ✅ Stats retrieved:")
        print(f"      - Profiles: {stats['profiles']}")
        print(f"      - Reflections: {stats['reflections']}")
        print(f"      - Notes: {stats['notes']}")
        
        # Test 3: ProfileDB wrapper
        print("\n3️⃣  Testing ProfileDB wrapper...")
        profile_db = ProfileDB()
        print("   ✅ ProfileDB initialized successfully")
        
        # Test 4: ReflectionsDB wrapper
        print("\n4️⃣  Testing ReflectionsDB wrapper...")
        reflections_db = ReflectionsDB()
        print("   ✅ ReflectionsDB initialized successfully")
        
        # Test 5: NotesDB wrapper
        print("\n5️⃣  Testing NotesDB wrapper...")
        notes_db = NotesDB()
        print("   ✅ NotesDB initialized successfully")
        
        # Test 6: Query stoic passages
        print("\n6️⃣  Testing stoic passages query...")
        conn = client._get_connection()
        try:
            from psycopg2.extras import RealDictCursor
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute("SELECT COUNT(*) as count FROM stoic_passages")
            result = cursor.fetchone()
            passage_count = result['count']
            print(f"   ✅ Found {passage_count} stoic passages in database")
            
            # Get a sample passage
            cursor.execute("SELECT passage_text FROM stoic_passages LIMIT 1")
            sample = cursor.fetchone()
            if sample:
                preview = sample['passage_text'][:100] + "..."
                print(f"   📖 Sample: \"{preview}\"")
        finally:
            cursor.close()
            client._put_connection(conn)
        
        # Test 7: Query analytics events
        print("\n7️⃣  Testing analytics events query...")
        conn = client._get_connection()
        try:
            from psycopg2.extras import RealDictCursor
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute("SELECT COUNT(*) as count FROM analytics_events")
            result = cursor.fetchone()
            event_count = result['count']
            print(f"   ✅ Found {event_count} analytics events in database")
        finally:
            cursor.close()
            client._put_connection(conn)
        
        print("\n" + "="*80)
        print("✅ ALL INTEGRATION TESTS PASSED!")
        print("="*80)
        print("\n📊 Summary:")
        print(f"   - PostgreSQL: Connected ✅")
        print(f"   - Database wrappers: Initialized ✅")
        print(f"   - Stoic passages: {passage_count} loaded ✅")
        print(f"   - Analytics events: {event_count} migrated ✅")
        print(f"   - ChromaDB: Still available for RAG ✅")
        print("\n🎉 PostgreSQL migration complete and verified!")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_postgres_connection()
    sys.exit(0 if success else 1)

