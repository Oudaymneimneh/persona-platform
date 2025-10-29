"""
RAG System - The Hippocampus (Memory & Retrieval)

This component stores Marcus Aurelius texts as vector embeddings and retrieves
relevant passages based on semantic similarity.

Key Responsibilities:
- Store passages as embeddings in vector database
- Retrieve relevant passages for user queries
- Track which passages are retrieved (for Analytics)
- Accept boost signals from Analytics about trending topics
- Accept preference signals from ML Model for personalized retrieval
"""

import json
import sqlite3
from typing import List, Dict, Optional, Tuple
from datetime import datetime
import numpy as np

try:
    from sentence_transformers import SentenceTransformer
    import chromadb
    from chromadb.config import Settings
except ImportError:
    print("Note: sentence-transformers and chromadb not installed yet. Install with: pip install -r requirements.txt")


class RAGSystem:
    """
    The Memory component - stores and retrieves Marcus Aurelius wisdom.
    
    Think of this as the library of knowledge that the system can draw from.
    It doesn't just do keyword matching - it understands semantic meaning.
    """
    
    def __init__(self, data_path: str, db_path: str, vector_db_path: str = "/tmp/marcus-cognitive-ai/data/chroma_db"):
        """
        Initialize the RAG System.
        
        Args:
            data_path: Path to Marcus Aurelius texts JSON
            db_path: Path to shared SQLite database
            vector_db_path: Path to ChromaDB vector database
        """
        self.data_path = data_path
        self.db_path = db_path
        self.vector_db_path = vector_db_path
        
        # Load embedding model (converts text to numerical vectors)
        print("🧠 Loading embedding model (this captures semantic meaning)...")
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        print("   → Model loaded! This converts text to 384-dimensional vectors")
        
        # Initialize ChromaDB (vector database for semantic search)
        print("📚 Initializing vector database...")
        self.chroma_client = chromadb.PersistentClient(path=vector_db_path)
        
        # Create or get collection
        self.collection = self.chroma_client.get_or_create_collection(
            name="marcus_aurelius_passages",
            metadata={"description": "Meditations passages with semantic embeddings"}
        )
        print("   → Vector database ready!")
        
        # Track trending topics (from Analytics)
        self.trending_topics = []
        self.passage_boosts = {}  # passage_id -> boost_score
        
    def initialize(self):
        """
        Load Marcus Aurelius texts into the vector database.
        This only needs to be done once (or when updating the knowledge base).
        """
        print("\n🏛️ Initializing RAG System with Marcus Aurelius wisdom...")
        
        # Load texts
        with open(self.data_path, 'r') as f:
            passages = json.load(f)
        
        print(f"   → Loaded {len(passages)} passages from Meditations")
        
        # Check if already populated
        if self.collection.count() > 0:
            print(f"   → Database already contains {self.collection.count()} passages")
            return
        
        # Prepare data for ChromaDB
        ids = []
        documents = []
        metadatas = []
        
        for passage in passages:
            ids.append(passage['id'])
            documents.append(passage['text'])
            metadatas.append({
                'book': passage['book'],
                'passage': passage['passage'],
                'themes': ','.join(passage['themes']),
                'length': passage['length'],
                'keywords': ','.join(passage['keywords'])
            })
        
        # Generate embeddings and store
        print("   → Generating semantic embeddings (this captures meaning)...")
        embeddings = self.embedding_model.encode(documents, show_progress_bar=True)
        
        print("   → Storing in vector database...")
        self.collection.add(
            ids=ids,
            documents=documents,
            metadatas=metadatas,
            embeddings=embeddings.tolist()
        )
        
        print(f"   ✓ Successfully stored {len(passages)} passages!")
        print(f"   ✓ Each passage is now a {embeddings.shape[1]}-dimensional vector")
        print("   ✓ Similar meanings = similar vectors (that's the magic!)")
    
    def retrieve(
        self, 
        query: str, 
        n_results: int = 5,
        user_preferences: Optional[Dict] = None,
        enhanced_keywords: Optional[List[str]] = None
    ) -> List[Dict]:
        """
        Retrieve relevant passages for a query.
        
        This is where the RAG magic happens:
        1. Convert query to vector (embedding)
        2. Find passages with similar vectors (semantic similarity)
        3. Apply personalization from ML Model
        4. Apply trending topic boosts from Analytics
        
        Args:
            query: User's question or topic
            n_results: Number of passages to retrieve
            user_preferences: From ML Model (preferred themes, length, etc.)
            enhanced_keywords: From ML Model (predicted related topics)
            
        Returns:
            List of passage dictionaries with relevance scores
        """
        print(f"\n🔍 RAG System retrieving passages for: '{query}'")
        
        # Step 1: Enhance query with ML predictions
        enhanced_query = query
        if enhanced_keywords:
            enhanced_query = f"{query} {' '.join(enhanced_keywords)}"
            print(f"   → ML Model enhanced query with: {enhanced_keywords}")
        
        # Step 2: Perform semantic search
        print("   → Converting query to vector...")
        query_embedding = self.embedding_model.encode([enhanced_query])[0]
        
        print("   → Searching for semantically similar passages...")
        results = self.collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=n_results * 2  # Get extra to allow for filtering
        )
        
        # Step 3: Parse results
        passages = []
        for i in range(len(results['ids'][0])):
            passage = {
                'id': results['ids'][0][i],
                'text': results['documents'][0][i],
                'relevance_score': 1 - results['distances'][0][i],  # Convert distance to similarity
                'metadata': results['metadatas'][0][i],
                'book': results['metadatas'][0][i]['book'],
                'themes': results['metadatas'][0][i]['themes'].split(','),
                'length': results['metadatas'][0][i]['length'],
                'keywords': results['metadatas'][0][i]['keywords'].split(',')
            }
            passages.append(passage)
        
        # Step 4: Apply user preferences (from ML Model)
        if user_preferences:
            passages = self._apply_user_preferences(passages, user_preferences)
        
        # Step 5: Apply trending topic boosts (from Analytics)
        passages = self._apply_trending_boosts(passages)
        
        # Step 6: Sort by final score and limit results
        passages.sort(key=lambda x: x['relevance_score'], reverse=True)
        passages = passages[:n_results]
        
        print(f"   ✓ Retrieved {len(passages)} passages")
        print(f"   ✓ Top passage: '{passages[0]['text'][:80]}...' (score: {passages[0]['relevance_score']:.3f})")
        
        # Step 7: Log retrieval to shared database (for Analytics)
        self._log_retrieval(query, passages)
        
        return passages
    
    def _apply_user_preferences(self, passages: List[Dict], preferences: Dict) -> List[Dict]:
        """
        Apply user preferences from ML Model.
        
        This is where ML personalization affects RAG retrieval.
        Example: If user prefers brief passages, boost those scores.
        """
        print("   → Applying ML-based user preferences...")
        
        for passage in passages:
            # Boost score based on preferred length
            if 'preferred_length' in preferences:
                if passage['length'] == preferences['preferred_length']:
                    passage['relevance_score'] *= 1.2
                    print(f"      ↑ Boosted {passage['id']} (matches preferred length: {passage['length']})")
            
            # Boost score based on preferred themes
            if 'preferred_themes' in preferences:
                for theme in passage['themes']:
                    if theme in preferences['preferred_themes']:
                        boost = preferences['preferred_themes'][theme]
                        passage['relevance_score'] *= (1 + boost)
                        print(f"      ↑ Boosted {passage['id']} (matches preferred theme: {theme})")
        
        return passages
    
    def _apply_trending_boosts(self, passages: List[Dict]) -> List[Dict]:
        """
        Apply boosts from Analytics Engine for trending topics.
        
        This is where Analytics insights affect RAG retrieval.
        Example: If "stress at work" is trending, boost related passages.
        """
        if not self.trending_topics:
            return passages
        
        print(f"   → Applying Analytics boosts for trending topics: {self.trending_topics}")
        
        for passage in passages:
            for topic in self.trending_topics:
                # Check if trending topic matches passage themes or keywords
                if topic in passage['themes'] or topic in passage['keywords']:
                    passage['relevance_score'] *= 1.15
                    print(f"      ↑ Boosted {passage['id']} (matches trending topic: {topic})")
            
            # Apply passage-specific boosts
            if passage['id'] in self.passage_boosts:
                boost = self.passage_boosts[passage['id']]
                passage['relevance_score'] *= (1 + boost)
                print(f"      ↑ Boosted {passage['id']} (popular passage)")
        
        return passages
    
    def _log_retrieval(self, query: str, passages: List[Dict]):
        """
        Log retrieval to shared database for Analytics Engine.
        
        This creates the data that Analytics uses to identify patterns.
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create table if not exists
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS rag_retrievals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                query TEXT,
                passage_ids TEXT,
                top_score REAL,
                num_results INTEGER
            )
        ''')
        
        passage_ids = ','.join([p['id'] for p in passages])
        top_score = passages[0]['relevance_score'] if passages else 0.0
        
        cursor.execute('''
            INSERT INTO rag_retrievals (timestamp, query, passage_ids, top_score, num_results)
            VALUES (?, ?, ?, ?, ?)
        ''', (datetime.now().isoformat(), query, passage_ids, top_score, len(passages)))
        
        conn.commit()
        conn.close()
    
    def update_trending_topics(self, topics: List[str], passage_boosts: Dict[str, float] = None):
        """
        Receive trending topics from Analytics Engine.
        
        This is the Analytics → RAG feedback loop.
        Analytics discovers what's trending, RAG adjusts retrieval.
        
        Args:
            topics: List of trending themes/keywords
            passage_boosts: Dict of passage_id -> boost_score for popular passages
        """
        print(f"\n📊 RAG System received trending topics from Analytics: {topics}")
        self.trending_topics = topics
        
        if passage_boosts:
            self.passage_boosts = passage_boosts
            print(f"   → Also received boosts for {len(passage_boosts)} popular passages")
    
    def get_passage_by_id(self, passage_id: str) -> Optional[Dict]:
        """Get a specific passage by ID."""
        result = self.collection.get(ids=[passage_id])
        
        if not result['ids']:
            return None
        
        return {
            'id': result['ids'][0],
            'text': result['documents'][0],
            'metadata': result['metadatas'][0]
        }
    
    def get_stats(self) -> Dict:
        """Get RAG system statistics for monitoring."""
        return {
            'total_passages': self.collection.count(),
            'embedding_dimension': 384,
            'trending_topics': self.trending_topics,
            'boosted_passages': len(self.passage_boosts)
        }


# Example usage and explanation
if __name__ == "__main__":
    print("=" * 80)
    print("RAG SYSTEM - The Hippocampus (Memory)")
    print("=" * 80)
    print()
    print("This component demonstrates semantic search - finding meaning, not just words.")
    print()
    
    # Initialize
    rag = RAGSystem(
        data_path="/tmp/marcus-cognitive-ai/data/marcus_aurelius_texts.json",
        db_path="/tmp/marcus-cognitive-ai/data/shared_database.db"
    )
    
    # Load knowledge base
    rag.initialize()
    
    print("\n" + "=" * 80)
    print("DEMONSTRATION: Semantic Search")
    print("=" * 80)
    
    # Example 1: Basic retrieval
    print("\n📝 Query: 'I'm stressed about work'")
    print("   (Notice: these exact words might not be in any passage)")
    results = rag.retrieve("I'm stressed about work", n_results=3)
    
    print("\n   Retrieved passages:")
    for i, passage in enumerate(results, 1):
        print(f"\n   {i}. Score: {passage['relevance_score']:.3f}")
        print(f"      {passage['text'][:100]}...")
        print(f"      Themes: {', '.join(passage['themes'])}")
    
    # Example 2: With ML preferences
    print("\n\n" + "=" * 80)
    print("DEMONSTRATION: ML-Enhanced Retrieval")
    print("=" * 80)
    print("\n📝 Same query, but user prefers 'brief' passages about 'control'")
    
    user_prefs = {
        'preferred_length': 'brief',
        'preferred_themes': {'control': 0.3, 'focus': 0.2}
    }
    
    results = rag.retrieve(
        "I'm stressed about work", 
        n_results=3,
        user_preferences=user_prefs
    )
    
    print("\n   Retrieved passages (personalized):")
    for i, passage in enumerate(results, 1):
        print(f"\n   {i}. Score: {passage['relevance_score']:.3f} | Length: {passage['length']}")
        print(f"      {passage['text'][:100]}...")
    
    # Example 3: With trending topics
    print("\n\n" + "=" * 80)
    print("DEMONSTRATION: Analytics-Enhanced Retrieval")
    print("=" * 80)
    
    # Simulate Analytics telling RAG that "anger" is trending
    rag.update_trending_topics(['anger', 'emotion'])
    
    print("\n📝 Query: 'dealing with difficult people'")
    results = rag.retrieve("dealing with difficult people", n_results=3)
    
    print("\n   Retrieved passages (boosted by trending topics):")
    for i, passage in enumerate(results, 1):
        print(f"\n   {i}. Score: {passage['relevance_score']:.3f}")
        print(f"      {passage['text'][:100]}...")
        print(f"      Keywords: {', '.join(passage['keywords'][:3])}")
    
    # Show stats
    print("\n\n" + "=" * 80)
    print("RAG SYSTEM STATS")
    print("=" * 80)
    stats = rag.get_stats()
    for key, value in stats.items():
        print(f"   {key}: {value}")

