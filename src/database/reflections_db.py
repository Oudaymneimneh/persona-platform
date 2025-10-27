"""
Reflections database operations
High-level interface for reflection management and RAG
"""

from typing import List, Optional, Dict, Any
from models.reflection import Reflection
from .postgres_client import get_postgres_client, PostgreSQLClient
import logging

logger = logging.getLogger(__name__)


class ReflectionsDB:
    """Reflections database operations"""
    
    def __init__(self, postgres_client: Optional[PostgreSQLClient] = None):
        """Initialize with PostgreSQL client"""
        self.postgres_client = postgres_client or get_postgres_client()
    
    def save_reflection(self, reflection: Reflection) -> str:
        """Save a reflection to the database"""
        try:
            reflection_data = reflection.to_dict()
            reflection_id = self.postgres_client.save_reflection(reflection_data)
            logger.info(f"Reflection saved successfully: {reflection_id}")
            return reflection_id
        except Exception as e:
            logger.error(f"Failed to save reflection: {e}")
            raise
    
    def get_user_reflections(self, profile_id: str, limit: int = 50) -> List[Reflection]:
        """Get all reflections for a user"""
        try:
            reflections_data = self.postgres_client.get_user_reflections(profile_id, limit)
            reflections = [Reflection.from_dict(data) for data in reflections_data]
            logger.info(f"Retrieved {len(reflections)} reflections for profile: {profile_id}")
            return reflections
        except Exception as e:
            logger.error(f"Failed to get user reflections: {e}")
            return []
    
    def search_similar_reflections(self, query_text: str, profile_id: str, limit: int = 5) -> List[Reflection]:
        """Search for similar reflections using text search"""
        try:
            reflections_data = self.postgres_client.search_similar_reflections(
                query_text, profile_id, limit
            )
            reflections = [Reflection.from_dict(data) for data in reflections_data]
            logger.info(f"Found {len(reflections)} similar reflections for query")
            return reflections
        except Exception as e:
            logger.error(f"Failed to search similar reflections: {e}")
            return []
    
    def get_reflection(self, reflection_id: str) -> Optional[Reflection]:
        """Get a reflection by ID"""
        try:
            reflection_data = self.postgres_client.get_reflection(reflection_id)
            if reflection_data:
                return Reflection.from_dict(reflection_data)
            return None
        except Exception as e:
            logger.error(f"Failed to get reflection: {e}")
            return None
    
    def delete_reflection(self, reflection_id: str) -> bool:
        """Delete a reflection"""
        try:
            success = self.postgres_client.delete_reflection(reflection_id)
            if success:
                logger.info(f"Reflection deleted successfully: {reflection_id}")
            return success
        except Exception as e:
            logger.error(f"Failed to delete reflection: {e}")
            return False
    
    def get_reflections_for_rag(self, profile_id: str, query_text: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Get reflections formatted for RAG context"""
        try:
            similar_reflections = self.search_similar_reflections(query_text, profile_id, limit)
            
            # Format for RAG context
            rag_context = []
            for reflection in similar_reflections:
                rag_context.append({
                    "text": reflection.text,
                    "category": reflection.category,
                    "created_at": reflection.created_at.isoformat(),
                    "relevance": "high"  # Could be enhanced with similarity scores
                })
            
            logger.info(f"Prepared {len(rag_context)} reflections for RAG context")
            return rag_context
        except Exception as e:
            logger.error(f"Failed to get reflections for RAG: {e}")
            return []
    
    def get_reflection_stats(self, profile_id: str) -> Dict[str, Any]:
        """Get statistics about user's reflections"""
        try:
            all_reflections = self.get_user_reflections(profile_id, limit=1000)
            
            stats = {
                "total_reflections": len(all_reflections),
                "categories": {},
                "recent_count": 0
            }
            
            # Count by category
            for reflection in all_reflections:
                category = reflection.category or "uncategorized"
                stats["categories"][category] = stats["categories"].get(category, 0) + 1
            
            # Count recent reflections (last 7 days)
            from datetime import datetime, timedelta
            week_ago = datetime.utcnow() - timedelta(days=7)
            stats["recent_count"] = len([
                r for r in all_reflections 
                if r.created_at >= week_ago
            ])
            
            return stats
        except Exception as e:
            logger.error(f"Failed to get reflection stats: {e}")
            return {"total_reflections": 0, "categories": {}, "recent_count": 0}


