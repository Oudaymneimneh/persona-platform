"""
Astra DB client for Marcus Aurelius AI
Handles vector database operations for profiles and reflections

DEPRECATED: This module is no longer actively used.
The application has migrated to PostgreSQL for all database operations.
This file is kept for reference or potential future vector operations.

Active database client: src/database/postgres_client.py
Migration date: October 2025
"""

import os
from typing import List, Dict, Optional, Any
from astrapy import DataAPIClient
from astrapy.collection import Collection
import logging

from config.settings import (
    ASTRA_DB_TOKEN, 
    ASTRA_DB_API_ENDPOINT, 
    ASTRA_DB_NAMESPACE,
    COLLECTION_NAME_PROFILES,
    COLLECTION_NAME_REFLECTIONS
)

logger = logging.getLogger(__name__)


# Global client instance
_astra_client_instance = None


def get_astra_client() -> 'AstraDBClient':
    """Get or create Astra DB client instance."""
    global _astra_client_instance
    if _astra_client_instance is None:
        _astra_client_instance = AstraDBClient()
    return _astra_client_instance


class AstraDBClient:
    """Astra DB client for vector operations"""
    
    def __init__(self):
        """Initialize Astra DB client"""
        if not ASTRA_DB_TOKEN or not ASTRA_DB_API_ENDPOINT:
            raise ValueError("Astra DB credentials not found in environment variables")
        
        self.client = DataAPIClient()
        # Use the API endpoint as the first parameter to get_database
        self.database = self.client.get_database(
            ASTRA_DB_API_ENDPOINT,
            token=ASTRA_DB_TOKEN
        )
        
        # Initialize collections lazily (only when needed)
        self.profiles_collection = None
        self.reflections_collection = None
    
    def _get_or_create_collection(self, collection_name: str) -> Collection:
        """Get or create a collection"""
        try:
            # Try to get existing collection
            return self.database.get_collection(collection_name)
        except Exception as e:
            # Collection doesn't exist, create it
            logger.info(f"Creating collection: {collection_name}")
            try:
                # Create collection with basic parameters
                return self.database.create_collection(collection_name)
            except Exception as create_error:
                logger.error(f"Failed to create collection {collection_name}: {create_error}")
                raise
    
    # Profile operations
    def save_profile(self, profile_data: Dict) -> str:
        """Save a philosophical profile"""
        try:
            if self.profiles_collection is None:
                self.profiles_collection = self._get_or_create_collection(COLLECTION_NAME_PROFILES)
            result = self.profiles_collection.insert_one(profile_data)
            logger.info(f"Profile saved with ID: {result.inserted_id}")
            return result.inserted_id
        except Exception as e:
            logger.error(f"Error saving profile: {e}")
            raise
    
    def get_profile(self, profile_id: str) -> Optional[Dict]:
        """Get a profile by ID"""
        try:
            if self.profiles_collection is None:
                self.profiles_collection = self._get_or_create_collection(COLLECTION_NAME_PROFILES)
            result = self.profiles_collection.find_one({"_id": profile_id})
            return result
        except Exception as e:
            logger.error(f"Error getting profile: {e}")
            return None
    
    def update_profile(self, profile_id: str, update_data: Dict) -> bool:
        """Update a profile"""
        try:
            if self.profiles_collection is None:
                self.profiles_collection = self._get_or_create_collection(COLLECTION_NAME_PROFILES)
            result = self.profiles_collection.update_one(
                {"_id": profile_id},
                {"$set": update_data}
            )
            return result['modifiedCount'] > 0
        except Exception as e:
            logger.error(f"Error updating profile: {e}")
            return False
    
    def delete_profile(self, profile_id: str) -> bool:
        """Delete a profile"""
        try:
            if self.profiles_collection is None:
                self.profiles_collection = self._get_or_create_collection(COLLECTION_NAME_PROFILES)
            result = self.profiles_collection.delete_one({"_id": profile_id})
            return result['deletedCount'] > 0
        except Exception as e:
            logger.error(f"Error deleting profile: {e}")
            return False
    
    # Reflection operations
    def save_reflection(self, reflection_data: Dict) -> str:
        """Save a personal reflection with vectorization"""
        try:
            if self.reflections_collection is None:
                self.reflections_collection = self._get_or_create_collection(COLLECTION_NAME_REFLECTIONS)
            result = self.reflections_collection.insert_one(reflection_data)
            logger.info(f"Reflection saved with ID: {result.inserted_id}")
            return result.inserted_id
        except Exception as e:
            logger.error(f"Error saving reflection: {e}")
            raise
    
    def get_user_reflections(self, profile_id: str, limit: int = 50) -> List[Dict]:
        """Get all reflections for a user"""
        try:
            if self.reflections_collection is None:
                self.reflections_collection = self._get_or_create_collection(COLLECTION_NAME_REFLECTIONS)
            result = self.reflections_collection.find(
                {"profile_id": profile_id},
                sort={"created_at": -1},
                limit=limit
            )
            return list(result)
        except Exception as e:
            logger.error(f"Error getting reflections: {e}")
            return []
    
    def search_similar_reflections(self, query_text: str, profile_id: str, limit: int = 5) -> List[Dict]:
        """Search for similar reflections using vector similarity"""
        try:
            if self.reflections_collection is None:
                self.reflections_collection = self._get_or_create_collection(COLLECTION_NAME_REFLECTIONS)
            result = self.reflections_collection.vector_find(
                query_text,
                limit=limit,
                filter={"profile_id": profile_id}
            )
            return list(result)
        except Exception as e:
            logger.error(f"Error searching reflections: {e}")
            return []
    
    def delete_reflection(self, reflection_id: str) -> bool:
        """Delete a reflection"""
        try:
            if self.reflections_collection is None:
                self.reflections_collection = self._get_or_create_collection(COLLECTION_NAME_REFLECTIONS)
            result = self.reflections_collection.delete_one({"_id": reflection_id})
            return result['deletedCount'] > 0
        except Exception as e:
            logger.error(f"Error deleting reflection: {e}")
            return False
    
    def get_reflection(self, reflection_id: str) -> Optional[Dict]:
        """Get a reflection by ID"""
        try:
            if self.reflections_collection is None:
                self.reflections_collection = self._get_or_create_collection(COLLECTION_NAME_REFLECTIONS)
            result = self.reflections_collection.find_one({"_id": reflection_id})
            return result
        except Exception as e:
            logger.error(f"Error getting reflection: {e}")
            return None
    
    # Utility methods
    def health_check(self) -> bool:
        """Check if database connection is healthy"""
        try:
            # Try to access the database
            collections = self.database.list_collection_names()
            return True
        except Exception as e:
            logger.error(f"Database health check failed: {e}")
            return False
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """Get statistics about collections"""
        try:
            stats = {}
            
            # Profile collection stats
            if self.profiles_collection is not None:
                profile_count = self.profiles_collection.count_documents({})
                stats['profiles'] = profile_count
            else:
                stats['profiles'] = 0
            
            # Reflections collection stats
            if self.reflections_collection is not None:
                reflection_count = self.reflections_collection.count_documents({})
                stats['reflections'] = reflection_count
            else:
                stats['reflections'] = 0
            
            return stats
        except Exception as e:
            logger.error(f"Error getting collection stats: {e}")
            return {"profiles": 0, "reflections": 0}