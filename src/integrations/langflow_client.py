"""
LangFlow client for AI orchestration
Handles communication with LangFlow for multi-agent routing
"""

import requests
import json
import logging
from typing import Dict, Any, Optional
from config.settings import LANGFLOW_API_URL, OPENAI_API_KEY, ANTHROPIC_API_KEY

logger = logging.getLogger(__name__)


class LangFlowClient:
    """Client for LangFlow AI orchestration"""
    
    def __init__(self):
        """Initialize LangFlow client"""
        self.api_url = LANGFLOW_API_URL
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {OPENAI_API_KEY}"  # Use OpenAI key for auth
        }
    
    def ask_marcus(self, prompt: str, model: str = "gpt-4") -> str:
        """Ask Marcus Aurelius AI a question"""
        try:
            # Prepare the request payload
            payload = {
                "input_value": prompt,
                "output_type": "chat",
                "input_type": "chat",
                "tweaks": {
                    "OpenAI-OpenAI": {
                        "model_name": model,
                        "temperature": 0.7,
                        "max_tokens": 1000
                    }
                }
            }
            
            # Make request to LangFlow
            response = requests.post(
                f"{self.api_url}/api/v1/run",
                headers=self.headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get("data", {}).get("output", "I apologize, but I'm having trouble responding right now.")
            else:
                logger.error(f"LangFlow API error: {response.status_code} - {response.text}")
                return "I apologize, but I'm experiencing technical difficulties. Please try again."
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Request error: {e}")
            return "I apologize, but I'm having trouble connecting right now. Please try again."
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            return "I apologize, but something unexpected happened. Please try again."
    
    def generate_practice_plan(self, profile_data: Dict[str, Any]) -> str:
        """Generate a personalized Stoic practice plan"""
        try:
            prompt = f"""
Generate a personalized Stoic practice plan for someone with the following profile:

Life Stage: {profile_data.get('life_stage', 'Not specified')}
Challenges: {', '.join(profile_data.get('life_challenges', []))}
Virtues to Develop: {', '.join(profile_data.get('virtues_to_develop', []))}
Meditation Frequency: {profile_data.get('philosophy_practice', {}).get('meditation_frequency', 'Never')}

Create a practical, actionable plan that includes:
1. Daily practices (morning and evening)
2. Weekly practices
3. Monthly assessments
4. Specific exercises for their challenges

Format as a structured plan with clear sections and actionable steps.
"""
            
            return self.ask_marcus(prompt, model="gpt-4")
            
        except Exception as e:
            logger.error(f"Error generating practice plan: {e}")
            return "I apologize, but I couldn't generate a practice plan right now. Please try again."
    
    def generate_reading_recommendations(self, profile_data: Dict[str, Any]) -> str:
        """Generate personalized reading recommendations"""
        try:
            prompt = f"""
Generate personalized Stoic reading recommendations for someone with the following profile:

Reading Level: {profile_data.get('philosophy_practice', {}).get('reading_practice', 'Haven\'t started')}
Challenges: {', '.join(profile_data.get('life_challenges', []))}
Virtues Focus: {', '.join(profile_data.get('virtues_to_develop', []))}

Create a reading path that includes:
1. Foundation books (start here)
2. Intermediate books
3. Advanced books
4. Specific recommendations for their challenges
5. Reading schedule and strategy

Focus on practical application and gradual progression.
"""
            
            return self.ask_marcus(prompt, model="gpt-4")
            
        except Exception as e:
            logger.error(f"Error generating reading recommendations: {e}")
            return "I apologize, but I couldn't generate reading recommendations right now. Please try again."
    
    def health_check(self) -> bool:
        """Check if LangFlow is accessible"""
        try:
            response = requests.get(f"{self.api_url}/health", timeout=5)
            return response.status_code == 200
        except Exception as e:
            logger.error(f"LangFlow health check failed: {e}")
            return False


class FallbackAI:
    """Fallback AI when LangFlow is not available"""
    
    def __init__(self):
        """Initialize fallback AI"""
        self.openai_available = bool(OPENAI_API_KEY)
        self.anthropic_available = bool(ANTHROPIC_API_KEY)
    
    def ask_marcus(self, prompt: str) -> str:
        """Ask Marcus using fallback method"""
        if self.openai_available:
            return self._ask_openai(prompt)
        elif self.anthropic_available:
            return self._ask_anthropic(prompt)
        else:
            return self._get_fallback_response()
    
    def _ask_openai(self, prompt: str) -> str:
        """Ask OpenAI directly"""
        try:
            import openai
            client = openai.OpenAI(api_key=OPENAI_API_KEY)
            
            response = client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are Marcus Aurelius, providing Stoic wisdom."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1000,
                temperature=0.7
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"OpenAI fallback error: {e}")
            return self._get_fallback_response()
    
    def _ask_anthropic(self, prompt: str) -> str:
        """Ask Anthropic directly"""
        try:
            import anthropic
            client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
            
            response = client.messages.create(
                model="claude-3-sonnet-20240229",
                max_tokens=1000,
                messages=[
                    {"role": "user", "content": f"You are Marcus Aurelius. {prompt}"}
                ]
            )
            
            return response.content[0].text
            
        except Exception as e:
            logger.error(f"Anthropic fallback error: {e}")
            return self._get_fallback_response()
    
    def _get_fallback_response(self) -> str:
        """Get a fallback response when AI is not available"""
        from ai.stoic_prompts import get_random_marcus_quote
        return f"""
I apologize, but I'm experiencing technical difficulties right now. 

However, let me share this wisdom from my Meditations:

"{get_random_marcus_quote()}"

Please try again in a moment, or reflect on this quote while you wait.
"""