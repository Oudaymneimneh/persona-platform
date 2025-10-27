"""
ML Model - The Prefrontal Cortex (Decision-Making & Learning)

This component learns from user interactions and personalizes the experience.

Key Responsibilities:
- Learn user preferences over time
- Predict user needs based on context
- Enhance RAG queries with predicted keywords
- Personalize response style (brief vs detailed)
- Rank passages based on learned preferences
- Receive feedback to improve predictions
"""

import sqlite3
import json
import pickle
from typing import List, Dict, Optional, Tuple
from datetime import datetime, time
from collections import defaultdict, Counter
import numpy as np

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
except ImportError:
    print("Note: scikit-learn not installed yet. Install with: pip install -r requirements.txt")


class MLModel:
    """
    The Learning & Decision-Making component.
    
    This learns patterns about individual users and adapts over time.
    It's not a deep neural network (could be enhanced to one), but rather
    a smart system that learns from interactions.
    """
    
    def __init__(self, db_path: str, model_path: str = "/tmp/marcus-cognitive-ai/data/ml_models"):
        """
        Initialize the ML Model.
        
        Args:
            db_path: Path to shared SQLite database
            model_path: Path to save/load trained models
        """
        self.db_path = db_path
        self.model_path = model_path
        
        # User profiles: learned preferences for each user
        self.user_profiles = {}  # user_id -> UserProfile
        
        # System-wide patterns from Analytics
        self.global_patterns = {}
        
        print("🧠 ML Model initialized")
        print("   → Ready to learn from interactions")
        print("   → Will personalize based on user history")
    
    def initialize(self):
        """Set up database tables for ML data."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # User interactions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_interactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT,
                timestamp TEXT,
                query TEXT,
                context TEXT,
                passage_id TEXT,
                feedback_score REAL,
                time_of_day TEXT,
                query_length INTEGER,
                selected BOOLEAN
            )
        ''')
        
        # User profiles table (stores learned preferences)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_profiles (
                user_id TEXT PRIMARY KEY,
                preferred_themes TEXT,
                preferred_length TEXT,
                preferred_keywords TEXT,
                interaction_count INTEGER,
                last_updated TEXT,
                profile_data TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
        print("   ✓ Database tables ready")
    
    def get_user_profile(self, user_id: str) -> Dict:
        """
        Get or create user profile.
        
        This is the personalization core - each user has a learned profile.
        """
        if user_id not in self.user_profiles:
            # Try to load from database
            profile = self._load_profile_from_db(user_id)
            if profile:
                self.user_profiles[user_id] = profile
            else:
                # Create new profile
                self.user_profiles[user_id] = {
                    'preferred_themes': {},
                    'preferred_length': None,
                    'preferred_keywords': [],
                    'interaction_count': 0,
                    'query_patterns': [],
                    'feedback_history': [],
                    'time_patterns': defaultdict(list),  # time of day -> query types
                }
        
        return self.user_profiles[user_id]
    
    def enhance_query(self, user_id: str, query: str, context: Optional[Dict] = None) -> Dict:
        """
        Enhance a query with predicted keywords and preferences.
        
        This is ML → RAG interaction.
        ML predicts what the user really needs, enhances the query,
        then RAG uses the enhanced query for better retrieval.
        
        Args:
            user_id: User identifier
            query: Original user query
            context: Additional context (time of day, etc.)
            
        Returns:
            Enhancement data to send to RAG
        """
        print(f"\n🤖 ML Model enhancing query for user '{user_id}'")
        
        profile = self.get_user_profile(user_id)
        
        # Predict additional keywords based on user history
        enhanced_keywords = self._predict_keywords(user_id, query, profile)
        
        # Determine preferred passage length
        preferred_length = profile.get('preferred_length', 'medium')
        
        # Get theme preferences
        preferred_themes = profile.get('preferred_themes', {})
        
        # Time-based predictions
        if context and 'time_of_day' in context:
            time_insights = self._get_time_based_insights(user_id, context['time_of_day'], profile)
            enhanced_keywords.extend(time_insights)
        
        enhancement = {
            'original_query': query,
            'enhanced_keywords': enhanced_keywords,
            'user_preferences': {
                'preferred_length': preferred_length,
                'preferred_themes': preferred_themes
            },
            'confidence': min(profile['interaction_count'] / 10.0, 1.0)  # More interactions = more confidence
        }
        
        if enhanced_keywords:
            print(f"   → Added keywords: {enhanced_keywords}")
        print(f"   → Preferred length: {preferred_length}")
        if preferred_themes:
            top_themes = sorted(preferred_themes.items(), key=lambda x: x[1], reverse=True)[:3]
            print(f"   → Top themes: {[t[0] for t in top_themes]}")
        print(f"   → Confidence: {enhancement['confidence']:.2f} ({profile['interaction_count']} interactions)")
        
        return enhancement
    
    def _predict_keywords(self, user_id: str, query: str, profile: Dict) -> List[str]:
        """
        Predict additional keywords based on user's past queries.
        
        This is where ML "learns" what user cares about.
        Example: If user often searches for "stress" and "work" together,
        a query about "stress" might predict "work" as additional keyword.
        """
        keywords = []
        
        # Get user's past queries
        past_queries = profile.get('query_patterns', [])
        
        if len(past_queries) < 3:
            return keywords  # Not enough data yet
        
        # Simple co-occurrence analysis
        # In a production system, this could be a neural network
        query_words = set(query.lower().split())
        
        # Find themes that often appear with query words
        theme_counter = Counter()
        for past_query in past_queries[-20:]:  # Last 20 queries
            past_words = set(past_query.lower().split())
            if query_words & past_words:  # If there's overlap
                theme_counter.update(past_words - query_words)
        
        # Get top predicted keywords
        if theme_counter:
            keywords = [word for word, count in theme_counter.most_common(3) if count > 1]
        
        return keywords
    
    def _get_time_based_insights(self, user_id: str, time_of_day: str, profile: Dict) -> List[str]:
        """
        Predict needs based on time of day.
        
        Example: User often searches for "motivation" in morning,
        "stress" in evening. Use this pattern for predictions.
        """
        time_patterns = profile.get('time_patterns', {})
        
        if time_of_day in time_patterns and len(time_patterns[time_of_day]) > 2:
            # Get common themes for this time
            common = Counter(time_patterns[time_of_day]).most_common(2)
            return [theme for theme, count in common]
        
        return []
    
    def rank_passages(self, user_id: str, passages: List[Dict], query: str) -> List[Dict]:
        """
        Re-rank passages based on user preferences.
        
        This is RAG → ML → User interaction.
        RAG retrieves candidates, ML ranks them by user preference.
        
        Args:
            user_id: User identifier
            passages: Passages from RAG system
            query: Original query
            
        Returns:
            Re-ranked passages
        """
        print(f"\n🎯 ML Model ranking {len(passages)} passages for user '{user_id}'")
        
        profile = self.get_user_profile(user_id)
        
        if profile['interaction_count'] < 2:
            print("   → Not enough data for personalized ranking yet")
            return passages
        
        # Score each passage based on learned preferences
        for passage in passages:
            ml_score = self._score_passage(passage, profile)
            # Combine with RAG relevance score
            passage['ml_score'] = ml_score
            passage['final_score'] = (
                0.6 * passage['relevance_score'] +  # RAG semantic match
                0.4 * ml_score  # ML personalization
            )
        
        # Sort by final score
        ranked = sorted(passages, key=lambda x: x['final_score'], reverse=True)
        
        print(f"   ✓ Re-ranked based on user preferences")
        print(f"   ✓ Top passage: {ranked[0]['id']} (final score: {ranked[0]['final_score']:.3f})")
        
        return ranked
    
    def _score_passage(self, passage: Dict, profile: Dict) -> float:
        """
        Score a passage based on user preferences.
        
        This is the core of personalization.
        """
        score = 0.5  # Base score
        
        # Preferred themes
        preferred_themes = profile.get('preferred_themes', {})
        for theme in passage.get('theme', []):
            if theme in preferred_themes:
                score += preferred_themes[theme] * 0.2
        
        # Preferred length
        preferred_length = profile.get('preferred_length')
        if preferred_length and passage.get('length') == preferred_length:
            score += 0.2
        
        # Preferred keywords
        preferred_keywords = profile.get('preferred_keywords', [])
        passage_keywords = passage.get('keywords', [])
        keyword_overlap = len(set(preferred_keywords) & set(passage_keywords))
        score += keyword_overlap * 0.1
        
        return min(score, 1.0)  # Cap at 1.0
    
    def record_interaction(
        self, 
        user_id: str, 
        query: str,
        passages: List[Dict],
        selected_passage: Optional[Dict] = None,
        feedback_score: Optional[float] = None,
        context: Optional[Dict] = None
    ):
        """
        Record a user interaction for learning.
        
        This is where learning happens. Every interaction teaches the system.
        
        Args:
            user_id: User identifier
            query: User's query
            passages: Passages that were shown
            selected_passage: Which passage user selected/engaged with
            feedback_score: Explicit feedback (1-5 stars, thumbs up/down, etc.)
            context: Additional context (time, session, etc.)
        """
        print(f"\n📝 ML Model recording interaction for user '{user_id}'")
        
        # Get current time info
        now = datetime.now()
        time_of_day = self._get_time_period(now.time())
        
        # Save to database
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        context_json = json.dumps(context) if context else None
        
        for passage in passages:
            is_selected = (selected_passage and passage['id'] == selected_passage['id'])
            
            cursor.execute('''
                INSERT INTO user_interactions 
                (user_id, timestamp, query, context, passage_id, feedback_score, 
                 time_of_day, query_length, selected)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                user_id,
                now.isoformat(),
                query,
                context_json,
                passage['id'],
                feedback_score if is_selected else None,
                time_of_day,
                len(query),
                is_selected
            ))
        
        conn.commit()
        conn.close()
        
        # Update user profile
        self._update_profile(user_id, query, selected_passage, feedback_score, time_of_day)
        
        print(f"   ✓ Interaction recorded")
        print(f"   ✓ User profile updated")
    
    def _update_profile(
        self, 
        user_id: str, 
        query: str,
        selected_passage: Optional[Dict],
        feedback_score: Optional[float],
        time_of_day: str
    ):
        """
        Update user profile based on interaction.
        
        This is incremental learning - the profile gets better over time.
        """
        profile = self.get_user_profile(user_id)
        
        # Update interaction count
        profile['interaction_count'] += 1
        
        # Update query patterns
        profile['query_patterns'].append(query)
        if len(profile['query_patterns']) > 50:  # Keep last 50
            profile['query_patterns'] = profile['query_patterns'][-50:]
        
        # Learn from selected passage
        if selected_passage:
            # Learn theme preferences
            for theme in selected_passage.get('theme', []):
                if theme not in profile['preferred_themes']:
                    profile['preferred_themes'][theme] = 0.1
                else:
                    # Increase preference (with decay for older preferences)
                    profile['preferred_themes'][theme] = min(
                        profile['preferred_themes'][theme] + 0.1,
                        1.0
                    )
            
            # Learn length preference
            length = selected_passage.get('length')
            if length:
                if not profile['preferred_length']:
                    profile['preferred_length'] = length
                else:
                    # Update if consistently choosing same length
                    profile.setdefault('length_counts', Counter())[length] += 1
                    most_common = profile['length_counts'].most_common(1)[0]
                    if most_common[1] >= 3:  # After 3+ selections
                        profile['preferred_length'] = most_common[0]
            
            # Learn keyword preferences
            keywords = selected_passage.get('keywords', [])
            for keyword in keywords:
                if keyword not in profile['preferred_keywords']:
                    profile['preferred_keywords'].append(keyword)
            
            # Keep top 20 keywords
            if len(profile['preferred_keywords']) > 20:
                profile['preferred_keywords'] = profile['preferred_keywords'][-20:]
        
        # Learn time patterns
        if selected_passage:
            for theme in selected_passage.get('theme', []):
                profile['time_patterns'][time_of_day].append(theme)
        
        # Record feedback
        if feedback_score is not None:
            profile['feedback_history'].append(feedback_score)
            if len(profile['feedback_history']) > 100:
                profile['feedback_history'] = profile['feedback_history'][-100:]
        
        # Save to database
        self._save_profile_to_db(user_id, profile)
    
    def _get_time_period(self, t: time) -> str:
        """Categorize time of day."""
        hour = t.hour
        if 5 <= hour < 12:
            return 'morning'
        elif 12 <= hour < 17:
            return 'afternoon'
        elif 17 <= hour < 21:
            return 'evening'
        else:
            return 'night'
    
    def _save_profile_to_db(self, user_id: str, profile: Dict):
        """Save user profile to database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Serialize complex data
        profile_json = json.dumps({
            'time_patterns': dict(profile.get('time_patterns', {})),
            'feedback_history': profile.get('feedback_history', []),
            'query_patterns': profile.get('query_patterns', []),
            'length_counts': dict(profile.get('length_counts', {}))
        })
        
        cursor.execute('''
            INSERT OR REPLACE INTO user_profiles 
            (user_id, preferred_themes, preferred_length, preferred_keywords, 
             interaction_count, last_updated, profile_data)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            user_id,
            json.dumps(profile.get('preferred_themes', {})),
            profile.get('preferred_length', ''),
            json.dumps(profile.get('preferred_keywords', [])),
            profile['interaction_count'],
            datetime.now().isoformat(),
            profile_json
        ))
        
        conn.commit()
        conn.close()
    
    def _load_profile_from_db(self, user_id: str) -> Optional[Dict]:
        """Load user profile from database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT preferred_themes, preferred_length, preferred_keywords,
                   interaction_count, profile_data
            FROM user_profiles
            WHERE user_id = ?
        ''', (user_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return None
        
        # Deserialize
        profile_data = json.loads(row[4]) if row[4] else {}
        
        profile = {
            'preferred_themes': json.loads(row[0]) if row[0] else {},
            'preferred_length': row[1] or None,
            'preferred_keywords': json.loads(row[2]) if row[2] else [],
            'interaction_count': row[3],
            'time_patterns': defaultdict(list, profile_data.get('time_patterns', {})),
            'feedback_history': profile_data.get('feedback_history', []),
            'query_patterns': profile_data.get('query_patterns', []),
            'length_counts': Counter(profile_data.get('length_counts', {}))
        }
        
        return profile
    
    def receive_global_patterns(self, patterns: Dict):
        """
        Receive system-wide patterns from Analytics.
        
        This is Analytics → ML feedback loop.
        Analytics discovers trends, ML uses them to improve predictions.
        
        Args:
            patterns: Trending topics, successful patterns, etc.
        """
        print(f"\n📊 ML Model received global patterns from Analytics")
        self.global_patterns = patterns
        
        if 'trending_topics' in patterns:
            print(f"   → Trending topics: {patterns['trending_topics']}")
        if 'successful_patterns' in patterns:
            print(f"   → Will prioritize successful patterns")
    
    def get_stats(self, user_id: Optional[str] = None) -> Dict:
        """Get ML model statistics."""
        if user_id:
            profile = self.get_user_profile(user_id)
            return {
                'user_id': user_id,
                'interaction_count': profile['interaction_count'],
                'preferred_themes': profile.get('preferred_themes', {}),
                'preferred_length': profile.get('preferred_length'),
                'avg_feedback': np.mean(profile['feedback_history']) if profile['feedback_history'] else None
            }
        else:
            return {
                'total_users': len(self.user_profiles),
                'has_global_patterns': bool(self.global_patterns)
            }


# Example usage
if __name__ == "__main__":
    print("=" * 80)
    print("ML MODEL - The Prefrontal Cortex (Learning & Decision-Making)")
    print("=" * 80)
    print()
    print("This component learns from interactions and personalizes the experience.")
    print()
    
    # Initialize
    ml = MLModel(db_path="/tmp/marcus-cognitive-ai/data/shared_database.db")
    ml.initialize()
    
    print("\n" + "=" * 80)
    print("DEMONSTRATION: Learning from Interactions")
    print("=" * 80)
    
    user_id = "alice"
    
    # Simulate interaction 1
    print(f"\n📝 Interaction 1: New user '{user_id}'")
    enhancement = ml.enhance_query(user_id, "I'm stressed")
    print(f"   First interaction - no personalization yet")
    
    # Simulate selection of a passage about "control"
    ml.record_interaction(
        user_id=user_id,
        query="I'm stressed",
        passages=[{'id': 'med_4_49', 'theme': ['control', 'serenity'], 'length': 'medium', 'keywords': ['control', 'perception']}],
        selected_passage={'id': 'med_4_49', 'theme': ['control', 'serenity'], 'length': 'medium', 'keywords': ['control', 'perception']},
        feedback_score=5.0
    )
    
    # Simulate interaction 2
    print(f"\n📝 Interaction 2: Same user, new query")
    ml.record_interaction(
        user_id=user_id,
        query="feeling overwhelmed",
        passages=[{'id': 'med_8_32', 'theme': ['acceptance', 'flow'], 'length': 'detailed', 'keywords': ['anxiety', 'present']}],
        selected_passage={'id': 'med_8_32', 'theme': ['acceptance', 'flow'], 'length': 'detailed', 'keywords': ['anxiety', 'present']},
        feedback_score=4.0
    )
    
    # Simulate interaction 3
    print(f"\n📝 Interaction 3: Learning preferences")
    ml.record_interaction(
        user_id=user_id,
        query="dealing with anger",
        passages=[{'id': 'med_10_8', 'theme': ['anger', 'control'], 'length': 'brief', 'keywords': ['anger', 'perception']}],
        selected_passage={'id': 'med_10_8', 'theme': ['anger', 'control'], 'length': 'brief', 'keywords': ['anger', 'perception']},
        feedback_score=5.0
    )
    
    # Now show enhanced query
    print(f"\n📝 Interaction 4: System has learned preferences")
    enhancement = ml.enhance_query(user_id, "I'm stressed at work")
    print(f"\n   Enhanced query result:")
    print(f"   - Keywords added: {enhancement['enhanced_keywords']}")
    print(f"   - Preferred length: {enhancement['user_preferences']['preferred_length']}")
    print(f"   - Confidence: {enhancement['confidence']:.2f}")
    
    # Show user stats
    print("\n" + "=" * 80)
    print("USER PROFILE")
    print("=" * 80)
    stats = ml.get_stats(user_id)
    for key, value in stats.items():
        print(f"   {key}: {value}")

