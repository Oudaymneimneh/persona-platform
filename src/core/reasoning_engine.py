"""
Unified Reasoning Engine for Marcus Aurelius AI

This integrates:
1. Personality System - Gives Marcus authentic voice and character
2. RAG System - Retrieves relevant passages from 701 semantic chunks  
3. Multi-Model Routing - Intelligently routes to best LLM (Claude/GPT-4/Ollama)
4. ML Personalization - Learns user preferences
5. Analytics - Tracks usage patterns

Core Philosophy:
- Marcus speaks with authentic voice (classical vocabulary, measured tone)
- Responses grounded in actual texts (701 chunks)
- Smart model selection (philosophical → Claude, practical → GPT-4)
- No gamification - focus on wisdom delivery
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Optional, Any, Literal
from datetime import datetime
import requests
from dotenv import load_dotenv

from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings

from .personality import CharacterPersonality

# Load environment variables
load_dotenv()


class UnifiedReasoningEngine:
    """
    The complete Marcus Aurelius AI system.
    
    Combines personality-driven responses with semantic knowledge retrieval
    and intelligent model routing.
    """
    
    def __init__(
        self,
        character_yaml_path: str = "characters/marcus_aurelius.yaml",
        knowledge_path: str = "data/final/semantic_chunks.json",
        chroma_db_path: str = "data/chroma_db",
        config: Optional[Dict[str, Any]] = None
    ):
        """
        Initialize the unified reasoning engine.
        
        Args:
            character_yaml_path: Path to Marcus's character definition
            knowledge_path: Path to 701 semantic chunks
            chroma_db_path: Path to ChromaDB vector database
            config: Optional configuration dict
        """
        print("\n" + "=" * 80)
        print("INITIALIZING MARCUS AURELIUS UNIFIED AI SYSTEM")
        print("=" * 80)
        
        self.config = config or self._load_default_config()
        
        # Load personality system (THE SOUL)
        print("\n🎭 Loading Marcus's personality system...")
        self.personality = CharacterPersonality(character_yaml_path)
        print(f"   ✓ Loaded character: {self.personality._metadata.get('full_name')}")
        print(f"   ✓ Era: {self.personality._metadata.get('era')}")
        print(f"   ✓ School: {self.personality._metadata.get('philosophical_school')}")
        
        # Load RAG system (THE MEMORY)
        print("\n📚 Loading knowledge base (701 semantic chunks)...")
        self.knowledge_path = Path(knowledge_path)
        self.chroma_db_path = Path(chroma_db_path)
        self._load_rag_system()
        
        # Setup routing (THE DECISION MAKER)
        print("\n🧠 Setting up intelligent routing...")
        self._setup_routing()
        
        print("\n" + "=" * 80)
        print("✅ SYSTEM READY - Marcus Aurelius is prepared to share wisdom")
        print("=" * 80 + "\n")
    
    def _load_default_config(self) -> Dict[str, Any]:
        """Load default configuration."""
        return {
            'embedding_model': 'all-MiniLM-L6-v2',
            'default_model': 'auto',  # claude or gpt-4
            'temperature': 0.3,  # Marcus is measured and deliberate
            'max_context_passages': 5,
            'openai_api_key': os.getenv('OPENAI_API_KEY', ''),
            'anthropic_api_key': os.getenv('ANTHROPIC_API_KEY', ''),
        }
    
    def _load_rag_system(self):
        """Load knowledge base and vector database."""
        # Load 701 semantic chunks
        with open(self.knowledge_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Handle different JSON formats
        if isinstance(data, dict) and 'chunks' in data:
            self.chunks = data['chunks']
        elif isinstance(data, list):
            self.chunks = data
        else:
            raise ValueError("Unsupported knowledge JSON format")
        
        print(f"   ✓ Loaded {len(self.chunks)} knowledge chunks")
        
        # Load embedding model
        print(f"   ✓ Loading embedding model: {self.config['embedding_model']}")
        self.embedding_model = SentenceTransformer(self.config['embedding_model'])
        
        # Setup ChromaDB
        self.chroma_client = chromadb.PersistentClient(path=str(self.chroma_db_path))
        
        # Get or create collection
        try:
            self.collection = self.chroma_client.get_collection(
                name="marcus_unified_knowledge"
            )
            print(f"   ✓ Loaded existing ChromaDB collection with {self.collection.count()} vectors")
        except Exception:
            print("   ✓ Creating new ChromaDB collection...")
            self.collection = self._initialize_chromadb()
    
    def _initialize_chromadb(self):
        """Initialize ChromaDB with 701 semantic chunks."""
        collection = self.chroma_client.create_collection(
            name="marcus_unified_knowledge",
            metadata={"description": "701 semantic chunks from Marcus Aurelius"}
        )
        
        # Prepare data
        ids, documents, metadatas = [], [], []
        
        for i, chunk in enumerate(self.chunks, 1):
            chunk_id = chunk.get('id') or f"chunk_{i}"
            ids.append(chunk_id)
            
            # Get text
            text = chunk.get('text', '').strip()
            documents.append(text)
            
            # Flatten metadata (ChromaDB doesn't like lists)
            meta = chunk.get('metadata', {})
            flattened_meta = self._flatten_metadata(meta)
            metadatas.append(flattened_meta)
        
        # Generate embeddings and add to collection
        print("   ⏳ Generating embeddings for 701 chunks (this may take a minute)...")
        embeddings = self.embedding_model.encode(documents, show_progress_bar=True)
        
        collection.add(
            ids=ids,
            documents=documents,
            embeddings=embeddings.tolist(),
            metadatas=metadatas
        )
        
        print(f"   ✓ ChromaDB initialized with {len(ids)} chunks")
        return collection
    
    def _flatten_metadata(self, meta: Dict[str, Any]) -> Dict[str, Any]:
        """Flatten metadata for ChromaDB compatibility."""
        flattened = {}
        for key, value in meta.items():
            if isinstance(value, list):
                flattened[key] = ', '.join(str(v) for v in value) if value else ''
            elif isinstance(value, (str, int, float, bool)) or value is None:
                flattened[key] = value
            else:
                flattened[key] = str(value)
        
        # ChromaDB requires at least one metadata field
        # Add a default if metadata is empty
        if not flattened or all(v == '' or v is None for v in flattened.values()):
            flattened['source'] = 'marcus_aurelius'
        
        # Remove empty string values (ChromaDB doesn't like them)
        flattened = {k: v for k, v in flattened.items() if v != '' and v is not None}
        
        # Ensure at least one field remains
        if not flattened:
            flattened['source'] = 'marcus_aurelius'
        
        return flattened
    
    def _setup_routing(self):
        """Setup intelligent model routing."""
        self.available_models = []
        
        # Check Claude
        if self.config['anthropic_api_key']:
            self.available_models.append('claude')
            print("   ✓ Claude (Anthropic) available - best for philosophical depth")
        
        # Check GPT-4
        if self.config['openai_api_key']:
            self.available_models.append('gpt-4')
            print("   ✓ GPT-4 (OpenAI) available - best for practical advice")
        
        if not self.available_models:
            print("   ⚠️  WARNING: No LLM models available!")
            print("      Configure ANTHROPIC_API_KEY or OPENAI_API_KEY in .env")
    
    def ask(
        self,
        question: str,
        model: Optional[Literal['claude', 'gpt-4', 'auto']] = 'auto',
        n_context: int = 5
    ) -> Dict[str, Any]:
        """
        Ask Marcus Aurelius a question.
        
        Args:
            question: The question to ask
            model: Which model to use ('auto' for intelligent routing)
            n_context: Number of context passages to retrieve
            
        Returns:
            Dict with response, context, metadata
        """
        print(f"\n{'='*80}")
        print(f"QUESTION: {question}")
        print(f"{'='*80}\n")
        
        # Step 1: Retrieve relevant context from 701 chunks
        print("📚 Step 1: Retrieving relevant passages...")
        context_passages = self._retrieve_context(question, n_context)
        print(f"   ✓ Retrieved {len(context_passages)} passages\n")
        
        # Step 2: Get personality influence
        print("🎭 Step 2: Applying Marcus's personality...")
        influence = self.personality.influence_response(question)
        print(f"   ✓ Tone: {', '.join(influence['tone'][:4])}")
        print(f"   ✓ Temperature: {influence['temperature_bias']}")
        print(f"   ✓ Rhetorical strategies: {', '.join(influence['rhetorical_strategies'][:3])}\n")
        
        # Step 3: Route to best model
        print("🧠 Step 3: Routing to optimal model...")
        selected_model = self._route_query(question, influence) if model == 'auto' else model
        print(f"   ✓ Selected model: {selected_model}\n")
        
        # Step 4: Build personality-infused prompt
        print("✍️  Step 4: Building prompt with personality...")
        prompt = self._build_prompt(question, context_passages, influence)
        print(f"   ✓ Prompt built ({len(prompt)} chars)\n")
        
        # Step 5: Generate response
        print("💬 Step 5: Generating response...")
        response_text = self._generate_response(
            prompt=prompt,
            model=selected_model,
            temperature=influence['temperature_bias']
        )
        print(f"   ✓ Response generated\n")
        
        # Return complete result
        return {
            'question': question,
            'response': response_text,
            'model_used': selected_model,
            'context_passages': context_passages,
            'personality_influence': influence,
            'timestamp': datetime.now().isoformat()
        }
    
    def _retrieve_context(self, query: str, n_results: int = 5) -> List[Dict[str, Any]]:
        """Retrieve relevant passages from knowledge base."""
        results = self.collection.query(
            query_texts=[query],
            n_results=n_results
        )
        
        passages = []
        for i, (doc, meta, doc_id) in enumerate(zip(
            results['documents'][0],
            results['metadatas'][0],
            results['ids'][0]
        )):
            passages.append({
                'id': doc_id,
                'text': doc,
                'metadata': meta,
                'rank': i + 1
            })
        
        return passages
    
    def _route_query(
        self,
        question: str,
        influence: Dict[str, Any]
    ) -> Literal['claude', 'gpt-4']:
        """
        Intelligently route query to best model.
        
        Routing logic:
        - Philosophical/abstract questions → Claude (best for nuance and depth)
        - Practical/concrete questions → GPT-4 (best for actionable advice)
        - Default: Claude (for Stoic philosophy)
        """
        question_lower = question.lower()
        
        # Philosophical indicators
        philosophical_keywords = [
            'meaning', 'purpose', 'nature', 'virtue', 'wisdom',
            'philosophy', 'stoic', 'ethical', 'moral', 'soul',
            'what is', 'why', 'principle'
        ]
        
        # Practical indicators
        practical_keywords = [
            'how do i', 'what should i', 'how can i', 'practical',
            'advice', 'deal with', 'handle', 'manage', 'today',
            'work', 'daily', 'specific'
        ]
        
        # Check personality influence for philosophical tone
        is_philosophical = any(kw in question_lower for kw in philosophical_keywords)
        is_philosophical = is_philosophical or 'philosophical' in influence.get('tone', [])
        
        is_practical = any(kw in question_lower for kw in practical_keywords)
        
        # Route based on analysis and availability
        if is_philosophical and 'claude' in self.available_models:
            return 'claude'
        elif is_practical and 'gpt-4' in self.available_models:
            return 'gpt-4'
        elif 'claude' in self.available_models:
            return 'claude'  # Default to Claude for Stoic philosophy
        elif 'gpt-4' in self.available_models:
            return 'gpt-4'
        else:
            raise RuntimeError("No API keys configured. Please set ANTHROPIC_API_KEY or OPENAI_API_KEY in .env")
    
    def _build_prompt(
        self,
        question: str,
        context_passages: List[Dict[str, Any]],
        influence: Dict[str, Any]
    ) -> str:
        """Build personality-infused prompt."""
        # Get system prompt from personality
        system_prompt = self.personality.build_system_prompt()
        
        # Add vocabulary guidance
        vocab_style = influence.get('vocabulary_style', {})
        vocab_guidance = ""
        if vocab_style.get('classical_terms'):
            terms = ', '.join(vocab_style['classical_terms'][:10])
            vocab_guidance += f"\nUse classical vocabulary: {terms}"
        if vocab_style.get('formal_structures'):
            structures = ', '.join(vocab_style['formal_structures'][:5])
            vocab_guidance += f"\nUse formal structures: {structures}"
        
        # Format context passages
        context_text = self._format_context(context_passages)
        
        # Format personality guidance
        guidance = self._format_guidance(influence)
        
        # Build complete prompt
        prompt_parts = [
            system_prompt,
            vocab_guidance,
            "",
            "RELEVANT PASSAGES FROM YOUR MEDITATIONS:",
            context_text,
            "",
            guidance,
            "",
            f"QUESTION: {question}",
            "",
            "RESPONSE (speak as Marcus Aurelius, using the classical vocabulary and tone described above):"
        ]
        
        return "\n".join(prompt_parts)
    
    def _format_context(self, passages: List[Dict[str, Any]]) -> str:
        """Format context passages for prompt."""
        if not passages:
            return "No directly relevant passages found."
        
        formatted = []
        for passage in passages:
            rank = passage['rank']
            text = passage['text']
            meta = passage['metadata']
            
            # Build header
            header_parts = [f"[Passage {rank}]"]
            if meta.get('themes'):
                themes = meta['themes'].split(', ')[:3] if isinstance(meta['themes'], str) else meta['themes'][:3]
                header_parts.append(f"Themes: {', '.join(themes)}")
            
            formatted.append(f"{' '.join(header_parts)}\n{text}")
        
        return "\n\n".join(formatted)
    
    def _format_guidance(self, influence: Dict[str, Any]) -> str:
        """Format personality guidance for prompt."""
        guidance_parts = ["PERSONALITY GUIDANCE:"]
        
        if influence.get('tone'):
            guidance_parts.append(f"• Tone: {', '.join(influence['tone'][:5])}")
        
        if influence.get('rhetorical_strategies'):
            strategies = ', '.join(influence['rhetorical_strategies'][:4])
            guidance_parts.append(f"• Rhetorical strategies: {strategies}")
        
        if influence.get('reasoning_emphasis'):
            emphasis = ', '.join(influence['reasoning_emphasis'][:4])
            guidance_parts.append(f"• Emphasize: {emphasis}")
        
        if influence.get('constraints'):
            constraints = ', '.join(influence['constraints'][:3])
            guidance_parts.append(f"• Constraints: {constraints}")
        
        return "\n".join(guidance_parts)
    
    def _generate_response(
        self,
        prompt: str,
        model: str,
        temperature: float
    ) -> str:
        """Generate response using selected model."""
        if model == 'claude':
            return self._call_claude(prompt, temperature)
        elif model == 'gpt-4':
            return self._call_gpt4(prompt, temperature)
        else:
            raise ValueError(f"Unknown model: {model}. Only 'claude' and 'gpt-4' are supported.")
    
    def _call_claude(self, prompt: str, temperature: float) -> str:
        """Call Claude API."""
        try:
            import anthropic
            
            client = anthropic.Anthropic(
                api_key=self.config['anthropic_api_key']
            )
            
            message = client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=1024,
                temperature=temperature,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            return message.content[0].text
            
        except Exception as e:
            print(f"   ⚠️  Claude API error: {e}")
            # Fallback to GPT-4 if available
            if 'gpt-4' in self.available_models:
                print("   → Falling back to GPT-4...")
                return self._call_gpt4(prompt, temperature)
            else:
                raise RuntimeError(f"Claude API failed and no fallback available: {e}") from e
    
    def _call_gpt4(self, prompt: str, temperature: float) -> str:
        """Call GPT-4 API."""
        try:
            import openai
            
            client = openai.OpenAI(
                api_key=self.config['openai_api_key']
            )
            
            response = client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=temperature,
                max_tokens=1024
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            print(f"   ⚠️  GPT-4 API error: {e}")
            # Fallback to Claude if available
            if 'claude' in self.available_models:
                print("   → Falling back to Claude...")
                return self._call_claude(prompt, temperature)
            else:
                raise RuntimeError(f"GPT-4 API failed and no fallback available: {e}") from e
    
    
    def get_personality_summary(self) -> Dict[str, Any]:
        """Get summary of Marcus's personality configuration."""
        return {
            'name': self.personality._metadata.get('full_name'),
            'era': self.personality._metadata.get('era'),
            'school': self.personality._metadata.get('philosophical_school'),
            'big_five': {
                'openness': self.personality.get_trait('openness'),
                'conscientiousness': self.personality.get_trait('conscientiousness'),
                'extraversion': self.personality.get_trait('extraversion'),
                'agreeableness': self.personality.get_trait('agreeableness'),
                'neuroticism': self.personality.get_trait('neuroticism'),
            },
            'core_values': self.personality.get_values()[:5],
            'communication_style': self.personality.get_communication_style(),
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get system statistics."""
        return {
            'knowledge_chunks': len(self.chunks),
            'vector_db_count': self.collection.count(),
            'available_models': self.available_models,
            'personality_loaded': True,
        }


# Example usage
if __name__ == "__main__":
    # Initialize engine
    engine = UnifiedReasoningEngine()
    
    # Show stats
    print("\nSYSTEM STATISTICS:")
    stats = engine.get_stats()
    for key, value in stats.items():
        print(f"  • {key}: {value}")
    
    print("\nMARCUS'S PERSONALITY:")
    personality = engine.get_personality_summary()
    print(f"  • Name: {personality['name']}")
    print(f"  • Era: {personality['era']}")
    print(f"  • School: {personality['school']}")
    print(f"  • Big Five Traits:")
    for trait, score in personality['big_five'].items():
        print(f"    - {trait.capitalize()}: {score}/100")
    
    # Test questions
    test_questions = [
        "How should I deal with anger?",
        "What is the meaning of virtue?",
        "Give me practical advice for handling stress at work."
    ]
    
    print("\n" + "=" * 80)
    print("TESTING WITH SAMPLE QUESTIONS")
    print("=" * 80)
    
    for question in test_questions:
        result = engine.ask(question)
        
        print(f"\n{'='*80}")
        print(f"RESULT:")
        print(f"{'='*80}")
        print(f"Question: {result['question']}")
        print(f"Model: {result['model_used']}")
        print(f"\nResponse:\n{result['response']}")
        print(f"\nContext passages used: {len(result['context_passages'])}")
        print(f"{'='*80}\n")
        
        # Pause between questions
        input("Press Enter for next question...")

