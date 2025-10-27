"""
Application Settings and Configuration
Centralized configuration management for Marcus AI
"""

import os
from pathlib import Path
from typing import Dict, Any, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Base paths
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
LOGS_DIR = PROJECT_ROOT / "logs"
MODELS_DIR = PROJECT_ROOT / "models"

# Create directories if they don't exist
for dir_path in [DATA_DIR, LOGS_DIR, MODELS_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)

# Database Configuration

# PostgreSQL (Primary Database)
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://marcus:marcus_dev_2025@localhost:5432/marcus_ai"
)
USE_POSTGRESQL = os.getenv("USE_POSTGRESQL", "true").lower() == "true"

# Astra DB (Legacy - kept for backward compatibility)
ASTRA_DB_TOKEN = os.getenv("ASTRA_DB_TOKEN")
ASTRA_DB_API_ENDPOINT = os.getenv("ASTRA_DB_API_ENDPOINT")
ASTRA_DB_NAMESPACE = os.getenv("ASTRA_DB_NAMESPACE", "marcus_ai")

# AI Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
LANGFLOW_API_URL = os.getenv("LANGFLOW_API_URL", "http://localhost:7860")

# Application Settings
APP_NAME = "Marcus Aurelius AI"
APP_VERSION = "1.0.0"
DEBUG = os.getenv("DEBUG", "False").lower() == "true"
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO" if not DEBUG else "DEBUG")

# Vector Database Settings
VECTOR_DIMENSION = 384  # For sentence-transformers/all-MiniLM-L6-v2
COLLECTION_NAME_PROFILES = "philosophical_profiles"
COLLECTION_NAME_REFLECTIONS = "personal_reflections"
COLLECTION_NAME_KNOWLEDGE = "marcus_unified_knowledge"

# RAG Settings
MAX_CONTEXT_PASSAGES = int(os.getenv("MAX_CONTEXT_PASSAGES", "5"))
SIMILARITY_THRESHOLD = float(os.getenv("SIMILARITY_THRESHOLD", "0.7"))
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")

# AI Model Settings
DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "auto")  # auto, claude, gpt-4
TEMPERATURE_DEFAULT = float(os.getenv("TEMPERATURE_DEFAULT", "0.3"))
MAX_TOKENS_DEFAULT = int(os.getenv("MAX_TOKENS_DEFAULT", "1024"))

# Performance Settings
CACHE_ENABLED = os.getenv("CACHE_ENABLED", "true").lower() == "true"
CACHE_TTL_SECONDS = int(os.getenv("CACHE_TTL_SECONDS", "3600"))  # 1 hour
MAX_CONCURRENT_REQUESTS = int(os.getenv("MAX_CONCURRENT_REQUESTS", "10"))

# UI Settings
MAX_REFLECTIONS_DISPLAY = int(os.getenv("MAX_REFLECTIONS_DISPLAY", "10"))
CHAT_HISTORY_LIMIT = int(os.getenv("CHAT_HISTORY_LIMIT", "50"))
DASHBOARD_REFRESH_INTERVAL = int(os.getenv("DASHBOARD_REFRESH_INTERVAL", "30"))

# File Paths
CHARACTER_YAML_PATH = str(PROJECT_ROOT / "characters" / "marcus_aurelius.yaml")
KNOWLEDGE_BASE_PATH = str(DATA_DIR / "final" / "semantic_chunks.json")
CHROMA_DB_PATH = str(DATA_DIR / "chroma_db")
EVENTS_DB_PATH = str(DATA_DIR / "production" / "events.db")
ANALYTICS_DB_PATH = str(DATA_DIR / "production" / "analytics")

# Feature Flags
ENABLE_ANALYTICS = os.getenv("ENABLE_ANALYTICS", "true").lower() == "true"
ENABLE_PERSONALIZATION = os.getenv("ENABLE_PERSONALIZATION", "true").lower() == "true"
ENABLE_TRENDING_TOPICS = os.getenv("ENABLE_TRENDING_TOPICS", "true").lower() == "true"
ENABLE_MODEL_ROUTING = os.getenv("ENABLE_MODEL_ROUTING", "true").lower() == "true"

# Default values for new users
DEFAULT_PROFILE = {
    "name": "",
    "life_stage": "",
    "life_situation": "",
    "primary_focus": [],
    "virtues_to_develop": [],
    "life_challenges": [],
    "philosophy_practice": {
        "meditation_frequency": "Never (want to start)",
        "journaling_habit": "Want to start",
        "reflection_time": "Flexible",
        "reading_practice": "Haven't started"
    },
    "wisdom_preference": "Mix of all approaches"
}

# Environment detection
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
IS_PRODUCTION = ENVIRONMENT.lower() == "production"
IS_DEVELOPMENT = ENVIRONMENT.lower() in ["development", "dev"]
IS_TESTING = ENVIRONMENT.lower() == "testing"

# API Configuration
API_HOST = os.getenv("API_HOST", "localhost")
API_PORT = int(os.getenv("API_PORT", "8000"))
API_TIMEOUT = int(os.getenv("API_TIMEOUT", "30"))

# Security Settings
RATE_LIMIT_PER_MINUTE = int(os.getenv("RATE_LIMIT_PER_MINUTE", "60"))
ENABLE_CORS = os.getenv("ENABLE_CORS", "false").lower() == "true"
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "*").split(",")

# Backup Configuration
BACKUP_ENABLED = os.getenv("BACKUP_ENABLED", "true").lower() == "true"
BACKUP_INTERVAL_HOURS = int(os.getenv("BACKUP_INTERVAL_HOURS", "24"))
BACKUP_RETENTION_DAYS = int(os.getenv("BACKUP_RETENTION_DAYS", "30"))

# Health Check Configuration
HEALTH_CHECK_INTERVAL = int(os.getenv("HEALTH_CHECK_INTERVAL", "60"))
HEALTH_CHECK_TIMEOUT = int(os.getenv("HEALTH_CHECK_TIMEOUT", "10"))


def get_database_url() -> Optional[str]:
    """Get database URL if configured"""
    if ASTRA_DB_TOKEN and ASTRA_DB_API_ENDPOINT:
        return ASTRA_DB_API_ENDPOINT
    return None


def is_database_configured() -> bool:
    """Check if database is properly configured"""
    if USE_POSTGRESQL:
        return bool(DATABASE_URL)
    return bool(ASTRA_DB_TOKEN and ASTRA_DB_API_ENDPOINT)


def is_ai_configured() -> bool:
    """Check if at least one AI service is configured"""
    return bool(OPENAI_API_KEY or ANTHROPIC_API_KEY)


def get_config_summary() -> Dict[str, Any]:
    """Get a summary of current configuration"""
    return {
        "app": {
            "name": APP_NAME,
            "version": APP_VERSION,
            "environment": ENVIRONMENT,
            "debug": DEBUG,
        },
        "database": {
            "type": "PostgreSQL" if USE_POSTGRESQL else "Astra DB",
            "configured": is_database_configured(),
            "url": DATABASE_URL if USE_POSTGRESQL else None,
            "namespace": ASTRA_DB_NAMESPACE if not USE_POSTGRESQL else None,
        },
        "ai": {
            "configured": is_ai_configured(),
            "openai": bool(OPENAI_API_KEY),
            "anthropic": bool(ANTHROPIC_API_KEY),
            "langflow": bool(LANGFLOW_API_URL),
        },
        "features": {
            "analytics": ENABLE_ANALYTICS,
            "personalization": ENABLE_PERSONALIZATION,
            "trending_topics": ENABLE_TRENDING_TOPICS,
            "model_routing": ENABLE_MODEL_ROUTING,
        },
        "paths": {
            "data": str(DATA_DIR),
            "logs": str(LOGS_DIR),
            "chroma_db": CHROMA_DB_PATH,
        }
    }