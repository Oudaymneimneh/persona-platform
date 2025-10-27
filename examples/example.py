#!/usr/bin/env python3
"""
Simple example script demonstrating Marcus Aurelius AI
"""

from core import UnifiedReasoningEngine

def main():
    print("\n" + "="*80)
    print("MARCUS AURELIUS AI - Example Usage")
    print("="*80 + "\n")
    
    # Initialize engine
    print("Initializing Marcus Aurelius AI system...")
    engine = UnifiedReasoningEngine()
    
    # Show stats
    print("\nSystem Statistics:")
    stats = engine.get_stats()
    print(f"  • Knowledge chunks: {stats['knowledge_chunks']}")
    print(f"  • Vector DB entries: {stats['vector_db_count']}")
    print(f"  • Available models: {', '.join(stats['available_models']) or 'None (configure .env)'}")
    
    # Show personality
    print("\nMarcus's Personality Profile:")
    personality = engine.get_personality_summary()
    print(f"  • Name: {personality['name']}")
    print(f"  • Era: {personality['era']}")
    print(f"  • School: {personality['school']}")
    print(f"  • Big Five Traits:")
    for trait, score in personality['big_five'].items():
        print(f"    - {trait.capitalize()}: {score}/100")
    
    # Example questions
    questions = [
        "How should I deal with anger?",
        "What is virtue?",
        "How do I handle difficult people at work?"
    ]
    
    print("\n" + "="*80)
    print("ASKING MARCUS QUESTIONS")
    print("="*80)
    
    if not stats['available_models']:
        print("\n⚠️  No LLM models available!")
        print("Configure API keys in .env or start Ollama to see responses.\n")
        print("For now, showing what WOULD happen:\n")
        
        # Show retrieval and routing without actually calling LLM
        for question in questions:
            print(f"\n{'─'*80}")
            print(f"Q: {question}")
            print(f"{'─'*80}")
            
            # Show retrieval
            passages = engine._retrieve_context(question, n_results=3)
            print(f"\n📚 Retrieved {len(passages)} relevant passages:")
            for p in passages[:2]:  # Show first 2
                preview = p['text'][:100] + "..." if len(p['text']) > 100 else p['text']
                print(f"\n  [{p['rank']}] {preview}")
            
            # Show personality influence
            influence = engine.personality.influence_response(question)
            print(f"\n🎭 Personality Influence:")
            print(f"  • Tone: {', '.join(influence['tone'][:4])}")
            print(f"  • Temperature: {influence['temperature_bias']}")
            
            # Show routing
            model = engine._route_query(question, influence)
            print(f"\n🧠 Would route to: {model}")
    
    else:
        # Actually ask questions
        for question in questions:
            print(f"\n{'─'*80}")
            print(f"Q: {question}")
            print(f"{'─'*80}")
            
            result = engine.ask(question, n_context=3)
            
            print(f"\nModel: {result['model_used']}")
            print(f"Passages used: {len(result['context_passages'])}")
            print(f"\nMarcus's Response:\n{result['response']}")
            
            # Pause between questions
            input("\nPress Enter for next question...")
    
    print("\n" + "="*80)
    print("Example complete!")
    print("="*80 + "\n")

if __name__ == "__main__":
    main()
