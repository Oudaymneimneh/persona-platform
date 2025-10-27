# 🏛️ Marcus Aurelius AI - System Architecture

## Executive Summary

This document describes the architecture of the Marcus Aurelius Unified AI system—a sophisticated AI that combines personality-driven response generation with semantic knowledge retrieval and intelligent model routing.

**Key Innovation**: Unlike typical RAG systems that simply retrieve and inject context, this system uses a comprehensive personality model to shape how Marcus speaks, what rhetorical strategies he employs, and even which LLM model should handle the query.

---

## Architecture Overview

```
┌──────────────────────────────────────────────────────────────────┐
│                        USER LAYER                                 │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │  User asks: "How should I deal with anger?"                │  │
│  └────────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────┘
                              ↓
┌──────────────────────────────────────────────────────────────────┐
│                   UNIFIED REASONING ENGINE                        │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  Orchestrates: Personality + RAG + Routing                │   │
│  │  • Retrieves context (Step 1)                             │   │
│  │  • Applies personality (Step 2)                            │   │
│  │  • Routes to model (Step 3)                                │   │
│  │  • Builds prompt (Step 4)                                  │   │
│  │  • Generates response (Step 5)                             │   │
│  └──────────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────────┘
            ↓                ↓                ↓
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│ PERSONALITY  │  │  RAG SYSTEM  │  │   ROUTING    │
│   SYSTEM     │  │              │  │   ENGINE     │
│              │  │              │  │              │
│ • Big Five   │  │ • 701 chunks │  │ • Claude     │
│ • MBTI       │  │ • ChromaDB   │  │ • GPT-4      │
│ • Vocabulary │  │ • Embeddings │  │ • Ollama     │
│ • Influence  │  │ • Metadata   │  │ • Auto route │
└──────────────┘  └──────────────┘  └──────────────┘
```

---

## Core Components

### 1. Personality System (`core/personality.py`)

**Purpose**: Defines Marcus's character across multiple psychological frameworks.

**Key Classes**:
- `CharacterPersonality`: Loads and exposes personality traits, values, communication style

**Data Source**: `characters/marcus_aurelius.yaml` (546 lines)

**Personality Dimensions**:

```python
# Big Five Traits (0-100)
{
    'openness': 85,           # Highly philosophical
    'conscientiousness': 95,   # Extremely disciplined
    'extraversion': 40,        # Introspective
    'agreeableness': 70,       # Compassionate but firm
    'neuroticism': 35          # Emotionally stable
}

# MBTI Influences
{
    'dominant': 'introverted_thinking',   # Ti
    'auxiliary': 'introverted_intuition'  # Ni
}

# Enneagram
{
    'core_type': 1,     # The Perfectionist
    'wing': '1w9'       # The Idealist
}

# Additional Traits
- Emotional Intelligence: Very high self-regulation
- Leadership: Servant leader, transformational
- Decision Making: Analytical, deliberate
- Cognitive Biases: Aware and resistant
```

**Key Methods**:

```python
# Get specific trait
score = personality.get_trait('conscientiousness')  # 95

# Get classical vocabulary
vocab = personality.get_vocabulary_style()
# Returns: {'classical_terms': ['virtue', 'duty', 'providence', ...]}

# Get topic-aware influence
influence = personality.influence_response("How do I deal with anger?")
# Returns: {
#   'tone': ['reflective', 'measured', 'controlled', ...],
#   'rhetorical_strategies': ['acceptance_and_control_dichotomy', ...],
#   'temperature_bias': 0.3,
#   'constraints': ['avoid_emotional_outbursts', ...]
# }

# Build system prompt
prompt = personality.build_system_prompt()
# Returns complete LLM system prompt with personality infused
```

**Influence Logic**:

The `influence_response()` method is the heart of personality-aware responses:

1. **Analyzes question topic** (anger, leadership, stress, etc.)
2. **Applies trait-based modulation**:
   - High conscientiousness → structured, lower temperature
   - High openness → philosophical tone
   - Low neuroticism → even-tempered
3. **Adds topic-specific strategies**:
   - Anger → "acceptance_and_control_dichotomy"
   - Leadership → "justice_and_fairness"
   - Stress → Suggests coping strategies
4. **Enforces constraints**:
   - No gossip or personal attacks
   - Maintain emotional distance
   - Use classical vocabulary

---

### 2. RAG System (`core/rag_system.py`)

**Purpose**: Store and retrieve relevant knowledge from Marcus's writings.

**Knowledge Base**: 701 semantic chunks from:
- Marcus Aurelius's *Meditations* (multiple translations)
- Additional Stoic texts (Epictetus)
- Enriched with metadata (themes, emotions, situations)

**Technology Stack**:
- **Embeddings**: `sentence-transformers` (all-MiniLM-L6-v2)
- **Vector DB**: ChromaDB (persistent storage)
- **Retrieval**: Semantic similarity search

**Data Pipeline**:

```
Raw Texts
    ↓
1. Collection (gather sources)
    ↓
2. Extraction (extract passages)
    ↓
3. Cleaning (remove noise)
    ↓
4. Structuring (organize logically)
    ↓
5. Enrichment (add metadata)
    ↓
6. Deduplication (remove overlaps)
    ↓
7. Semantic Chunking (701 optimized chunks)
    ↓
ChromaDB Vector Database
```

**Chunk Structure**:

```json
{
  "id": "chunk_123",
  "text": "You have power over your mind - not outside events...",
  "metadata": {
    "themes": ["control", "acceptance", "mindfulness"],
    "emotions_addressed": ["anxiety", "frustration"],
    "situations": ["adversity", "loss_of_control"],
    "word_count": 45,
    "book": "Meditations",
    "passage": "6.12"
  }
}
```

**Retrieval Process**:

```python
# 1. Convert query to embedding
query_embedding = embedding_model.encode(query)

# 2. Search ChromaDB for similar passages
results = collection.query(
    query_texts=[query],
    n_results=5  # Configurable
)

# 3. Return ranked passages with metadata
passages = [
    {
        'id': 'chunk_123',
        'text': '...',
        'metadata': {...},
        'rank': 1
    },
    ...
]
```

---

### 3. Routing Engine (in `core/reasoning_engine.py`)

**Purpose**: Intelligently select the best LLM for each query.

**Available Models**:
- **Claude** (Anthropic): Best for philosophical depth, nuanced reasoning
- **GPT-4** (OpenAI): Best for practical advice, actionable guidance
- **Ollama** (Local): Free local inference, good general-purpose

**Routing Logic**:

```python
def _route_query(question, influence):
    # Philosophical indicators
    philosophical_keywords = [
        'meaning', 'purpose', 'virtue', 'wisdom', 
        'philosophy', 'stoic', 'ethical', 'moral'
    ]
    
    # Practical indicators
    practical_keywords = [
        'how do i', 'what should i', 'practical',
        'advice', 'deal with', 'handle'
    ]
    
    # Check question and personality tone
    is_philosophical = (
        any(kw in question.lower() for kw in philosophical_keywords) or
        'philosophical' in influence['tone']
    )
    
    is_practical = any(kw in question.lower() for kw in practical_keywords)
    
    # Route decision
    if is_philosophical and 'claude' in available_models:
        return 'claude'
    elif is_practical and 'gpt-4' in available_models:
        return 'gpt-4'
    else:
        return 'ollama'  # Default/fallback
```

**Routing Examples**:

| Question | Keywords Detected | Personality Tone | Model Selected |
|----------|------------------|------------------|----------------|
| "What is the meaning of virtue?" | philosophical | philosophical | Claude |
| "How do I handle stress at work?" | practical | practical | GPT-4 |
| "Tell me about Marcus Aurelius" | general | general | Ollama |
| "How should I lead with wisdom?" | philosophical + practical | philosophical | Claude |

**Fallback Strategy**:
1. If preferred model unavailable → Try next best
2. If all paid APIs fail → Fallback to Ollama
3. If Ollama unavailable → Return error with helpful message

---

### 4. Unified Reasoning Engine (`core/reasoning_engine.py`)

**Purpose**: Orchestrate all components into coherent question-answering.

**Main Class**: `UnifiedReasoningEngine`

**Initialization**:

```python
def __init__(self):
    # Load personality (THE SOUL)
    self.personality = CharacterPersonality(yaml_path)
    
    # Load knowledge base (THE MEMORY)
    self.chunks = load_semantic_chunks(701)
    self.embedding_model = SentenceTransformer(...)
    self.collection = setup_chromadb(chunks)
    
    # Setup routing (THE DECISION MAKER)
    self.available_models = detect_available_llms()
```

**Question-Answering Pipeline**:

```python
def ask(question):
    # STEP 1: Retrieve context
    passages = self._retrieve_context(question, n=5)
    # Uses semantic similarity to find 5 most relevant chunks
    
    # STEP 2: Apply personality
    influence = self.personality.influence_response(question)
    # Gets tone, strategies, temperature based on traits + topic
    
    # STEP 3: Route to best model
    model = self._route_query(question, influence)
    # Selects Claude, GPT-4, or Ollama based on question type
    
    # STEP 4: Build prompt
    prompt = self._build_prompt(question, passages, influence)
    # Combines:
    # - System prompt (personality)
    # - Vocabulary guidance (classical terms)
    # - Context passages (RAG)
    # - Personality guidance (tone, strategies)
    # - Question
    
    # STEP 5: Generate response
    response = self._generate_response(prompt, model, temperature)
    # Calls selected LLM with personality-infused prompt
    
    return {
        'response': response,
        'model_used': model,
        'context_passages': passages,
        'personality_influence': influence
    }
```

---

## Prompt Engineering

The system builds sophisticated prompts that combine multiple layers:

### Prompt Structure

```
[SYSTEM PROMPT - From Personality]
You are Marcus Aurelius, Roman Emperor, Stoic Philosopher. Era: 121-180 AD.
Adopt the following enduring principles and style:
Traits (0-100): openness=85, conscientiousness=95, extraversion=40, ...
Core values: Virtue is the only good; Accept what cannot be changed; ...
Tone: Reflective and contemplative, Direct but not harsh, ...

[VOCABULARY GUIDANCE - From Personality]
Use classical vocabulary: virtue, duty, nature, reason, soul, providence, ...
Use formal structures: "It is fitting that...", "Bear in mind...", ...
Include philosophical phrases: "according to nature", "the divine spark within", ...

[CONTEXT - From RAG]
RELEVANT PASSAGES FROM YOUR MEDITATIONS:

[Passage 1] Themes: anger, control, acceptance
"You have power over your mind - not outside events. Realize this, and you will find strength."

[Passage 2] Themes: emotional_regulation, stoic_practice
"When you wake up in the morning, tell yourself: The people I deal with today will be meddling, ungrateful..."

[PERSONALITY GUIDANCE - From Influence]
PERSONALITY GUIDANCE:
• Tone: reflective, measured, controlled, philosophical
• Rhetorical strategies: acceptance_and_control_dichotomy, first_principles
• Emphasize: virtue_first, control_what_you_can, long_term_consequences
• Constraints: avoid_emotional_outbursts, maintain_emotional_distance

[QUESTION]
QUESTION: How should I deal with anger?

[INSTRUCTION]
RESPONSE (speak as Marcus Aurelius, using the classical vocabulary and tone described above):
```

### Why This Works

1. **System Prompt**: Establishes Marcus's identity and core traits
2. **Vocabulary Guidance**: Ensures authentic classical language
3. **Context**: Grounds response in actual texts (prevents hallucination)
4. **Personality Guidance**: Shapes HOW Marcus responds to THIS topic
5. **Question**: Clear instruction on what to answer
6. **Instruction**: Reminds LLM to maintain character

---

## Data Flow

### Complete Request Flow

```
1. USER QUESTION
   "How should I deal with anger?"
        ↓
2. RETRIEVE CONTEXT (RAG)
   Query: "How should I deal with anger?"
   → Embedding: [0.23, -0.45, 0.67, ...]
   → ChromaDB search: Find 5 most similar chunks
   → Retrieved: Passages about anger, control, acceptance
        ↓
3. APPLY PERSONALITY
   Topic: "anger"
   → Analyze with Big Five traits
   → Add tone: ['reflective', 'measured', 'controlled']
   → Add strategies: ['acceptance_and_control_dichotomy']
   → Set temperature: 0.3 (conscientiousness=95)
   → Add constraints: ['avoid_emotional_outbursts']
        ↓
4. ROUTE TO MODEL
   Question type: emotional/philosophical
   Tone: philosophical
   → Selected model: Claude (best for nuanced philosophy)
        ↓
5. BUILD PROMPT
   Combine: System + Vocabulary + Context + Guidance + Question
   → Total prompt: ~6000 characters
        ↓
6. GENERATE RESPONSE
   Call Claude API with:
   - Prompt: [personality-infused prompt]
   - Temperature: 0.3 (from influence)
   - Max tokens: 1024
   → Response: Marcus's answer in classical vocabulary
        ↓
7. RETURN RESULT
   {
     'question': ...,
     'response': ...,
     'model_used': 'claude',
     'context_passages': [5 passages],
     'personality_influence': {...}
   }
```

---

## Component Integration

### How Components Work Together

```python
# Example: Question about anger

# 1. RAG provides context
passages = rag_system.retrieve("How should I deal with anger?")
# Returns passages about control, acceptance, emotional regulation

# 2. Personality shapes response
influence = personality.influence_response("How should I deal with anger?")
# Returns:
# - tone: ['measured', 'controlled'] (from low neuroticism)
# - strategies: ['acceptance_and_control_dichotomy'] (topic-specific)
# - temperature: 0.3 (from high conscientiousness)

# 3. Routing selects model
model = routing.select("How should I deal with anger?", influence)
# Returns: 'claude' (philosophical/emotional question)

# 4. Prompt builder combines all
prompt = build_prompt(
    question="How should I deal with anger?",
    passages=passages,           # From RAG
    influence=influence,          # From personality
    system_prompt=personality.build_system_prompt()  # From personality
)

# 5. LLM generates with personality constraints
response = llm.generate(prompt, temperature=0.3)  # Uses influence temperature
```

---

## Performance Characteristics

### Initialization

- **Time**: 10-30 seconds
- **Steps**:
  1. Load personality YAML: ~1 second
  2. Load 701 chunks: ~2 seconds
  3. Load embedding model: ~5-10 seconds
  4. Initialize ChromaDB: ~5-15 seconds (first time)
  5. Check available models: ~1 second

### Query Time

- **Total**: 2-5 seconds per question
- **Breakdown**:
  1. Embedding generation: 50-100ms
  2. ChromaDB search: 50-200ms
  3. Personality influence: 10-50ms
  4. Prompt building: 10-50ms
  5. LLM generation: 1-4 seconds (varies by model)

### Resource Usage

- **Memory**: ~500MB
  - Embedding model: ~200MB
  - ChromaDB: ~150MB
  - Personality data: ~5MB
  - Chunks in memory: ~100MB
  - Python overhead: ~50MB

- **Disk**: ~100MB
  - semantic_chunks.json: ~700KB
  - ChromaDB database: ~80MB
  - Embedding model cache: ~20MB

---

## Scaling Considerations

### Current Capacity

- **Knowledge**: 701 chunks (can scale to 10,000+ without architecture changes)
- **Queries**: Single-threaded (one question at a time)
- **Models**: 3 LLMs supported (Claude, GPT-4, Ollama)

### Scaling Strategies

**To Scale Knowledge Base**:
1. Add more chunks to semantic_chunks.json
2. ChromaDB will auto-reindex
3. May need larger embedding model for better accuracy

**To Scale Queries** (concurrent users):
1. Deploy as FastAPI service
2. Use async/await for LLM calls
3. Add Redis for response caching
4. Load balance across multiple instances

**To Scale Models**:
1. Add more LLM providers (Gemini, LLaMA variants)
2. Update routing logic in `_route_query()`
3. Add provider-specific adapters

---

## Security & Privacy

### API Keys

- Stored in `.env` file (not committed to git)
- Loaded via `python-dotenv`
- Never logged or exposed

### Data Privacy

- No user data stored (unless explicitly implemented)
- Conversations not persisted by default
- ChromaDB local (not cloud)

### Model Security

- Claude/GPT-4: API calls over HTTPS
- Ollama: Local inference (no external calls)
- No user data sent to LLM providers (only question + context)

---

## Testing Strategy

### Test Levels

1. **Unit Tests** (`tests/test_personality.py`)
   - Individual trait access
   - Vocabulary loading
   - Influence calculation

2. **Integration Tests** (`test_system.py`)
   - Personality + RAG integration
   - Full pipeline (question → answer)
   - Model routing logic

3. **System Tests** (manual)
   - End-to-end with real LLMs
   - Response quality evaluation
   - Performance benchmarking

### Test Coverage

```bash
# Run all tests
python3 test_system.py

# Expected: 6/6 tests passing
# - Personality System
# - Knowledge Base
# - Engine Initialization
# - RAG Retrieval
# - Model Routing
# - End-to-End
```

---

## Future Enhancements

### Short-term

1. **Conversation Memory**
   - Track conversation history
   - Use previous context in responses
   - Maintain consistency across multi-turn dialogues

2. **Response Caching**
   - Cache common questions
   - Redis integration
   - Reduce API costs

3. **More Models**
   - Add Gemini support
   - Add LLaMA-3.1 405B (when available)
   - Fine-tuned Marcus model

### Medium-term

1. **Web Interface** (NOT in current scope per user)
   - REST API (FastAPI)
   - Simple web frontend
   - Mobile app

2. **Advanced Analytics**
   - Track response quality
   - A/B test routing strategies
   - Monitor model performance

3. **Multi-Character**
   - Add Epictetus, Seneca
   - Character selection
   - Dialogue between philosophers

### Long-term

1. **Fine-tuned Model**
   - Train on all Marcus writings
   - More authentic responses
   - Less dependency on prompt engineering

2. **Multimodal**
   - Voice interface (TTS/STT)
   - Image understanding (e.g., analyze situations)
   - AR/VR experience

---

## Conclusion

This architecture combines:

- **Personality System**: The soul (how Marcus thinks and speaks)
- **RAG System**: The memory (what Marcus knows)
- **Routing Engine**: The judgment (which tool is best)
- **Unified Engine**: The orchestrator (brings it all together)

The result is an AI that doesn't just quote Marcus—it embodies his personality, speaks with his voice, and reasons through his lens.

**Key Differentiator**: The personality system transforms this from a "smart search + generation" system into a true character AI with consistent traits, vocabulary, and reasoning patterns.


