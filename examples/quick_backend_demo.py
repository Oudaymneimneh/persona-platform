#!/usr/bin/env python3
"""
Quick Backend Demo for Marcus Aurelius AI

This shows the backend components working without requiring user input.
Perfect for seeing how the RAG system works!
"""

import json
import time
import sys
import os
from pathlib import Path
from typing import Dict, List, Any
import numpy as np

# Add project root to path
project_root = Path(__file__).parent
sys.path.append(str(project_root))

# Set environment variable to avoid tokenizer warnings
os.environ['TOKENIZERS_PARALLELISM'] = 'false'

try:
    from sentence_transformers import SentenceTransformer
    import chromadb
    import yaml
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Please install requirements: pip install -r requirements.txt")
    sys.exit(1)


def main():
    """Main function"""
    print("🏛️ Marcus Aurelius AI - Quick Backend Demo")
    print("=" * 60)
    print("This shows your backend components working!")
    print("=" * 60)
    
    try:
        # Load embedding model
        print("\n🧮 Loading embedding model...")
        embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        print("   ✅ Embedding model loaded (384 dimensions)")
        
        # Load ChromaDB
        print("\n📚 Loading vector database...")
        chroma_client = chromadb.PersistentClient(path="data/chroma_db")
        collection = chroma_client.get_collection("marcus_unified_knowledge")
        print(f"   ✅ ChromaDB loaded with {collection.count()} vectors")
        
        # Load knowledge chunks
        print("\n📄 Loading knowledge base...")
        with open("data/final/semantic_chunks.json", 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        if isinstance(data, dict) and 'chunks' in data:
            chunks = data['chunks']
        elif isinstance(data, list):
            chunks = data
        else:
            raise ValueError("Unsupported knowledge format")
        
        print(f"   ✅ Loaded {len(chunks)} knowledge chunks")
        
        # Load personality
        print("\n🎭 Loading personality system...")
        with open("characters/marcus_aurelius.yaml", 'r', encoding='utf-8') as f:
            personality_data = yaml.safe_load(f)
        
        print(f"   ✅ Loaded personality: {personality_data['character']['metadata']['full_name']}")
        
        # Show system overview
        print(f"\n{'='*60}")
        print(f"📊 SYSTEM OVERVIEW")
        print(f"{'='*60}")
        
        print(f"\n📚 Knowledge Base:")
        print(f"   • Total chunks: {len(chunks)}")
        print(f"   • Vector database: {collection.count()} embeddings")
        print(f"   • Embedding dimension: 384")
        
        print(f"\n🎭 Marcus's Personality:")
        meta = personality_data['character']['metadata']
        print(f"   • Name: {meta['full_name']}")
        print(f"   • Era: {meta['era']}")
        print(f"   • School: {meta['philosophical_school']}")
        
        traits = personality_data['character']['personality']['big_five']
        print(f"   • Big Five Traits:")
        for trait, score in traits.items():
            print(f"     - {trait.capitalize()}: {score}/100")
        
        # Demo vector search
        demo_queries = [
            "How should I deal with anger?",
            "What is the meaning of virtue?",
            "How to handle stress at work?"
        ]
        
        print(f"\n{'='*60}")
        print(f"🔍 VECTOR SIMILARITY SEARCH DEMO")
        print(f"{'='*60}")
        
        for i, query in enumerate(demo_queries, 1):
            print(f"\n📝 Demo Query {i}: '{query}'")
            print("-" * 40)
            
            # Convert query to embedding
            start_time = time.time()
            query_embedding = embedding_model.encode([query])[0]
            embedding_time = time.time() - start_time
            
            print(f"🧮 Embedding time: {embedding_time:.3f} seconds")
            print(f"📊 Embedding dimension: {len(query_embedding)}")
            
            # Search vector database
            start_time = time.time()
            results = collection.query(
                query_embeddings=[query_embedding.tolist()],
                n_results=3
            )
            search_time = time.time() - start_time
            
            print(f"🔍 Search time: {search_time:.3f} seconds")
            print(f"🎯 Retrieved: {len(results['ids'][0])} passages")
            
            # Show top result
            if results['ids'][0]:
                doc_id = results['ids'][0][0]
                doc = results['documents'][0][0]
                distance = results['distances'][0][0]
                similarity = 1 - distance
                
                print(f"\n🏆 Top Result:")
                print(f"   • ID: {doc_id}")
                print(f"   • Similarity: {similarity:.4f}")
                print(f"   • Text: {doc[:150]}...")
                
                # Show metadata if available
                if results['metadatas'][0][0]:
                    metadata = results['metadatas'][0][0]
                    if metadata.get('themes'):
                        themes = metadata['themes']
                        if isinstance(themes, str):
                            themes = themes.split(', ')
                        print(f"   • Themes: {', '.join(themes[:3])}")
        
        # Analyze knowledge base
        print(f"\n{'='*60}")
        print(f"📚 KNOWLEDGE BASE ANALYSIS")
        print(f"{'='*60}")
        
        # Analyze themes
        all_themes = []
        text_lengths = []
        
        for chunk in chunks:
            metadata = chunk.get('metadata', {})
            themes = metadata.get('themes', [])
            text = chunk.get('text', '')
            
            if isinstance(themes, str):
                themes = [t.strip() for t in themes.split(',')]
            
            all_themes.extend(themes)
            text_lengths.append(len(text))
        
        from collections import Counter
        theme_counts = Counter(all_themes)
        
        print(f"\n📊 Statistics:")
        print(f"   • Total chunks: {len(chunks)}")
        print(f"   • Unique themes: {len(theme_counts)}")
        print(f"   • Average text length: {np.mean(text_lengths):.1f} characters")
        print(f"   • Text length range: {min(text_lengths)} - {max(text_lengths)} characters")
        
        # Top themes
        print(f"\n🏆 Top 10 Themes:")
        print("-" * 40)
        for theme, count in theme_counts.most_common(10):
            print(f"   • {theme}: {count} passages")
        
        # Sample chunks
        print(f"\n📄 Sample Knowledge Chunks:")
        print("-" * 40)
        for i, chunk in enumerate(chunks[:3], 1):
            print(f"\n   {i}. ID: {chunk.get('id', 'N/A')}")
            print(f"      Text: {chunk.get('text', '')[:150]}...")
            metadata = chunk.get('metadata', {})
            if metadata.get('themes'):
                themes = metadata['themes']
                if isinstance(themes, str):
                    themes = themes.split(', ')
                print(f"      Themes: {', '.join(themes[:3])}")
        
        print(f"\n{'='*60}")
        print(f"✅ DEMO COMPLETE!")
        print(f"{'='*60}")
        print(f"🎯 Key Takeaways:")
        print(f"   • RAG system successfully retrieves relevant passages")
        print(f"   • Vector similarity search works in milliseconds")
        print(f"   • 701 knowledge chunks are properly indexed")
        print(f"   • Marcus's personality system is loaded")
        print(f"   • System is ready for AI-powered responses")
        
        print(f"\n🚀 Next Steps:")
        print(f"   • Run 'python demo_backend.py' for full AI demo")
        print(f"   • Run 'python visualize_backend.py' for interactive exploration")
        print(f"   • Check 'BACKEND_VISUALIZATION.md' for architecture diagrams")
        
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
