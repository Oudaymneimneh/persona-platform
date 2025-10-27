"""
Multi-agent routing logic for Marcus Aurelius AI.
Intelligently routes queries to the best specialized agent.
"""

import streamlit as st
import logging
from enum import Enum
from typing import Dict, Any, Optional, List
from langflow_client import LangFlowClient, LangFlowException
from config.settings import settings

logger = logging.getLogger(__name__)

class AgentType(Enum):
    """Available agent types for routing."""
    GENERAL_QA = "GENERAL_QA"
    CALCULATOR = "CALCULATOR"
    RAG_SEARCH = "RAG_SEARCH"
    WEB_SEARCH = "WEB_SEARCH"
    NUTRITION = "NUTRITION"

class AgentRouter:
    """Routes queries to appropriate specialized agents."""
    
    def __init__(self, langflow_client: Optional[LangFlowClient] = None):
        """Initialize agent router."""
        self.client = langflow_client or LangFlowClient()
        self.routing_flow_id = settings.ROUTING_FLOW_ID
        
        # Fallback routing patterns if LangFlow routing is not available
        self.fallback_patterns = {
            AgentType.CALCULATOR: [
                "calculate", "compute", "math", "equation", "formula",
                "plus", "minus", "times", "divided", "percentage",
                "calories", "protein", "carbs", "nutrition math"
            ],
            AgentType.RAG_SEARCH: [
                "my notes", "remember", "recall", "what did i write",
                "search my", "find in my", "personal", "my profile"
            ],
            AgentType.NUTRITION: [
                "nutrition", "diet", "calories", "protein", "carbs",
                "meal plan", "food", "eating", "weight loss", "muscle gain"
            ],
            AgentType.WEB_SEARCH: [
                "current", "today", "news", "weather", "stock price",
                "latest", "recent", "what's happening", "now"
            ]
        }
    
    def route_query(
        self, 
        query: str, 
        context: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Route query to appropriate agent and return response.
        
        Args:
            query: User's question
            context: Additional context (profile, notes, etc.)
            
        Returns:
            Agent response
        """
        context = context or {}
        
        try:
            # Try LangFlow routing first
            if self.routing_flow_id and self.client.health_check():
                return self._route_with_langflow(query, context)
            else:
                # Fallback to pattern-based routing
                return self._route_with_patterns(query, context)
                
        except Exception as e:
            logger.error(f"Routing failed: {e}")
            # Ultimate fallback to general Q&A
            return self._fallback_to_general_qa(query, context)
    
    def _route_with_langflow(
        self, 
        query: str, 
        context: Dict[str, Any]
    ) -> str:
        """Route using LangFlow routing flow."""
        try:
            routing_result = self.client.run_flow(
                self.routing_flow_id,
                inputs={"question": query, "context": context}
            )
            
            agent_type_str = routing_result.get("agent_type", "GENERAL_QA")
            
            # Map string to enum
            try:
                agent_type = AgentType(agent_type_str)
            except ValueError:
                logger.warning(f"Unknown agent type: {agent_type_str}, defaulting to GENERAL_QA")
                agent_type = AgentType.GENERAL_QA
            
            # Execute the selected agent's flow
            return self._execute_agent(agent_type, query, context)
            
        except LangFlowException as e:
            logger.error(f"LangFlow routing failed: {e}")
            return self._route_with_patterns(query, context)
    
    def _route_with_patterns(
        self, 
        query: str, 
        context: Dict[str, Any]
    ) -> str:
        """Route using pattern matching fallback."""
        query_lower = query.lower()
        
        # Check patterns for each agent type
        for agent_type, patterns in self.fallback_patterns.items():
            if any(pattern in query_lower for pattern in patterns):
                return self._execute_agent(agent_type, query, context)
        
        # Default to general Q&A
        return self._execute_agent(AgentType.GENERAL_QA, query, context)
    
    def _execute_agent(
        self, 
        agent_type: AgentType, 
        query: str, 
        context: Dict[str, Any]
    ) -> str:
        """Execute the specified agent."""
        try:
            if agent_type == AgentType.GENERAL_QA:
                return self._execute_general_qa(query, context)
            elif agent_type == AgentType.CALCULATOR:
                return self._execute_calculator(query, context)
            elif agent_type == AgentType.RAG_SEARCH:
                return self._execute_rag_search(query, context)
            elif agent_type == AgentType.NUTRITION:
                return self._execute_nutrition(query, context)
            elif agent_type == AgentType.WEB_SEARCH:
                return self._execute_web_search(query, context)
            else:
                return self._execute_general_qa(query, context)
                
        except Exception as e:
            logger.error(f"Agent {agent_type} execution failed: {e}")
            return self._fallback_to_general_qa(query, context)
    
    def _execute_general_qa(self, query: str, context: Dict[str, Any]) -> str:
        """Execute general Q&A agent."""
        try:
            if settings.GENERAL_QA_FLOW_ID and self.client.health_check():
                result = self.client.run_flow(
                    settings.GENERAL_QA_FLOW_ID,
                    inputs={"question": query, "context": context}
                )
                return result.get("text", "No response generated")
            else:
                # Fallback to direct Marcus AI
                return self._fallback_to_marcus_ai(query, context)
        except Exception as e:
            logger.error(f"General Q&A failed: {e}")
            return self._fallback_to_marcus_ai(query, context)
    
    def _execute_calculator(self, query: str, context: Dict[str, Any]) -> str:
        """Execute calculator agent."""
        try:
            if settings.CALCULATOR_FLOW_ID and self.client.health_check():
                result = self.client.run_flow(
                    settings.CALCULATOR_FLOW_ID,
                    inputs={"question": query, "context": context}
                )
                return result.get("text", "Calculation failed")
            else:
                # Simple fallback calculation
                return self._simple_calculation_fallback(query)
        except Exception as e:
            logger.error(f"Calculator failed: {e}")
            return f"Calculation error: {str(e)}"
    
    def _execute_rag_search(self, query: str, context: Dict[str, Any]) -> str:
        """Execute RAG search agent."""
        try:
            if settings.RAG_SEARCH_FLOW_ID and self.client.health_check():
                result = self.client.run_flow(
                    settings.RAG_SEARCH_FLOW_ID,
                    inputs={"question": query, "context": context}
                )
                return result.get("text", "No relevant information found")
            else:
                # Fallback to local RAG search
                return self._local_rag_search(query, context)
        except Exception as e:
            logger.error(f"RAG search failed: {e}")
            return f"Search error: {str(e)}"
    
    def _execute_nutrition(self, query: str, context: Dict[str, Any]) -> str:
        """Execute nutrition agent."""
        try:
            if settings.NUTRITION_FLOW_ID and self.client.health_check():
                result = self.client.run_flow(
                    settings.NUTRITION_FLOW_ID,
                    inputs={"question": query, "context": context}
                )
                return result.get("text", "Nutrition calculation failed")
            else:
                # Fallback nutrition calculation
                return self._fallback_nutrition_calculation(context)
        except Exception as e:
            logger.error(f"Nutrition calculation failed: {e}")
            return f"Nutrition calculation error: {str(e)}"
    
    def _execute_web_search(self, query: str, context: Dict[str, Any]) -> str:
        """Execute web search agent."""
        # For now, return a message that web search is not available
        return "Web search functionality is not yet implemented. Please ask me about philosophy, wisdom, or your personal notes instead."
    
    def _fallback_to_general_qa(self, query: str, context: Dict[str, Any]) -> str:
        """Ultimate fallback to general Q&A."""
        return self._fallback_to_marcus_ai(query, context)
    
    def _fallback_to_marcus_ai(self, query: str, context: Dict[str, Any]) -> str:
        """Fallback to direct Marcus AI integration."""
        try:
            # Import here to avoid circular imports
            from core import UnifiedReasoningEngine
            
            # Initialize Marcus AI engine
            if "marcus_engine" not in st.session_state:
                st.session_state.marcus_engine = UnifiedReasoningEngine()
            
            engine = st.session_state.marcus_engine
            
            # Add context to query if available
            enhanced_query = query
            if context.get("profile"):
                profile = context["profile"]
                enhanced_query = f"User profile: {profile.get('name', 'User')}, age {profile.get('age', 'unknown')}. Question: {query}"
            
            result = engine.ask(enhanced_query, model="auto")
            return result["response"]
            
        except Exception as e:
            logger.error(f"Marcus AI fallback failed: {e}")
            return f"I apologize, but I'm experiencing technical difficulties. Please try again later. Error: {str(e)}"
    
    def _simple_calculation_fallback(self, query: str) -> str:
        """Simple calculation fallback without LangFlow."""
        # Basic math operations
        import re
        
        # Look for basic math patterns
        patterns = [
            (r'(\d+)\s*\+\s*(\d+)', lambda m: str(int(m.group(1)) + int(m.group(2)))),
            (r'(\d+)\s*-\s*(\d+)', lambda m: str(int(m.group(1)) - int(m.group(2)))),
            (r'(\d+)\s*\*\s*(\d+)', lambda m: str(int(m.group(1)) * int(m.group(2)))),
            (r'(\d+)\s*/\s*(\d+)', lambda m: str(int(m.group(1)) / int(m.group(2)))),
        ]
        
        for pattern, func in patterns:
            match = re.search(pattern, query)
            if match:
                try:
                    result = func(match)
                    return f"The answer is: {result}"
                except:
                    continue
        
        return "I can help with basic math. Try asking something like 'What is 5 + 3?' or 'Calculate 10 * 4'"
    
    def _local_rag_search(self, query: str, context: Dict[str, Any]) -> str:
        """Local RAG search fallback."""
        # Search through user's notes
        notes = context.get("notes", [])
        if not notes:
            return "You don't have any notes yet. Create some notes first, then I can search through them."
        
        # Simple text matching
        query_lower = query.lower()
        relevant_notes = []
        
        for note in notes:
            if query_lower in note.get("text", "").lower():
                relevant_notes.append(note["text"])
        
        if relevant_notes:
            return f"Found {len(relevant_notes)} relevant notes:\n\n" + "\n\n".join(relevant_notes[:3])
        else:
            return "I couldn't find any notes matching your query. Try different keywords or create more notes."
    
    def _fallback_nutrition_calculation(self, context: Dict[str, Any]) -> str:
        """Fallback nutrition calculation."""
        profile = context.get("profile", {})
        
        if not profile:
            return "Please complete your profile first to get personalized nutrition recommendations."
        
        # Basic calculations
        weight = profile.get("weight", 70)  # kg
        height = profile.get("height", 170)  # cm
        age = profile.get("age", 30)
        activity = profile.get("activity_level", "Moderately Active")
        
        # Basic BMR calculation (Mifflin-St Jeor Equation)
        if profile.get("gender") == "Male":
            bmr = 10 * weight + 6.25 * height - 5 * age + 5
        else:
            bmr = 10 * weight + 6.25 * height - 5 * age - 161
        
        # Activity multipliers
        activity_multipliers = {
            "Sedentary": 1.2,
            "Lightly Active": 1.375,
            "Moderately Active": 1.55,
            "Very Active": 1.725
        }
        
        multiplier = activity_multipliers.get(activity, 1.55)
        daily_calories = int(bmr * multiplier)
        
        # Protein calculation (1.6-2.2g per kg for active individuals)
        protein_grams = int(weight * 1.8)
        
        return f"""Based on your profile:

**Daily Calorie Target:** {daily_calories} calories
**Protein Target:** {protein_grams}g per day
**Carbohydrates:** {int(daily_calories * 0.45 / 4)}g per day
**Fats:** {int(daily_calories * 0.25 / 9)}g per day

*Note: These are basic calculations. For personalized meal plans, consult a nutritionist.*"""

# Global router instance
@st.cache_resource
def get_agent_router() -> AgentRouter:
    """Get cached agent router instance."""
    return AgentRouter()


