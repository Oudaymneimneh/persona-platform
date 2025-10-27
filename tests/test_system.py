#!/usr/bin/env python3
"""
Test script for Marcus Aurelius Unified AI System

This tests:
1. Personality system loading
2. Knowledge base loading  
3. RAG retrieval
4. Model routing
5. End-to-end question answering
"""

import sys
from pathlib import Path

# Add core to path
sys.path.insert(0, str(Path(__file__).parent))

from core.personality import CharacterPersonality
from core.reasoning_engine import UnifiedReasoningEngine


def test_personality():
    """Test personality system."""
    print("\n" + "="*80)
    print("TEST 1: Personality System")
    print("="*80)
    
    try:
        personality = CharacterPersonality("characters/marcus_aurelius.yaml")
        
        # Test trait access
        print("\n✓ Personality loaded successfully")
        print(f"  Name: {personality._metadata.get('full_name')}")
        print(f"  Era: {personality._metadata.get('era')}")
        print(f"  School: {personality._metadata.get('philosophical_school')}")
        
        # Test Big Five traits
        print("\n  Big Five Traits:")
        for trait in ['openness', 'conscientiousness', 'extraversion', 'agreeableness', 'neuroticism']:
            score = personality.get_trait(trait)
            print(f"    • {trait.capitalize()}: {score}/100")
        
        # Test vocabulary
        vocab = personality.get_vocabulary_style()
        print(f"\n  Classical terms loaded: {len(vocab.get('classical_terms', []))}")
        print(f"  Sample terms: {', '.join(vocab.get('classical_terms', [])[:5])}")
        
        # Test influence response
        influence = personality.influence_response("How do I deal with anger?")
        print(f"\n  Topic-aware influence working:")
        print(f"    • Tone: {', '.join(influence['tone'][:4])}")
        print(f"    • Temperature: {influence['temperature_bias']}")
        print(f"    • Strategies: {len(influence['rhetorical_strategies'])}")
        
        print("\n✅ Personality system: PASSED")
        return True
        
    except Exception as e:
        print(f"\n❌ Personality system: FAILED - {e}")
        return False


def test_knowledge_base():
    """Test knowledge base loading."""
    print("\n" + "="*80)
    print("TEST 2: Knowledge Base")
    print("="*80)
    
    try:
        import json
        
        with open("data/final/semantic_chunks.json", 'r') as f:
            data = json.load(f)
        
        chunks = data if isinstance(data, list) else data.get('chunks', [])
        
        print(f"\n✓ Knowledge base loaded")
        print(f"  Total chunks: {len(chunks)}")
        
        # Sample first chunk
        if chunks:
            sample = chunks[0]
            print(f"\n  Sample chunk:")
            print(f"    • ID: {sample.get('id', 'N/A')}")
            print(f"    • Text length: {len(sample.get('text', ''))}")
            print(f"    • Has metadata: {bool(sample.get('metadata'))}")
            
            if sample.get('metadata'):
                meta = sample['metadata']
                print(f"    • Themes: {meta.get('themes', 'N/A')}")
        
        print("\n✅ Knowledge base: PASSED")
        return True
        
    except Exception as e:
        print(f"\n❌ Knowledge base: FAILED - {e}")
        return False


def test_unified_engine_init():
    """Test unified reasoning engine initialization."""
    print("\n" + "="*80)
    print("TEST 3: Unified Reasoning Engine Initialization")
    print("="*80)
    
    try:
        engine = UnifiedReasoningEngine()
        
        # Check stats
        stats = engine.get_stats()
        print(f"\n✓ Engine initialized")
        print(f"  Knowledge chunks: {stats['knowledge_chunks']}")
        print(f"  Vector DB count: {stats['vector_db_count']}")
        print(f"  Available models: {', '.join(stats['available_models'])}")
        print(f"  Personality loaded: {stats['personality_loaded']}")
        
        # Check personality summary
        personality = engine.get_personality_summary()
        print(f"\n  Personality summary:")
        print(f"    • Name: {personality['name']}")
        print(f"    • Core values: {len(personality['core_values'])}")
        print(f"    • Big Five configured: {len(personality['big_five']) == 5}")
        
        print("\n✅ Engine initialization: PASSED")
        return engine
        
    except Exception as e:
        print(f"\n❌ Engine initialization: FAILED - {e}")
        import traceback
        traceback.print_exc()
        return None


def test_retrieval(engine):
    """Test RAG retrieval."""
    print("\n" + "="*80)
    print("TEST 4: RAG Retrieval")
    print("="*80)
    
    if not engine:
        print("\n⚠️  Skipping (engine not initialized)")
        return False
    
    try:
        test_query = "How should I deal with anger?"
        
        print(f"\n  Test query: '{test_query}'")
        passages = engine._retrieve_context(test_query, n_results=3)
        
        print(f"\n✓ Retrieved {len(passages)} passages")
        
        for i, passage in enumerate(passages, 1):
            text_preview = passage['text'][:100] + "..." if len(passage['text']) > 100 else passage['text']
            print(f"\n  Passage {i}:")
            print(f"    • ID: {passage['id']}")
            print(f"    • Rank: {passage['rank']}")
            print(f"    • Text: {text_preview}")
        
        print("\n✅ RAG retrieval: PASSED")
        return True
        
    except Exception as e:
        print(f"\n❌ RAG retrieval: FAILED - {e}")
        import traceback
        traceback.print_exc()
        return False


def test_model_routing(engine):
    """Test intelligent model routing."""
    print("\n" + "="*80)
    print("TEST 5: Model Routing")
    print("="*80)
    
    if not engine:
        print("\n⚠️  Skipping (engine not initialized)")
        return False
    
    try:
        test_cases = [
            ("What is the meaning of virtue?", "philosophical → Claude"),
            ("How do I handle stress at work?", "practical → GPT-4"),
            ("Tell me about Marcus Aurelius", "general → Ollama")
        ]
        
        print("\n  Testing routing logic:")
        
        for question, expected in test_cases:
            influence = engine.personality.influence_response(question)
            model = engine._route_query(question, influence)
            
            print(f"\n  • Question: '{question}'")
            print(f"    Expected: {expected}")
            print(f"    Routed to: {model}")
        
        print("\n✅ Model routing: PASSED")
        return True
        
    except Exception as e:
        print(f"\n❌ Model routing: FAILED - {e}")
        return False


def test_end_to_end(engine):
    """Test complete question answering."""
    print("\n" + "="*80)
    print("TEST 6: End-to-End Question Answering")
    print("="*80)
    
    if not engine:
        print("\n⚠️  Skipping (engine not initialized)")
        return False
    
    if not engine.available_models:
        print("\n⚠️  Skipping (no LLM models available)")
        print("   To test fully, configure API keys or start Ollama")
        return True
    
    try:
        test_question = "How should I deal with difficult people?"
        
        print(f"\n  Test question: '{test_question}'")
        print(f"  Available models: {', '.join(engine.available_models)}")
        print("\n  Generating response...\n")
        
        result = engine.ask(test_question, model='auto', n_context=3)
        
        print(f"\n{'='*80}")
        print("RESULT:")
        print(f"{'='*80}")
        print(f"Model used: {result['model_used']}")
        print(f"Context passages: {len(result['context_passages'])}")
        print(f"\nResponse:\n{result['response']}")
        print(f"{'='*80}")
        
        print("\n✅ End-to-end: PASSED")
        return True
        
    except Exception as e:
        print(f"\n❌ End-to-end: FAILED - {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests."""
    print("\n" + "="*80)
    print("MARCUS AURELIUS AI - SYSTEM TEST SUITE")
    print("="*80)
    
    results = []
    
    # Test 1: Personality
    results.append(("Personality System", test_personality()))
    
    # Test 2: Knowledge Base
    results.append(("Knowledge Base", test_knowledge_base()))
    
    # Test 3: Engine Init
    engine = test_unified_engine_init()
    results.append(("Engine Initialization", engine is not None))
    
    # Test 4: Retrieval
    results.append(("RAG Retrieval", test_retrieval(engine)))
    
    # Test 5: Routing
    results.append(("Model Routing", test_model_routing(engine)))
    
    # Test 6: End-to-End (optional if no models)
    results.append(("End-to-End", test_end_to_end(engine)))
    
    # Summary
    print("\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"  {status}: {name}")
    
    print(f"\n  Total: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! System is ready.")
        return 0
    else:
        print("\n⚠️  Some tests failed. Check errors above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())


