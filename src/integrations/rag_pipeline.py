"""
RAG Pipeline for Marcus Aurelius AI
Handles retrieval-augmented generation with user reflections
"""

from typing import List, Dict, Any, Optional
import logging
from database.reflections_db import ReflectionsDB
from stoic_prompts import build_marcus_prompt
from langflow_client import LangFlowClient, FallbackAI

logger = logging.getLogger(__name__)


class RAGPipeline:
    """RAG pipeline for personalized Stoic wisdom"""
    
    def __init__(self, reflections_db: Optional[ReflectionsDB] = None, langflow_client: Optional[LangFlowClient] = None):
        """Initialize RAG pipeline"""
        self.reflections_db = reflections_db or ReflectionsDB()
        self.langflow_client = langflow_client or LangFlowClient()
        self.fallback_ai = FallbackAI()
    
    def ask_marcus_with_rag(self, question: str, profile: Dict[str, Any]) -> str:
        """Ask Marcus with RAG context from user reflections"""
        try:
            # Get relevant reflections using vector search
            relevant_reflections = self.reflections_db.get_reflections_for_rag(
                profile_id=profile.get("_id", ""),
                query_text=question,
                limit=5
            )
            
            # Build contextualized prompt
            prompt = build_marcus_prompt(question, profile, relevant_reflections)
            
            # Get response from AI
            if self.langflow_client.health_check():
                response = self.langflow_client.ask_marcus(prompt)
            else:
                logger.warning("LangFlow not available, using fallback AI")
                response = self.fallback_ai.ask_marcus(prompt)
            
            return response
            
        except Exception as e:
            logger.error(f"Error in RAG pipeline: {e}")
            return self._get_error_response()
    
    def generate_practice_plan_with_context(self, profile: Dict[str, Any]) -> str:
        """Generate practice plan with user context"""
        try:
            # Get user's recent reflections for context
            recent_reflections = self.reflections_db.get_user_reflections(
                profile_id=profile.get("_id", ""),
                limit=10
            )
            
            # Add reflection context to profile data
            enhanced_profile = profile.copy()
            if recent_reflections:
                reflection_summary = "Recent reflections: " + "; ".join([
                    r.text[:100] + "..." if len(r.text) > 100 else r.text 
                    for r in recent_reflections[:3]
                ])
                enhanced_profile["reflection_context"] = reflection_summary
            
            # Generate practice plan
            if self.langflow_client.health_check():
                return self.langflow_client.generate_practice_plan(enhanced_profile)
            else:
                # Use local generation as fallback
                from ai.stoic_prompts import generate_stoic_practice_plan
                return generate_stoic_practice_plan(
                    profile.get("life_stage", ""),
                    profile.get("life_challenges", []),
                    profile.get("virtues_to_develop", []),
                    profile.get("philosophy_practice", {}).get("meditation_frequency", "Never")
                )
                
        except Exception as e:
            logger.error(f"Error generating practice plan: {e}")
            return "I apologize, but I couldn't generate a practice plan right now. Please try again."
    
    def generate_reading_recommendations_with_context(self, profile: Dict[str, Any]) -> str:
        """Generate reading recommendations with user context"""
        try:
            # Get user's reflection categories for context
            reflection_stats = self.reflections_db.get_reflection_stats(profile.get("_id", ""))
            
            # Add reflection context to profile data
            enhanced_profile = profile.copy()
            if reflection_stats["categories"]:
                enhanced_profile["reflection_categories"] = reflection_stats["categories"]
            
            # Generate reading recommendations
            if self.langflow_client.health_check():
                return self.langflow_client.generate_reading_recommendations(enhanced_profile)
            else:
                # Use local generation as fallback
                from ai.stoic_prompts import generate_reading_recommendations
                return generate_reading_recommendations(
                    profile.get("life_challenges", []),
                    profile.get("virtues_to_develop", []),
                    profile.get("philosophy_practice", {}).get("reading_practice", "Haven't started")
                )
                
        except Exception as e:
            logger.error(f"Error generating reading recommendations: {e}")
            return "I apologize, but I couldn't generate reading recommendations right now. Please try again."
    
    def get_contextual_wisdom(self, profile: Dict[str, Any], context_type: str = "daily") -> str:
        """Get contextual wisdom based on user profile and reflections"""
        try:
            # Get relevant reflections based on context type
            if context_type == "daily":
                query = "daily reflection morning wisdom"
            elif context_type == "challenge":
                query = " ".join(profile.get("life_challenges", [])[:2])
            elif context_type == "virtue":
                query = " ".join(profile.get("virtues_to_develop", [])[:2])
            else:
                query = "general wisdom guidance"
            
            relevant_reflections = self.reflections_db.get_reflections_for_rag(
                profile_id=profile.get("_id", ""),
                query_text=query,
                limit=3
            )
            
            # Build contextual prompt
            context_prompt = f"""
Provide {context_type} wisdom for someone with this profile:

Name: {profile.get('name', 'Friend')}
Life Stage: {profile.get('life_stage', 'Not specified')}
Current Challenges: {', '.join(profile.get('life_challenges', []))}
Virtues Working On: {', '.join(profile.get('virtues_to_develop', []))}

Recent Reflections:
{'; '.join([r['text'][:100] + '...' if len(r['text']) > 100 else r['text'] for r in relevant_reflections]) if relevant_reflections else 'No recent reflections'}

Provide a brief, inspiring piece of wisdom (2-3 sentences) that addresses their current situation.
"""
            
            # Get response
            if self.langflow_client.health_check():
                response = self.langflow_client.ask_marcus(context_prompt)
            else:
                response = self.fallback_ai.ask_marcus(context_prompt)
            
            return response
            
        except Exception as e:
            logger.error(f"Error getting contextual wisdom: {e}")
            return self._get_error_response()
    
    def _get_error_response(self) -> str:
        """Get error response when RAG fails"""
        from ai.stoic_prompts import get_random_marcus_quote
        return f"""
I apologize, but I'm experiencing some technical difficulties right now. 

However, let me share this timeless wisdom:

"{get_random_marcus_quote()}"

Please try again in a moment, or take this opportunity to reflect on the quote above.
"""
    
    def health_check(self) -> bool:
        """Check if RAG pipeline is healthy"""
        try:
            # Check if reflections DB is accessible
            db_healthy = self.reflections_db.astra_client.health_check()
            
            # Check if AI client is accessible
            ai_healthy = self.langflow_client.health_check()
            
            return db_healthy and (ai_healthy or self.fallback_ai.openai_available or self.fallback_ai.anthropic_available)
            
        except Exception as e:
            logger.error(f"RAG pipeline health check failed: {e}")
            return False