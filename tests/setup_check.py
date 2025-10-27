#!/usr/bin/env python3
"""
Setup Check Script for Marcus Aurelius AI
Tests all components and provides setup guidance
"""

import os
import sys
from pathlib import Path

def check_environment():
    """Check environment variables"""
    print("🔍 Checking Environment Variables...")
    
    from dotenv import load_dotenv
    load_dotenv()
    
    checks = {
        "ASTRA_DB_TOKEN": os.getenv("ASTRA_DB_TOKEN"),
        "ASTRA_DB_API_ENDPOINT": os.getenv("ASTRA_DB_API_ENDPOINT"),
        "OPENAI_API_KEY": os.getenv("OPENAI_API_KEY"),
        "ANTHROPIC_API_KEY": os.getenv("ANTHROPIC_API_KEY"),
    }
    
    all_good = True
    for key, value in checks.items():
        if value and value != f"your_{key.lower()}_here":
            print(f"✅ {key}: Configured")
        else:
            print(f"❌ {key}: Not configured")
            all_good = False
    
    return all_good

def check_database():
    """Check database connection"""
    print("\n🗄️ Checking Database Connection...")
    
    try:
        from database.astra_client import AstraDBClient
        
        # Check if credentials are set
        if not os.getenv("ASTRA_DB_TOKEN") or os.getenv("ASTRA_DB_TOKEN") == "your_astra_db_token_here":
            print("❌ Astra DB not configured - skipping connection test")
            return False
        
        client = AstraDBClient()
        
        if client.health_check():
            print("✅ Astra DB connection successful")
            stats = client.get_collection_stats()
            print(f"   Collections: {stats}")
            return True
        else:
            print("❌ Astra DB connection failed")
            return False
            
    except Exception as e:
        print(f"❌ Database error: {e}")
        return False

def check_ai_services():
    """Check AI services"""
    print("\n🤖 Checking AI Services...")
    
    try:
        from ai.langflow_client import FallbackAI
        from ai.rag_pipeline import RAGPipeline
        
        # Check fallback AI
        fallback = FallbackAI()
        openai_available = fallback.openai_available
        anthropic_available = fallback.anthropic_available
        
        if openai_available:
            print("✅ OpenAI API: Available")
        else:
            print("❌ OpenAI API: Not configured")
        
        if anthropic_available:
            print("✅ Anthropic API: Available")
        else:
            print("⚠️ Anthropic API: Not configured (optional)")
        
        # Check RAG pipeline
        rag = RAGPipeline()
        print("✅ RAG Pipeline: Initialized")
        
        return openai_available or anthropic_available
        
    except Exception as e:
        print(f"❌ AI services error: {e}")
        return False

def check_application():
    """Check application components"""
    print("\n🏛️ Checking Application Components...")
    
    try:
        # Test imports
        from models.profile import Profile, PhilosophyPractice
        from models.reflection import Reflection
        print("✅ Data Models: OK")
        
        from components.profile_form import ProfileForm
        from components.reflections_manager import ReflectionsManager
        from components.wisdom_chat import WisdomChat
        print("✅ UI Components: OK")
        
        from pages.profile import show as show_profile
        from pages.reflections import show as show_reflections
        from pages.ask_marcus import show as show_ask_marcus
        print("✅ Pages: OK")
        
        # Test data creation
        profile = Profile(
            name="Test User",
            life_stage="Early Career",
            life_situation="Testing the application",
            primary_focus=["Career & Purpose"],
            virtues_to_develop=["Wisdom"],
            life_challenges=["Work stress"],
            philosophy_practice=PhilosophyPractice(
                meditation_frequency="Never (want to start)",
                journaling_habit="Want to start",
                reflection_time="Morning",
                reading_practice="Beginner"
            ),
            wisdom_preference="Direct Stoic advice"
        )
        print("✅ Data Creation: OK")
        
        return True
        
    except Exception as e:
        print(f"❌ Application error: {e}")
        import traceback
        traceback.print_exc()
        return False

def provide_setup_guidance():
    """Provide setup guidance"""
    print("\n📋 Setup Guidance:")
    print("=" * 50)
    
    print("\n1. 🔑 Configure Environment Variables:")
    print("   Edit the .env file with your actual credentials:")
    print("   - ASTRA_DB_TOKEN: Get from DataStax Astra")
    print("   - ASTRA_DB_API_ENDPOINT: Your Astra DB endpoint")
    print("   - OPENAI_API_KEY: Get from OpenAI Platform")
    print("   - ANTHROPIC_API_KEY: Get from Anthropic (optional)")
    
    print("\n2. 🗄️ Set up Astra DB:")
    print("   - Go to https://astra.datastax.com/")
    print("   - Create a new database")
    print("   - Generate an API token")
    print("   - Copy the API endpoint")
    
    print("\n3. 🤖 Set up AI APIs:")
    print("   - OpenAI: https://platform.openai.com/api-keys")
    print("   - Anthropic: https://console.anthropic.com/ (optional)")
    
    print("\n4. 🚀 Run the application:")
    print("   streamlit run main.py")
    
    print("\n📖 For detailed instructions, see PRODUCTION_SETUP.md")

def main():
    """Main setup check"""
    print("🏛️ Marcus Aurelius AI - Setup Check")
    print("=" * 50)
    
    # Run all checks
    env_ok = check_environment()
    db_ok = check_database()
    ai_ok = check_ai_services()
    app_ok = check_application()
    
    # Summary
    print("\n📊 Setup Status:")
    print("=" * 30)
    print(f"Environment Variables: {'✅' if env_ok else '❌'}")
    print(f"Database Connection: {'✅' if db_ok else '❌'}")
    print(f"AI Services: {'✅' if ai_ok else '❌'}")
    print(f"Application: {'✅' if app_ok else '❌'}")
    
    all_ready = env_ok and db_ok and ai_ok and app_ok
    
    if all_ready:
        print("\n🎉 Everything is ready! You can run the application:")
        print("   streamlit run main.py")
    else:
        print("\n⚠️ Some components need configuration.")
        provide_setup_guidance()
    
    return all_ready

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
