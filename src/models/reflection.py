"""
Reflection data model for personal reflections
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
import uuid


class Reflection(BaseModel):
    """Personal reflection schema for RAG"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), alias="_id")
    profile_id: str
    text: str
    category: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
    
    def to_dict(self) -> dict:
        """Convert to dictionary for database storage"""
        return {
            "_id": self.id,
            "profile_id": self.profile_id,
            "text": self.text,
            "category": self.category,
            "created_at": self.created_at.isoformat(),
            "$vectorize": self.text  # For Astra DB vectorization
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "Reflection":
        """Create Reflection from dictionary"""
        # Handle datetime conversion
        if isinstance(data.get("created_at"), str):
            data["created_at"] = datetime.fromisoformat(data["created_at"])
        
        # Remove vectorize field if present (it's for Astra DB only)
        data.pop("$vectorize", None)
        
        return cls(**data)
