"""
Profile data model for philosophical profiles
"""

from datetime import datetime
from typing import List, Dict, Optional
from pydantic import BaseModel, Field
import uuid


class PhilosophyPractice(BaseModel):
    """Philosophy practice preferences"""
    meditation_frequency: str
    journaling_habit: str
    reflection_time: str
    reading_practice: str


class Profile(BaseModel):
    """Philosophical profile schema"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), alias="_id")
    name: str
    life_stage: str
    life_situation: str
    primary_focus: List[str] = Field(default_factory=list)
    virtues_to_develop: List[str] = Field(default_factory=list)
    life_challenges: List[str] = Field(default_factory=list)
    philosophy_practice: PhilosophyPractice
    wisdom_preference: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for database storage"""
        return {
            "_id": self.id,
            "name": self.name,
            "life_stage": self.life_stage,
            "life_situation": self.life_situation,
            "primary_focus": self.primary_focus,
            "virtues_to_develop": self.virtues_to_develop,
            "life_challenges": self.life_challenges,
            "philosophy_practice": self.philosophy_practice.dict(),
            "wisdom_preference": self.wisdom_preference,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> "Profile":
        """Create Profile from dictionary"""
        # Handle datetime conversion
        if isinstance(data.get("created_at"), str):
            data["created_at"] = datetime.fromisoformat(data["created_at"])
        if isinstance(data.get("updated_at"), str):
            data["updated_at"] = datetime.fromisoformat(data["updated_at"])
        
        # Handle philosophy_practice conversion
        if isinstance(data.get("philosophy_practice"), dict):
            data["philosophy_practice"] = PhilosophyPractice(**data["philosophy_practice"])
        
        return cls(**data)
    
    def update_timestamp(self):
        """Update the updated_at timestamp"""
        self.updated_at = datetime.utcnow()
