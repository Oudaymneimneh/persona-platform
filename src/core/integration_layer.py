"""
Integration Layer - Neural Pathways

This connects the three brain components and manages their communication.

Key Responsibilities:
- Coordinate data flow between components
- Implement feedback loops
- Ensure components influence each other appropriately
- Manage the cognitive cycle
"""

from typing import Dict, List, Optional
from datetime import datetime


class IntegrationLayer:
    """
    The neural pathways connecting the three brain components.
    
    This orchestrates how RAG, ML, and Analytics communicate and
    influence each other to create an integrated cognitive system.
    """
    
    def __init__(self, rag_system, ml_model, analytics_engine):
        """
        Initialize the integration layer.
        
        Args:
            rag_system: RAGSystem instance
            ml_model: MLModel instance
            analytics_engine: AnalyticsEngine instance
        """
        self.rag = rag_system
        self.ml = ml_model
        self.analytics = analytics_engine
        
        print("🔗 Integration Layer initialized")
        print("   → Connecting RAG ↔ ML ↔ Analytics")
    
    def process_query(
        self, 
        user_id: str, 
        query: str,
        context: Optional[Dict] = None,
        n_results: int = 3
    ) -> Dict:
        """
        Process a user query through the integrated cognitive system.
        
        This implements the full cognitive cycle:
        1. Analytics logs the query
        2. ML enhances the query based on user profile
        3. RAG retrieves passages (using ML enhancements)
        4. ML ranks passages by user preference
        5. Analytics tracks the results
        
        Args:
            user_id: User identifier
            query: User's query
            context: Additional context
            n_results: Number of results to return
            
        Returns:
            Response with passages and metadata
        """
        print("\n" + "=" * 80)
        print(f"🧠 COGNITIVE PROCESSING: '{query}'")
        print("=" * 80)
        
        # STEP 1: ML Model enhances query
        print("\n[1/5] ML MODEL: Analyzing user and enhancing query...")
        enhancement = self.ml.enhance_query(user_id, query, context)
        
        # STEP 2: RAG retrieves passages (with ML enhancements)
        print("\n[2/5] RAG SYSTEM: Retrieving relevant passages...")
        passages = self.rag.retrieve(
            query=query,
            n_results=n_results * 2,  # Get extra for ML to rank
            user_preferences=enhancement['user_preferences'],
            enhanced_keywords=enhancement['enhanced_keywords']
        )
        
        # STEP 3: ML ranks passages by user preference
        print("\n[3/5] ML MODEL: Ranking passages by user preference...")
        ranked_passages = self.ml.rank_passages(user_id, passages, query)
        final_passages = ranked_passages[:n_results]
        
        # STEP 4: Prepare response
        print("\n[4/5] Preparing response...")
        response = {
            'user_id': user_id,
            'query': query,
            'timestamp': datetime.now().isoformat(),
            'passages': final_passages,
            'enhancement': enhancement,
            'metadata': {
                'total_retrieved': len(passages),
                'total_returned': len(final_passages),
                'ml_confidence': enhancement['confidence'],
                'top_passage_id': final_passages[0]['id'] if final_passages else None,
                'top_score': final_passages[0].get('final_score', final_passages[0]['relevance_score']) if final_passages else None
            }
        }
        
        # STEP 5: Analytics tracks everything
        print("\n[5/5] ANALYTICS: Logging interaction...")
        # Note: Full interaction will be recorded when user provides feedback
        
        print("\n" + "=" * 80)
        print(f"✓ RESPONSE READY: {len(final_passages)} passages")
        print("=" * 80)
        
        return response
    
    def record_feedback(
        self,
        user_id: str,
        query: str,
        passages: List[Dict],
        selected_passage_id: Optional[str] = None,
        feedback_score: Optional[float] = None,
        context: Optional[Dict] = None
    ):
        """
        Record user feedback and update all components.
        
        This implements the learning feedback loop:
        1. ML learns from user's selection/feedback
        2. Analytics tracks the interaction
        3. Both update their internal models
        
        Args:
            user_id: User identifier
            query: Original query
            passages: Passages that were shown
            selected_passage_id: Which passage user selected
            feedback_score: Explicit feedback (1-5, thumbs up/down, etc.)
            context: Additional context
        """
        print("\n" + "=" * 80)
        print("📝 RECORDING FEEDBACK & LEARNING")
        print("=" * 80)
        
        # Find selected passage
        selected_passage = None
        if selected_passage_id:
            selected_passage = next(
                (p for p in passages if p['id'] == selected_passage_id),
                None
            )
        
        # ML Model learns from interaction
        print("\n[1/2] ML MODEL: Updating user profile...")
        self.ml.record_interaction(
            user_id=user_id,
            query=query,
            passages=passages,
            selected_passage=selected_passage,
            feedback_score=feedback_score,
            context=context
        )
        
        print("\n[2/2] ANALYTICS: Tracking interaction...")
        # Analytics will capture this in its next analysis cycle
        
        print("\n✓ Feedback recorded - System learned from this interaction")
        print("=" * 80)
    
    def synchronize_components(self):
        """
        Synchronize all components with latest insights.
        
        This implements the feedback loops between components:
        - Analytics → RAG: Trending topics and popular passages
        - Analytics → ML: System-wide patterns
        - ML ← → RAG: Implicit through query processing
        
        Call this periodically (e.g., every hour, every 100 interactions)
        """
        print("\n" + "=" * 80)
        print("🔄 SYNCHRONIZING COMPONENTS (Feedback Loops)")
        print("=" * 80)
        
        # Analytics generates insights
        print("\n[1/3] ANALYTICS: Analyzing system patterns...")
        insights = self.analytics.analyze_system(time_window_hours=24)
        
        # Analytics → RAG: Send trending topics and popular passages
        print("\n[2/3] ANALYTICS → RAG: Sending trending topics and boosts...")
        trending_topics = self.analytics.get_trending_topics()
        popular_passages = self.analytics.get_popular_passages()
        
        self.rag.update_trending_topics(
            topics=trending_topics,
            passage_boosts=popular_passages
        )
        
        # Analytics → ML: Send global patterns
        print("\n[3/3] ANALYTICS → ML: Sending system-wide patterns...")
        global_patterns = self.analytics.get_global_patterns()
        self.ml.receive_global_patterns(global_patterns)
        
        print("\n✓ Components synchronized - Feedback loops active")
        print("=" * 80)
        
        return insights
    
    def get_system_status(self) -> Dict:
        """
        Get comprehensive status of all components.
        
        Useful for monitoring and debugging.
        """
        return {
            'rag': self.rag.get_stats(),
            'ml': self.ml.get_stats(),
            'last_sync': self.analytics.last_analysis.isoformat() if self.analytics.last_analysis else None,
            'has_insights': bool(self.analytics.insights_cache)
        }
    
    def generate_system_report(self) -> str:
        """
        Generate a comprehensive report of the entire cognitive system.
        """
        return self.analytics.generate_report(time_window_hours=168)


# Example usage demonstrating the cognitive cycle
if __name__ == "__main__":
    print("=" * 80)
    print("INTEGRATION LAYER - Neural Pathways")
    print("=" * 80)
    print()
    print("This demonstrates how the three components work together.")
    print()
    
    # Import components
    import sys
    import os
    sys.path.append(os.path.dirname(__file__))
    
    from rag_system import RAGSystem
    from ml_model import MLModel
    from analytics_engine import AnalyticsEngine
    
    # Initialize components
    print("Initializing components...")
    rag = RAGSystem(
        data_path="/tmp/marcus-cognitive-ai/data/marcus_aurelius_texts.json",
        db_path="/tmp/marcus-cognitive-ai/data/shared_database.db"
    )
    rag.initialize()
    
    ml = MLModel(db_path="/tmp/marcus-cognitive-ai/data/shared_database.db")
    ml.initialize()
    
    analytics = AnalyticsEngine(db_path="/tmp/marcus-cognitive-ai/data/shared_database.db")
    analytics.initialize()
    
    # Create integration layer
    integration = IntegrationLayer(rag, ml, analytics)
    
    print("\n" + "=" * 80)
    print("DEMONSTRATION: Cognitive Processing Cycle")
    print("=" * 80)
    
    # Simulate user interaction 1
    user_id = "demo_user"
    
    response1 = integration.process_query(
        user_id=user_id,
        query="I'm feeling stressed about work"
    )
    
    print(f"\n📄 Response:")
    for i, passage in enumerate(response1['passages'], 1):
        print(f"\n{i}. {passage['text'][:100]}...")
        print(f"   Score: {passage.get('final_score', passage['relevance_score']):.3f}")
    
    # Record feedback
    integration.record_feedback(
        user_id=user_id,
        query=response1['query'],
        passages=response1['passages'],
        selected_passage_id=response1['passages'][0]['id'],
        feedback_score=5.0
    )
    
    # Simulate more interactions
    print("\n" + "=" * 80)
    print("Simulating more interactions to build user profile...")
    print("=" * 80)
    
    queries = [
        "dealing with difficult people",
        "how to stay focused",
        "managing anger"
    ]
    
    for query in queries:
        response = integration.process_query(user_id=user_id, query=query)
        integration.record_feedback(
            user_id=user_id,
            query=query,
            passages=response['passages'],
            selected_passage_id=response['passages'][0]['id'],
            feedback_score=4.0
        )
    
    # Synchronize components
    print("\n" + "=" * 80)
    print("After several interactions, synchronizing components...")
    print("=" * 80)
    
    integration.synchronize_components()
    
    # Now query again - should be more personalized
    print("\n" + "=" * 80)
    print("DEMONSTRATION: System Has Learned")
    print("=" * 80)
    
    response_learned = integration.process_query(
        user_id=user_id,
        query="I'm stressed"
    )
    
    print(f"\n📄 Personalized Response (after learning):")
    for i, passage in enumerate(response_learned['passages'], 1):
        print(f"\n{i}. {passage['text'][:100]}...")
        score = passage.get('final_score', passage['relevance_score'])
        print(f"   Score: {score:.3f}")
    
    # Show system status
    print("\n" + "=" * 80)
    print("SYSTEM STATUS")
    print("=" * 80)
    status = integration.get_system_status()
    print(json.dumps(status, indent=2))

