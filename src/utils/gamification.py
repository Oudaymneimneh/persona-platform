"""
Gamification elements for Marcus Aurelius AI.
Psychological engagement systems for user retention.
"""

import streamlit as st
import random
from typing import List, Dict, Any
from datetime import datetime, timedelta

def calculate_streak(user_id: str) -> int:
    """Calculate user's daily login streak."""
    # For now, use session state. In production, this would query a database
    return st.session_state.get("streak_days", 0)

def award_achievement(user_id: str, achievement_type: str) -> bool:
    """Award achievement badge and return True if new achievement."""
    achievements = {
        "first_note": {"name": "📝 Note Taker", "description": "Created your first note"},
        "10_notes": {"name": "📚 Knowledge Seeker", "description": "Created 10 notes"},
        "first_question": {"name": "🤔 Curious Mind", "description": "Asked your first question"},
        "10_questions": {"name": "🤓 Wisdom Seeker", "description": "Asked 10 questions"},
        "30_day_streak": {"name": "🔥 On Fire!", "description": "30-day login streak"},
        "100_questions": {"name": "🧠 Philosopher", "description": "Asked 100 questions"},
        "profile_complete": {"name": "👤 Self-Knowledge", "description": "Completed your profile"},
        "daily_wisdom": {"name": "☀️ Daily Wisdom", "description": "Got wisdom every day for a week"}
    }
    
    if achievement_type in achievements:
        # Add to session state achievements
        if "achievements" not in st.session_state:
            st.session_state.achievements = []
        
        if achievement_type not in st.session_state.achievements:
            st.session_state.achievements.append(achievement_type)
            
            # Show achievement notification
            achievement = achievements[achievement_type]
            st.balloons()
            st.success(f"🏆 Achievement Unlocked: {achievement['name']}\n{achievement['description']}")
            return True
    
    return False

def get_motivational_message() -> str:
    """Return randomized encouragement message."""
    messages = [
        "💪 Keep crushing it!",
        "🔥 You're on fire today!",
        "⭐ Fantastic progress!",
        "🚀 Unstoppable!",
        "🎯 Perfect form!",
        "🌟 Shining bright!",
        "💎 Diamond mindset!",
        "🏆 Champion energy!",
        "⚡ Lightning fast!",
        "🎪 Amazing work!"
    ]
    return random.choice(messages)

def get_daily_wisdom_quote() -> str:
    """Get a daily wisdom quote for motivation."""
    quotes = [
        "The happiness of your life depends upon the quality of your thoughts.",
        "You have power over your mind - not outside events. Realize this, and you will find strength.",
        "Very little is needed to make a happy life; it is all within yourself, in your way of thinking.",
        "The best revenge is not to be like your enemy.",
        "Accept the things to which fate binds you, and love the people with whom fate brings you together.",
        "If it is not right, do not do it; if it is not true, do not say it.",
        "The soul becomes dyed with the color of its thoughts.",
        "Waste no more time arguing what a good man should be. Be one.",
        "The universe is change; our life is what our thoughts make it.",
        "Nothing happens to any man that he is not formed by nature to bear."
    ]
    return random.choice(quotes)

@st.fragment
def display_progress_widget():
    """Show user progress and stats in sidebar."""
    st.markdown("### 📊 Your Progress")
    
    # Get current stats
    notes_count = len(st.session_state.get("notes", []))
    questions_count = st.session_state.get("total_questions", 0)
    streak_days = st.session_state.get("streak_days", 0)
    achievements_count = len(st.session_state.get("achievements", []))
    
    # Display metrics
    col1, col2 = st.columns(2)
    
    with col1:
        st.metric("🔥 Streak", f"{streak_days} days")
        st.metric("📝 Notes", f"{notes_count}")
    
    with col2:
        st.metric("💬 Questions", f"{questions_count}")
        st.metric("🏆 Achievements", f"{achievements_count}")
    
    # Progress bars
    st.markdown("#### Progress")
    
    # Notes progress (next milestone: 10)
    notes_progress = min(notes_count / 10, 1.0)
    st.progress(notes_progress, text=f"Notes: {notes_count}/10")
    
    # Questions progress (next milestone: 50)
    questions_progress = min(questions_count / 50, 1.0)
    st.progress(questions_progress, text=f"Questions: {questions_count}/50")
    
    # Show next achievement
    show_next_achievement(notes_count, questions_count, streak_days)

def show_next_achievement(notes_count: int, questions_count: int, streak_days: int):
    """Show what achievement the user is working toward."""
    st.markdown("#### 🎯 Next Achievement")
    
    if notes_count < 1:
        st.info("📝 Create your first note!")
    elif notes_count < 10:
        st.info(f"📚 Create {10 - notes_count} more notes for 'Knowledge Seeker'")
    elif questions_count < 1:
        st.info("🤔 Ask your first question!")
    elif questions_count < 10:
        st.info(f"🤓 Ask {10 - questions_count} more questions for 'Wisdom Seeker'")
    elif streak_days < 7:
        st.info(f"🔥 Login {7 - streak_days} more days for 'Daily Wisdom'")
    else:
        st.success("🌟 You're doing great! Keep exploring wisdom!")

def check_and_award_achievements():
    """Check for new achievements and award them."""
    notes_count = len(st.session_state.get("notes", []))
    questions_count = st.session_state.get("total_questions", 0)
    streak_days = st.session_state.get("streak_days", 0)
    
    # Check various achievement conditions
    if notes_count >= 1:
        award_achievement("user", "first_note")
    
    if notes_count >= 10:
        award_achievement("user", "10_notes")
    
    if questions_count >= 1:
        award_achievement("user", "first_question")
    
    if questions_count >= 10:
        award_achievement("user", "10_questions")
    
    if questions_count >= 100:
        award_achievement("user", "100_questions")
    
    if streak_days >= 30:
        award_achievement("user", "30_day_streak")
    
    if st.session_state.get("profile"):
        award_achievement("user", "profile_complete")

def get_achievement_badge(achievement_type: str) -> str:
    """Get emoji badge for achievement type."""
    badges = {
        "first_note": "📝",
        "10_notes": "📚",
        "first_question": "🤔",
        "10_questions": "🤓",
        "30_day_streak": "🔥",
        "100_questions": "🧠",
        "profile_complete": "👤",
        "daily_wisdom": "☀️"
    }
    return badges.get(achievement_type, "🏆")

def display_achievements():
    """Display all user achievements."""
    achievements = st.session_state.get("achievements", [])
    
    if not achievements:
        st.info("No achievements yet. Start using Marcus AI to unlock them!")
        return
    
    st.markdown("### 🏆 Your Achievements")
    
    achievement_names = {
        "first_note": "📝 Note Taker",
        "10_notes": "📚 Knowledge Seeker", 
        "first_question": "🤔 Curious Mind",
        "10_questions": "🤓 Wisdom Seeker",
        "30_day_streak": "🔥 On Fire!",
        "100_questions": "🧠 Philosopher",
        "profile_complete": "👤 Self-Knowledge",
        "daily_wisdom": "☀️ Daily Wisdom"
    }
    
    for achievement in achievements:
        if achievement in achievement_names:
            st.markdown(f"✅ {achievement_names[achievement]}")

def update_streak():
    """Update user's login streak."""
    last_login = st.session_state.get("last_login")
    today = datetime.now().date()
    
    if last_login is None:
        # First login
        st.session_state.streak_days = 1
        st.session_state.last_login = today
    elif last_login == today:
        # Already logged in today
        pass
    elif last_login == today - timedelta(days=1):
        # Consecutive day
        st.session_state.streak_days = st.session_state.get("streak_days", 0) + 1
        st.session_state.last_login = today
    else:
        # Streak broken
        st.session_state.streak_days = 1
        st.session_state.last_login = today


