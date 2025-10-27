#!/usr/bin/env python3
"""
Test script for Marcus Aurelius AI application
"""

import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test all critical imports"""
    print("🧪 Testing imports...")
    
    try:
        # Test core models
        from models.profile import Profile, PhilosophyPractice
        from models.reflection import Reflection
        print("✅ Models imported successfully")
        
        # Test configuration
        from config.settings import APP_NAME, ASTRA_DB_TOKEN
        from config.stoic_content import STOIC_VIRTUES, LIFE_STAGES
        print("✅ Configuration imported successfully")
        
        # Test components
        from dashboard_ui.components.profile_form import ProfileForm
        from dashboard_ui.components.reflections_manager import ReflectionsManager
        from dashboard_ui.components.wisdom_chat import WisdomChat
        print("✅ Components imported successfully")
        
        # Test AI components
        from integrations.stoic_prompts import MARCUS_AURELIUS_SYSTEM_PROMPT, build_marcus_prompt
        from integrations.langflow_client import LangFlowClient, FallbackAI
        from integrations.rag_pipeline import RAGPipeline
        print("✅ AI components imported successfully")
        
        # Test database components
        from database.astra_client import AstraDBClient
        from database.profile_db import ProfileDB
        from database.reflections_db import ReflectionsDB
        print("✅ Database components imported successfully")
        
        # Test pages
        from dashboard_ui.pages.profile import show as show_profile
        from dashboard_ui.pages.reflections import show as show_reflections
        from dashboard_ui.pages.ask_marcus import show as show_ask_marcus
        print("✅ Pages imported successfully")
        
        return True
        
    except Exception as e:
        print(f"❌ Import error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_data_models():
    """Test data model creation"""
    print("\n🧪 Testing data models...")
    
    try:
        from models.profile import Profile, PhilosophyPractice
        from models.reflection import Reflection
        
        # Test profile creation
        profile = Profile(
            name="Test User",
            life_stage="Early Career",
            life_situation="Software developer learning Stoicism",
            primary_focus=["Career & Purpose"],
            virtues_to_develop=["Wisdom"],
            life_challenges=["Work stress and burnout"],
            philosophy_practice=PhilosophyPractice(
                meditation_frequency="Never (want to start)",
                journaling_habit="Want to start",
                reflection_time="Morning",
                reading_practice="Beginner"
            ),
            wisdom_preference="Direct Stoic advice and principles"
        )
        
        print(f"✅ Profile created: {profile.name}")
        print(f"   - ID: {profile.id}")
        print(f"   - Life Stage: {profile.life_stage}")
        print(f"   - Virtues: {profile.virtues_to_develop}")
        
        # Test reflection creation
        reflection = Reflection(
            profile_id=profile.id,
            text="I am learning to apply Stoic principles to my daily work challenges.",
            category="Insight I have had"
        )
        
        print(f"✅ Reflection created: {reflection.text[:50]}...")
        print(f"   - ID: {reflection.id}")
        print(f"   - Category: {reflection.category}")
        
        # Test serialization
        profile_dict = profile.to_dict()
        reflection_dict = reflection.to_dict()
        
        print("✅ Data serialization successful")
        
        return True
        
    except Exception as e:
        print(f"❌ Data model error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_ai_components():
    """Test AI components"""
    print("\n🧪 Testing AI components...")
    
    try:
        from ai.stoic_prompts import build_marcus_prompt, get_random_marcus_quote
        from ai.langflow_client import FallbackAI
        
        # Test prompt building
        profile = {
            "name": "Test User",
            "life_stage": "Early Career",
            "life_situation": "Software developer",
            "life_challenges": ["Work stress"],
            "virtues_to_develop": ["Wisdom"],
            "wisdom_preference": "Direct advice"
        }
        
        prompt = build_marcus_prompt("How should I handle work stress?", profile, [])
        print("✅ Prompt building successful")
        print(f"   - Prompt length: {len(prompt)} characters")
        
        # Test random quote
        quote = get_random_marcus_quote()
        print(f"✅ Random quote: {quote[:50]}...")
        
        # Test fallback AI
        fallback_ai = FallbackAI()
        print("✅ Fallback AI initialized")
        
        return True
        
    except Exception as e:
        print(f"❌ AI component error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_configuration():
    """Test configuration"""
    print("\n🧪 Testing configuration...")
    
    try:
        from config.settings import APP_NAME, APP_VERSION
        from config.stoic_content import STOIC_VIRTUES, LIFE_STAGES, SAMPLE_QUESTIONS
        
        print(f"✅ App Name: {APP_NAME}")
        print(f"✅ App Version: {APP_VERSION}")
        print(f"✅ Stoic Virtues: {len(STOIC_VIRTUES)}")
        print(f"✅ Life Stages: {len(LIFE_STAGES)}")
        print(f"✅ Sample Questions: {len(SAMPLE_QUESTIONS)}")
        
        return True
        
    except Exception as e:
        print(f"❌ Configuration error: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all tests"""
    print("🏛️ Marcus Aurelius AI - Application Test Suite")
    print("=" * 50)
    
    tests = [
        test_imports,
        test_data_models,
        test_ai_components,
        test_configuration
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The application is ready to run.")
        print("\n🚀 To start the application, run:")
        print("   streamlit run main.py")
        return True
    else:
        print("❌ Some tests failed. Please check the errors above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)


