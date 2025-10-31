#!/usr/bin/env python3
"""
Load stoic passages from JSON files into PostgreSQL
"""

import json
import psycopg2
import os

PG_CONFIG = {
    'host': 'localhost',
    'port': 5432,
    'database': 'marcus_ai',
    'user': 'marcus',
    'password': 'marcus_dev_2025'
}

JSON_FILES = [
    "data/knowledge_base/final_passages.json",
    "data/knowledge_base/semantic_chunks.json"
]

def load_passages():
    """Load stoic passages from JSON into PostgreSQL"""
    
    print("="*80)
    print("📚 Loading Stoic Passages")
    print("="*80)
    
    # Connect to PostgreSQL
    conn = psycopg2.connect(**PG_CONFIG)
    cursor = conn.cursor()
    
    total_loaded = 0
    seen_texts = set()  # For deduplication
    
    for json_file in JSON_FILES:
        if not os.path.exists(json_file):
            print(f"\n⚠️  File not found: {json_file}")
            print("   Skipping...")
            continue
        
        print(f"\n📖 Reading: {json_file}")
        
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Handle different JSON structures
            if isinstance(data, list):
                passages = data
            elif isinstance(data, dict):
                if 'passages' in data:
                    passages = data['passages']
                elif 'chunks' in data:
                    passages = data['chunks']
                else:
                    # Assume the dict values are the passages
                    passages = [data]
            else:
                print(f"   ⚠️  Unknown JSON structure, skipping")
                continue
            
            print(f"   Found {len(passages)} passages")
            
            loaded = 0
            skipped = 0
            
            for passage in passages:
                try:
                    # Extract text field (try multiple possible field names)
                    text = (passage.get('text') or 
                           passage.get('passage_text') or 
                           passage.get('content') or
                           passage.get('chunk_text') or
                           passage.get('passage'))
                    
                    if not text:
                        skipped += 1
                        continue
                    
                    # Deduplicate based on text
                    if text in seen_texts:
                        skipped += 1
                        continue
                    
                    seen_texts.add(text)
                    
                    # Extract other fields with defaults
                    source = passage.get('source', 'Meditations')
                    book = passage.get('book') or passage.get('book_number')
                    chapter = passage.get('chapter') or passage.get('chapter_number')
                    author = passage.get('author', 'Marcus Aurelius')
                    theme = passage.get('theme', 'general')
                    
                    # Handle tags (could be list or string)
                    tags = passage.get('tags', [])
                    if isinstance(tags, str):
                        tags = [tags]
                    elif tags is None:
                        tags = []
                    
                    # Calculate word count
                    word_count = len(text.split())
                    
                    cursor.execute("""
                        INSERT INTO stoic_passages 
                        (source, book, chapter, passage_text, author, theme, tags, word_count)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    """, (
                        source,
                        str(book) if book else None,
                        str(chapter) if chapter else None,
                        text,
                        author,
                        theme,
                        tags,
                        word_count
                    ))
                    loaded += 1
                    
                    if loaded % 50 == 0:
                        print(f"   ✓ Loaded {loaded}/{len(passages)} passages...")
                        
                except Exception as e:
                    print(f"   ⚠️  Error loading passage: {e}")
                    skipped += 1
            
            conn.commit()
            print(f"   ✅ Loaded {loaded} passages from {os.path.basename(json_file)}")
            if skipped > 0:
                print(f"   ℹ️  Skipped {skipped} passages (duplicates or missing text)")
            total_loaded += loaded
            
        except json.JSONDecodeError as e:
            print(f"   ❌ Invalid JSON: {e}")
        except Exception as e:
            print(f"   ❌ Error: {e}")
            import traceback
            traceback.print_exc()
    
    # Verify
    cursor.execute("SELECT COUNT(*) FROM stoic_passages")
    total_count = cursor.fetchone()[0]
    
    print(f"\n📊 Summary:")
    print(f"   Total passages loaded: {total_loaded}")
    print(f"   PostgreSQL total: {total_count}")
    
    cursor.close()
    conn.close()
    
    return True

if __name__ == "__main__":
    try:
        success = load_passages()
        if success:
            print("\n🎉 Stoic passages loaded successfully!")
        exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ Loading failed: {e}")
        import traceback
        traceback.print_exc()
        exit(1)

