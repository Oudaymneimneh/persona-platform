"""
Session state management for Marcus Aurelius AI.
Centralized session state initialization and management.
"""

import streamlit as st
from typing import Dict, Any, Optional
from datetime import datetime

def init_session_state():
    """Initialize all session state variables with defaults."""
    
    defaults = {
        # User data
        "profile": None,
        "profile_id": None,
        "notes": [],
        "messages": [],
        
        # Application state
        "current_page": "home",
        "last_activity": datetime.now(),
        "session_start": datetime.now(),
        
        # AI components (lazy loaded)
        "langflow_client": None,
        "astra_client": None,
        "marcus_engine": None,
        
        # Gamification
        "streak_days": 0,
        "total_questions": 0,
        "achievements": [],
        "last_login": None,
        
        # UI state
        "sidebar_expanded": True,
        "theme": "light",
        "show_debug": False,
        
        # Sample question for quick start
        "sample_question": None,
    }
    
    # Initialize only if not already set
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

def get_user_id() -> Optional[str]:
    """Get current user ID from session state."""
    return st.session_state.get("profile_id")

def update_activity():
    """Update last activity timestamp."""
    st.session_state.last_activity = datetime.now()

def get_session_duration() -> float:
    """Get session duration in minutes."""
    if "session_start" in st.session_state:
        duration = datetime.now() - st.session_state.session_start
        return duration.total_seconds() / 60
    return 0

def increment_question_count():
    """Increment total questions asked."""
    st.session_state.total_questions = st.session_state.get("total_questions", 0) + 1

def add_achievement(achievement_type: str):
    """Add achievement to user's list."""
    if "achievements" not in st.session_state:
        st.session_state.achievements = []
    
    if achievement_type not in st.session_state.achievements:
        st.session_state.achievements.append(achievement_type)
        return True  # New achievement
    return False  # Already has this achievement

def get_session_stats() -> Dict[str, Any]:
    """Get comprehensive session statistics."""
    return {
        "session_duration_minutes": get_session_duration(),
        "total_questions": st.session_state.get("total_questions", 0),
        "notes_count": len(st.session_state.get("notes", [])),
        "messages_count": len(st.session_state.get("messages", [])),
        "achievements_count": len(st.session_state.get("achievements", [])),
        "streak_days": st.session_state.get("streak_days", 0),
        "has_profile": bool(st.session_state.get("profile")),
        "last_activity": st.session_state.get("last_activity"),
        "session_start": st.session_state.get("session_start")
    }

def clear_session():
    """Clear all session state (for logout/reset)."""
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    
    # Re-initialize with defaults
    init_session_state()

def save_session_data():
    """Save session data to persistent storage (placeholder for future implementation)."""
    # In a production app, you might save to a database or file
    # For now, this is handled by Streamlit's built-in session state
    pass

def load_session_data(user_id: str):
    """Load session data from persistent storage (placeholder for future implementation)."""
    # In a production app, you might load from a database
    # For now, this is handled by Streamlit's built-in session state
    pass


