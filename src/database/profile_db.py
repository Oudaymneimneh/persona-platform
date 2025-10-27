"""
Profile database operations
High-level interface for profile management
"""

from typing import Optional, Dict, Any
from models.profile import Profile
from .postgres_client import get_postgres_client, PostgreSQLClient
import logging

logger = logging.getLogger(__name__)


class ProfileDB:
    """Profile database operations"""
    
    def __init__(self, postgres_client: Optional[PostgreSQLClient] = None):
        """Initialize with PostgreSQL client"""
        self.postgres_client = postgres_client or get_postgres_client()
    
    def save_profile(self, profile: Profile) -> str:
        """Save a profile to the database"""
        try:
            profile_data = profile.to_dict()
            profile_id = self.postgres_client.save_profile(profile_data)
            logger.info(f"Profile saved successfully: {profile_id}")
            return profile_id
        except Exception as e:
            logger.error(f"Failed to save profile: {e}")
            raise
    
    def get_profile(self, profile_id: str) -> Optional[Profile]:
        """Get a profile by ID"""
        try:
            profile_data = self.postgres_client.get_profile(profile_id)
            if profile_data:
                return Profile.from_dict(profile_data)
            return None
        except Exception as e:
            logger.error(f"Failed to get profile: {e}")
            return None
    
    def update_profile(self, profile: Profile) -> bool:
        """Update an existing profile"""
        try:
            profile.update_timestamp()
            update_data = profile.to_dict()
            # Remove _id from update data
            update_data.pop("_id", None)
            
            success = self.postgres_client.update_profile(profile._id, update_data)
            if success:
                logger.info(f"Profile updated successfully: {profile._id}")
            return success
        except Exception as e:
            logger.error(f"Failed to update profile: {e}")
            return False
    
    def delete_profile(self, profile_id: str) -> bool:
        """Delete a profile"""
        try:
            success = self.postgres_client.delete_profile(profile_id)
            if success:
                logger.info(f"Profile deleted successfully: {profile_id}")
            return success
        except Exception as e:
            logger.error(f"Failed to delete profile: {e}")
            return False
    
    def profile_exists(self, profile_id: str) -> bool:
        """Check if a profile exists"""
        try:
            profile = self.get_profile(profile_id)
            return profile is not None
        except Exception as e:
            logger.error(f"Failed to check profile existence: {e}")
            return False