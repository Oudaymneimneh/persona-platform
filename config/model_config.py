"""
AI Model Configuration
Centralized configuration for all AI models and services
"""

import os
from typing import Dict, Any, Optional
from dotenv import load_dotenv

from .settings import OPENAI_API_KEY, ANTHROPIC_API_KEY

# Load environment variables
load_dotenv()


class ModelConfig:
    """Configuration for AI models and services"""

    # OpenAI Configuration
    OPENAI_MODELS = {
        "gpt-4": {
            "model_name": "gpt-4",
            "max_tokens": 2048,
            "temperature": 0.7,
            "top_p": 1.0,
            "frequency_penalty": 0.0,
            "presence_penalty": 0.0,
        },
        "gpt-4-turbo": {
            "model_name": "gpt-4-turbo-preview",
            "max_tokens": 4096,
            "temperature": 0.7,
            "top_p": 1.0,
            "frequency_penalty": 0.0,
            "presence_penalty": 0.0,
        },
        "gpt-3.5-turbo": {
            "model_name": "gpt-3.5-turbo",
            "max_tokens": 2048,
            "temperature": 0.7,
            "top_p": 1.0,
            "frequency_penalty": 0.0,
            "presence_penalty": 0.0,
        }
    }

    # Anthropic Configuration
    ANTHROPIC_MODELS = {
        "claude-3-5-sonnet": {
            "model_name": "claude-3-5-sonnet-20241022",
            "max_tokens": 4096,
            "temperature": 0.7,
            "top_p": 1.0,
        },
        "claude-3-opus": {
            "model_name": "claude-3-opus-20240307",
            "max_tokens": 4096,
            "temperature": 0.7,
            "top_p": 1.0,
        },
        "claude-3-sonnet": {
            "model_name": "claude-3-sonnet-20240229",
            "max_tokens": 4096,
            "temperature": 0.7,
            "top_p": 1.0,
        },
        "claude-3-haiku": {
            "model_name": "claude-3-haiku-20240307",
            "max_tokens": 4096,
            "temperature": 0.7,
            "top_p": 1.0,
        }
    }

    # Default configurations
    DEFAULT_OPENAI_CONFIG = OPENAI_MODELS["gpt-4"]
    DEFAULT_ANTHROPIC_CONFIG = ANTHROPIC_MODELS["claude-3-5-sonnet"]

    @classmethod
    def get_openai_config(cls, model: str = "gpt-4") -> Dict[str, Any]:
        """Get OpenAI model configuration"""
        return cls.OPENAI_MODELS.get(model, cls.DEFAULT_OPENAI_CONFIG).copy()

    @classmethod
    def get_anthropic_config(cls, model: str = "claude-3-5-sonnet") -> Dict[str, Any]:
        """Get Anthropic model configuration"""
        return cls.ANTHROPIC_MODELS.get(model, cls.DEFAULT_ANTHROPIC_CONFIG).copy()

    @classmethod
    def get_available_models(cls) -> Dict[str, bool]:
        """Get availability status of all models"""
        return {
            "openai_gpt4": bool(OPENAI_API_KEY),
            "openai_gpt4_turbo": bool(OPENAI_API_KEY),
            "openai_gpt35": bool(OPENAI_API_KEY),
            "anthropic_claude35": bool(ANTHROPIC_API_KEY),
            "anthropic_claude3_opus": bool(ANTHROPIC_API_KEY),
            "anthropic_claude3_sonnet": bool(ANTHROPIC_API_KEY),
            "anthropic_claude3_haiku": bool(ANTHROPIC_API_KEY),
        }

    @classmethod
    def get_intelligent_defaults(cls, query_type: str = "philosophical") -> Dict[str, Any]:
        """
        Get intelligent defaults based on query type

        Args:
            query_type: Type of query (philosophical, practical, analytical, creative)
        """
        defaults = {
            "philosophical": {
                "preferred_provider": "anthropic",
                "model": "claude-3-5-sonnet",
                "temperature": 0.3,  # More deterministic for philosophy
                "max_tokens": 1024,
                "reasoning_focus": True,
            },
            "practical": {
                "preferred_provider": "openai",
                "model": "gpt-4",
                "temperature": 0.7,  # More creative for practical advice
                "max_tokens": 2048,
                "reasoning_focus": False,
            },
            "analytical": {
                "preferred_provider": "openai",
                "model": "gpt-4-turbo",
                "temperature": 0.2,
                "max_tokens": 4096,
                "reasoning_focus": True,
            },
            "creative": {
                "preferred_provider": "anthropic",
                "model": "claude-3-opus",
                "temperature": 0.9,
                "max_tokens": 2048,
                "reasoning_focus": False,
            }
        }

        return defaults.get(query_type, defaults["philosophical"])


# Embedding Configuration
EMBEDDING_CONFIG = {
    "model": "sentence-transformers/all-MiniLM-L6-v2",
    "dimension": 384,
    "device": "cpu",  # Can be changed to "cuda" for GPU acceleration
    "normalize_embeddings": True,
}

# Vector Database Configuration
VECTOR_DB_CONFIG = {
    "provider": "chromadb",
    "collection_name": "marcus_unified_knowledge",
    "similarity_threshold": 0.7,
    "max_context_passages": 5,
    "embedding_batch_size": 100,
}

# Routing Configuration
ROUTING_CONFIG = {
    "philosophical_keywords": [
        "meaning", "purpose", "nature", "virtue", "wisdom",
        "philosophy", "stoic", "ethical", "moral", "soul",
        "what is", "why", "principle", "value", "truth"
    ],
    "practical_keywords": [
        "how do i", "what should i", "how can i", "practical",
        "advice", "deal with", "handle", "manage", "today",
        "work", "daily", "specific", "step by step"
    ],
    "fallback_model": "claude-3-5-sonnet" if ANTHROPIC_API_KEY else "gpt-4"
}

