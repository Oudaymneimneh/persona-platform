"""
Analytics Engine - Meta-Cognition (Reflection & Optimization)

This component observes the entire system and generates insights.

Key Responsibilities:
- Track all user interactions system-wide
- Identify trending topics and themes
- Analyze which passages are most effective
- Generate insights about user needs
- Provide feedback to RAG (trending topics) and ML (patterns)
- Monitor system performance
- Optimize the system over time
"""

import sqlite3
import json
from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta
from collections import Counter, defaultdict
import numpy as np


class AnalyticsEngine:
    """
    The Meta-Cognition component.
    
    This is like self-awareness - the system thinking about its own performance.
    It watches everything, finds patterns, and tells other components how to improve.
    """
    
    def __init__(self, db_path: str):
        """
        Initialize Analytics Engine.
        
        Args:
            db_path: Path to shared SQLite database
        """
        self.db_path = db_path
        
        # Cache for computed insights
        self.insights_cache = {}
        self.last_analysis = None
        
        print("📊 Analytics Engine initialized")
        print("   → Monitoring all system interactions")
        print("   → Ready to generate insights")
    
    def initialize(self):
        """Set up database tables for analytics."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # System insights table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS system_insights (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                insight_type TEXT,
                insight_data TEXT,
                applied BOOLEAN DEFAULT FALSE
            )
        ''')
        
        # Analytics metrics table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS analytics_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                metric_name TEXT,
                metric_value REAL,
                metadata TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
        print("   ✓ Analytics tables ready")
    
    def analyze_system(self, time_window_hours: int = 24) -> Dict:
        """
        Perform comprehensive system analysis.
        
        This is the main "thinking about thinking" function.
        It looks at all the data and generates insights.
        
        Args:
            time_window_hours: How far back to analyze
            
        Returns:
            Comprehensive insights about the system
        """
        print(f"\n🔬 Analytics Engine analyzing last {time_window_hours} hours...")
        
        cutoff_time = datetime.now() - timedelta(hours=time_window_hours)
        
        insights = {
            'timestamp': datetime.now().isoformat(),
            'time_window_hours': time_window_hours,
            'trending_topics': self._identify_trending_topics(cutoff_time),
            'popular_passages': self._identify_popular_passages(cutoff_time),
            'user_patterns': self._analyze_user_patterns(cutoff_time),
            'query_patterns': self._analyze_query_patterns(cutoff_time),
            'system_performance': self._analyze_performance(cutoff_time),
            'recommendations': []
        }
        
        # Generate recommendations based on insights
        insights['recommendations'] = self._generate_recommendations(insights)
        
        # Cache insights
        self.insights_cache = insights
        self.last_analysis = datetime.now()
        
        # Save insights to database
        self._save_insights(insights)
        
        # Log metrics
        self._log_metrics(insights)
        
        print("   ✓ Analysis complete")
        self._print_insights_summary(insights)
        
        return insights
    
    def _identify_trending_topics(self, cutoff_time: datetime) -> List[Dict]:
        """
        Identify what topics/themes are trending.
        
        This is crucial for RAG and ML:
        - RAG can boost trending passages
        - ML can predict trending needs
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get recent queries
        cursor.execute('''
            SELECT query, timestamp 
            FROM user_interactions 
            WHERE timestamp > ?
        ''', (cutoff_time.isoformat(),))
        
        queries = cursor.fetchall()
        
        # Get passages that were selected
        cursor.execute('''
            SELECT passage_id
            FROM user_interactions
            WHERE timestamp > ? AND selected = 1
        ''', (cutoff_time.isoformat(),))
        
        selected_passages = [row[0] for row in cursor.fetchall()]
        
        conn.close()
        
        # Extract keywords from queries
        query_words = []
        for query, timestamp in queries:
            # Simple tokenization (could use NLP for better results)
            words = [w.lower() for w in query.split() if len(w) > 3]
            query_words.extend(words)
        
        # Count frequencies
        word_freq = Counter(query_words)
        
        # Get top trending topics
        trending = []
        for word, count in word_freq.most_common(10):
            # Calculate trend score (could be more sophisticated)
            trend_score = count / max(len(queries), 1)
            trending.append({
                'topic': word,
                'frequency': count,
                'trend_score': trend_score
            })
        
        return trending[:5]  # Top 5
    
    def _identify_popular_passages(self, cutoff_time: datetime) -> List[Dict]:
        """
        Identify which passages are most popular/effective.
        
        This tells RAG which passages to boost.
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get passage statistics
        cursor.execute('''
            SELECT passage_id, 
                   COUNT(*) as selection_count,
                   AVG(feedback_score) as avg_feedback
            FROM user_interactions
            WHERE timestamp > ? AND selected = 1
            GROUP BY passage_id
            ORDER BY selection_count DESC, avg_feedback DESC
            LIMIT 10
        ''', (cutoff_time.isoformat(),))
        
        popular = []
        for row in cursor.fetchall():
            popular.append({
                'passage_id': row[0],
                'selection_count': row[1],
                'avg_feedback': row[2] if row[2] else None,
                'popularity_score': row[1] * (row[2] if row[2] else 1.0)
            })
        
        conn.close()
        return popular
    
    def _analyze_user_patterns(self, cutoff_time: datetime) -> Dict:
        """
        Analyze user behavior patterns.
        
        This tells ML about system-wide patterns to learn from.
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Total users
        cursor.execute('''
            SELECT COUNT(DISTINCT user_id) 
            FROM user_interactions
            WHERE timestamp > ?
        ''', (cutoff_time.isoformat(),))
        active_users = cursor.fetchone()[0]
        
        # Interaction patterns by time of day
        cursor.execute('''
            SELECT time_of_day, COUNT(*) 
            FROM user_interactions
            WHERE timestamp > ?
            GROUP BY time_of_day
        ''', (cutoff_time.isoformat(),))
        time_patterns = dict(cursor.fetchall())
        
        # Average interactions per user
        cursor.execute('''
            SELECT AVG(interaction_count)
            FROM (
                SELECT user_id, COUNT(*) as interaction_count
                FROM user_interactions
                WHERE timestamp > ?
                GROUP BY user_id
            )
        ''', (cutoff_time.isoformat(),))
        avg_interactions = cursor.fetchone()[0] or 0
        
        conn.close()
        
        return {
            'active_users': active_users,
            'time_of_day_patterns': time_patterns,
            'avg_interactions_per_user': round(avg_interactions, 2),
            'peak_time': max(time_patterns.items(), key=lambda x: x[1])[0] if time_patterns else None
        }
    
    def _analyze_query_patterns(self, cutoff_time: datetime) -> Dict:
        """
        Analyze what types of queries users are making.
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get all queries
        cursor.execute('''
            SELECT query, query_length
            FROM user_interactions
            WHERE timestamp > ?
        ''', (cutoff_time.isoformat(),))
        
        queries = cursor.fetchall()
        conn.close()
        
        if not queries:
            return {}
        
        lengths = [q[1] for q in queries if q[1]]
        
        # Categorize query types (simple heuristic)
        emotional_queries = sum(1 for q in queries if any(
            word in q[0].lower() 
            for word in ['stress', 'angry', 'sad', 'anxious', 'overwhelmed', 'frustrated']
        ))
        
        action_queries = sum(1 for q in queries if any(
            word in q[0].lower()
            for word in ['how', 'what', 'should', 'can', 'deal', 'handle']
        ))
        
        return {
            'total_queries': len(queries),
            'avg_query_length': round(np.mean(lengths), 2) if lengths else 0,
            'emotional_queries_pct': round(emotional_queries / len(queries) * 100, 1),
            'action_queries_pct': round(action_queries / len(queries) * 100, 1)
        }
    
    def _analyze_performance(self, cutoff_time: datetime) -> Dict:
        """
        Analyze system performance metrics.
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Average feedback score
        cursor.execute('''
            SELECT AVG(feedback_score)
            FROM user_interactions
            WHERE timestamp > ? AND feedback_score IS NOT NULL
        ''', (cutoff_time.isoformat(),))
        avg_feedback = cursor.fetchone()[0]
        
        # Selection rate (how often users select from results)
        cursor.execute('''
            SELECT 
                SUM(CASE WHEN selected = 1 THEN 1 ELSE 0 END) * 1.0 / COUNT(*) as selection_rate
            FROM user_interactions
            WHERE timestamp > ?
        ''', (cutoff_time.isoformat(),))
        selection_rate = cursor.fetchone()[0]
        
        # RAG performance
        cursor.execute('''
            SELECT AVG(top_score), COUNT(*)
            FROM rag_retrievals
            WHERE timestamp > ?
        ''', (cutoff_time.isoformat(),))
        rag_stats = cursor.fetchone()
        
        conn.close()
        
        return {
            'avg_user_feedback': round(avg_feedback, 2) if avg_feedback else None,
            'selection_rate': round(selection_rate * 100, 1) if selection_rate else None,
            'avg_rag_relevance': round(rag_stats[0], 3) if rag_stats[0] else None,
            'total_retrievals': rag_stats[1] or 0
        }
    
    def _generate_recommendations(self, insights: Dict) -> List[Dict]:
        """
        Generate actionable recommendations based on insights.
        
        This is where Analytics tells other components what to do.
        """
        recommendations = []
        
        # Recommendation for RAG: Boost trending topics
        if insights['trending_topics']:
            trending_topics = [t['topic'] for t in insights['trending_topics'][:3]]
            recommendations.append({
                'component': 'RAG',
                'action': 'boost_topics',
                'data': trending_topics,
                'reason': f'Topics trending: {", ".join(trending_topics)}'
            })
        
        # Recommendation for RAG: Boost popular passages
        if insights['popular_passages']:
            popular_ids = {p['passage_id']: p['popularity_score'] / 100.0 
                          for p in insights['popular_passages'][:5]}
            recommendations.append({
                'component': 'RAG',
                'action': 'boost_passages',
                'data': popular_ids,
                'reason': f'Boost {len(popular_ids)} highly effective passages'
            })
        
        # Recommendation for ML: System-wide patterns
        if insights['user_patterns']:
            recommendations.append({
                'component': 'ML',
                'action': 'update_global_patterns',
                'data': {
                    'trending_topics': [t['topic'] for t in insights['trending_topics']],
                    'peak_time': insights['user_patterns'].get('peak_time'),
                    'successful_patterns': insights['popular_passages'][:3]
                },
                'reason': 'Share system-wide patterns for better predictions'
            })
        
        # Performance recommendations
        perf = insights['system_performance']
        if perf.get('avg_user_feedback') and perf['avg_user_feedback'] < 3.0:
            recommendations.append({
                'component': 'SYSTEM',
                'action': 'review_quality',
                'data': {'avg_feedback': perf['avg_user_feedback']},
                'reason': 'User feedback below target (3.0+)'
            })
        
        if perf.get('selection_rate') and perf['selection_rate'] < 50:
            recommendations.append({
                'component': 'RAG',
                'action': 'improve_relevance',
                'data': {'selection_rate': perf['selection_rate']},
                'reason': 'Low selection rate indicates relevance issues'
            })
        
        return recommendations
    
    def _save_insights(self, insights: Dict):
        """Save insights to database for historical tracking."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO system_insights (timestamp, insight_type, insight_data)
            VALUES (?, ?, ?)
        ''', (insights['timestamp'], 'comprehensive', json.dumps(insights)))
        
        conn.commit()
        conn.close()
    
    def _log_metrics(self, insights: Dict):
        """Log individual metrics for time-series tracking."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        timestamp = insights['timestamp']
        
        # Log various metrics
        metrics = [
            ('trending_topics_count', len(insights['trending_topics']), None),
            ('popular_passages_count', len(insights['popular_passages']), None),
            ('active_users', insights['user_patterns'].get('active_users', 0), None),
        ]
        
        perf = insights['system_performance']
        if perf.get('avg_user_feedback'):
            metrics.append(('avg_user_feedback', perf['avg_user_feedback'], None))
        if perf.get('selection_rate'):
            metrics.append(('selection_rate', perf['selection_rate'], None))
        if perf.get('avg_rag_relevance'):
            metrics.append(('avg_rag_relevance', perf['avg_rag_relevance'], None))
        
        for metric_name, metric_value, metadata in metrics:
            cursor.execute('''
                INSERT INTO analytics_metrics (timestamp, metric_name, metric_value, metadata)
                VALUES (?, ?, ?, ?)
            ''', (timestamp, metric_name, metric_value, json.dumps(metadata) if metadata else None))
        
        conn.commit()
        conn.close()
    
    def _print_insights_summary(self, insights: Dict):
        """Print a human-readable summary of insights."""
        print("\n   📈 INSIGHTS SUMMARY")
        print("   " + "-" * 60)
        
        # Trending topics
        if insights['trending_topics']:
            print(f"   🔥 Trending Topics:")
            for topic in insights['trending_topics'][:3]:
                print(f"      • {topic['topic']} (frequency: {topic['frequency']})")
        
        # Popular passages
        if insights['popular_passages']:
            print(f"   ⭐ Popular Passages:")
            for passage in insights['popular_passages'][:3]:
                print(f"      • {passage['passage_id']} (selected {passage['selection_count']} times)")
        
        # User patterns
        user_patterns = insights['user_patterns']
        if user_patterns:
            print(f"   👥 User Patterns:")
            print(f"      • Active users: {user_patterns.get('active_users', 0)}")
            print(f"      • Peak time: {user_patterns.get('peak_time', 'N/A')}")
            print(f"      • Avg interactions/user: {user_patterns.get('avg_interactions_per_user', 0)}")
        
        # Performance
        perf = insights['system_performance']
        if perf:
            print(f"   📊 Performance:")
            if perf.get('avg_user_feedback'):
                print(f"      • Avg feedback: {perf['avg_user_feedback']}/5.0")
            if perf.get('selection_rate'):
                print(f"      • Selection rate: {perf['selection_rate']}%")
        
        # Recommendations
        if insights['recommendations']:
            print(f"   💡 Recommendations:")
            for rec in insights['recommendations'][:3]:
                print(f"      • [{rec['component']}] {rec['reason']}")
    
    def get_trending_topics(self) -> List[str]:
        """Get current trending topics (for RAG)."""
        if not self.insights_cache or not self.insights_cache.get('trending_topics'):
            # Analyze if needed
            self.analyze_system(time_window_hours=24)
        
        return [t['topic'] for t in self.insights_cache.get('trending_topics', [])]
    
    def get_popular_passages(self) -> Dict[str, float]:
        """Get popular passage boosts (for RAG)."""
        if not self.insights_cache or not self.insights_cache.get('popular_passages'):
            self.analyze_system(time_window_hours=24)
        
        popular = self.insights_cache.get('popular_passages', [])
        return {p['passage_id']: p['popularity_score'] / 100.0 for p in popular}
    
    def get_global_patterns(self) -> Dict:
        """Get system-wide patterns (for ML)."""
        if not self.insights_cache:
            self.analyze_system(time_window_hours=24)
        
        return {
            'trending_topics': self.get_trending_topics(),
            'user_patterns': self.insights_cache.get('user_patterns', {}),
            'successful_patterns': self.insights_cache.get('popular_passages', [])[:5]
        }
    
    def generate_report(self, time_window_hours: int = 168) -> str:
        """
        Generate a comprehensive analytics report.
        
        Args:
            time_window_hours: Time window for report (default: 1 week)
            
        Returns:
            Formatted report string
        """
        insights = self.analyze_system(time_window_hours)
        
        report = f"""
╔════════════════════════════════════════════════════════════════════════════╗
║                    MARCUS AURELIUS AI - ANALYTICS REPORT                   ║
║                    Analysis Period: Last {time_window_hours} hours                         ║
╚════════════════════════════════════════════════════════════════════════════╝

📊 SYSTEM OVERVIEW
{'-' * 78}
• Total Active Users: {insights['user_patterns'].get('active_users', 0)}
• Total Queries: {insights['query_patterns'].get('total_queries', 0)}
• Total Retrievals: {insights['system_performance'].get('total_retrievals', 0)}

🔥 TRENDING TOPICS
{'-' * 78}
"""
        for i, topic in enumerate(insights['trending_topics'][:5], 1):
            report += f"{i}. {topic['topic'].upper()} - {topic['frequency']} mentions (trend score: {topic['trend_score']:.2f})\n"
        
        report += f"""
⭐ MOST EFFECTIVE PASSAGES
{'-' * 78}
"""
        for i, passage in enumerate(insights['popular_passages'][:5], 1):
            avg_fb = f"{passage['avg_feedback']:.1f}/5.0" if passage['avg_feedback'] else "N/A"
            report += f"{i}. {passage['passage_id']} - Selected {passage['selection_count']} times (avg feedback: {avg_fb})\n"
        
        report += f"""
👥 USER BEHAVIOR PATTERNS
{'-' * 78}
• Peak Usage Time: {insights['user_patterns'].get('peak_time', 'N/A')}
• Avg Interactions per User: {insights['user_patterns'].get('avg_interactions_per_user', 0)}
• Emotional Queries: {insights['query_patterns'].get('emotional_queries_pct', 0)}%
• Action-Oriented Queries: {insights['query_patterns'].get('action_queries_pct', 0)}%

📈 PERFORMANCE METRICS
{'-' * 78}
• User Satisfaction: {insights['system_performance'].get('avg_user_feedback', 'N/A')}/5.0
• Selection Rate: {insights['system_performance'].get('selection_rate', 'N/A')}%
• RAG Relevance: {insights['system_performance'].get('avg_rag_relevance', 'N/A')}

💡 RECOMMENDATIONS
{'-' * 78}
"""
        for i, rec in enumerate(insights['recommendations'], 1):
            report += f"{i}. [{rec['component']}] {rec['reason']}\n"
        
        report += f"""
{'═' * 78}
Generated: {insights['timestamp']}
{'═' * 78}
"""
        return report


# Example usage
if __name__ == "__main__":
    print("=" * 80)
    print("ANALYTICS ENGINE - Meta-Cognition (Reflection & Optimization)")
    print("=" * 80)
    print()
    print("This component observes the system and generates insights.")
    print()
    
    # Initialize
    analytics = AnalyticsEngine(db_path="/tmp/marcus-cognitive-ai/data/shared_database.db")
    analytics.initialize()
    
    print("\n" + "=" * 80)
    print("DEMONSTRATION: System Analysis")
    print("=" * 80)
    
    # Run analysis
    insights = analytics.analyze_system(time_window_hours=24)
    
    # Generate report
    print("\n" + "=" * 80)
    print("FULL REPORT")
    print("=" * 80)
    report = analytics.generate_report(time_window_hours=24)
    print(report)

