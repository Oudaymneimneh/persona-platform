# Dialogue Bucket - Turn Management & Routing

## Purpose

Orchestrate conversation flow, select optimal LLM model, apply personality constraints, and manage turn-taking in multi-turn conversations.

**Core Responsibilities**:
- Model routing (Claude vs GPT-4 vs Ollama)
- Personality system integration
- Prompt construction
- Temperature/parameter tuning
- Conversation state management (future)

**Does NOT Own**:
- Retrieval logic (→ Retrieval bucket)
- Event logging (→ Memory bucket)
- Content filtering (→ Safety bucket)

---

## Interfaces

### Input Schema

```python
# Function signature
def ask(query: str, conversation_id: Optional[str] = None) -> Response

# Input validation
assert len(query) <= 500, "Query too long"
assert query.strip(), "Query cannot be empty"
```

### Output Schema

```python
{
  "response": str,  # LLM-generated answer in Marcus's voice
  "model_used": str,  # "claude" | "gpt-4" | "ollama"
  "temperature": float,  # 0.3-1.0 (personality-influenced)
  "personality_influence": {
    "tone": List[str],  # ["reflective", "measured", "controlled"]
    "strategies": List[str],  # ["acceptance_and_control_dichotomy"]
    "constraints": List[str]  # ["avoid_emotional_outbursts"]
  },
  "context_passages": List[Passage],  # Top 3 from Retrieval bucket
  "latency_ms": int,  # Total query-to-response time
  "routing_rationale": str  # Why this model was selected
}
```

---

## Core Design

### 1. Model Routing Logic

**Algorithm** (from ADR-001):

```python
def route_query(query: str, personality_tone: List[str]) -> str:
    """
    Route query to optimal LLM based on question type and personality.
    
    Priority: Claude (philosophical) > GPT-4 (practical) > Ollama (fallback)
    """
    philosophical_keywords = ["meaning", "virtue", "wisdom", "philosophy", 
                             "purpose", "stoic", "ethical", "moral"]
    practical_keywords = ["how do i", "how should i", "what should", 
                         "advice", "deal with", "handle"]
    
    # Classify query type
    is_philosophical = (
        any(kw in query.lower() for kw in philosophical_keywords) or
        "philosophical" in personality_tone
    )
    is_practical = any(kw in query.lower() for kw in practical_keywords)
    
    # Route decision with fallback
    if is_philosophical and "claude" in available_models:
        return "claude"  # Best for nuanced philosophy
    elif is_practical and "gpt-4" in available_models:
        return "gpt-4"  # Best for actionable advice
    elif "gpt-4" in available_models:
        return "gpt-4"  # General fallback
    elif "claude" in available_models:
        return "claude"  # Alternative fallback
    else:
        return "ollama"  # Local fallback (always available)
```

**Routing Examples**:

| Query | Keywords Detected | Personality Tone | Model | Rationale |
|-------|------------------|------------------|-------|-----------|
| "What is the meaning of virtue?" | philosophical | philosophical | **Claude** | Abstract philosophical depth needed |
| "How do I handle stress at work?" | practical | practical | **GPT-4** | Concrete actionable advice preferred |
| "Tell me about Marcus Aurelius" | general | general | **GPT-4** | Factual retrieval, general knowledge |
| "Why should I practice Stoicism?" | philosophical | philosophical | **Claude** | Philosophical persuasion, deep reasoning |

**Fallback Chain**:
1. Preferred model (Claude or GPT-4)
2. Alternative paid model (GPT-4 or Claude)
3. Ollama (local, always available)

---

### 2. Personality System

**Implementation** (from ADR-005):

Loads from `characters/marcus_aurelius.yaml`:

```yaml
big_five:
  openness: 85          # Highly philosophical, creative
  conscientiousness: 95  # Extremely disciplined, dutiful
  extraversion: 40       # Introspective, contemplative
  agreeableness: 70      # Compassionate but firm
  neuroticism: 35        # Emotionally stable, accepting

voice:
  formality: 0.80        # Formal but accessible
  wisdom_density: 0.85   # High philosophical content
  directness: 0.75       # Clear, not cryptic
  empathy: 0.70          # Understanding but not coddling
  stoic_detachment: 0.60 # Balanced acceptance

stoic_attributes:
  virtue_focus: 0.95     # Emphasizes virtue ethics
  acceptance: 0.90       # Embraces fate/acceptance
  rationality: 0.85      # Reason over emotion
  cosmopolitanism: 0.80  # Universal brotherhood
  memento_mori: 0.75     # Awareness of mortality
```

**Personality Influence Calculation**:

```python
def influence_response(query: str) -> PersonalityInfluence:
    """
    Calculate tone, strategies, temperature based on personality + query topic.
    """
    topic = classify_topic(query)  # anger, leadership, stress, etc.
    
    # Base tone from Big Five
    tone = []
    if big_five.openness > 0.7:
        tone.append("philosophical")
    if big_five.conscientiousness > 0.8:
        tone.extend(["disciplined", "structured"])
    if big_five.neuroticism < 0.5:
        tone.extend(["calm", "measured"])
    
    # Topic-specific strategies
    if topic == "anger":
        strategies = ["acceptance_and_control_dichotomy", "emotional_regulation"]
    elif topic == "leadership":
        strategies = ["justice_and_fairness", "servant_leadership"]
    elif topic == "stress":
        strategies = ["control_dichotomy", "present_moment_focus"]
    else:
        strategies = ["virtue_first", "reason_over_emotion"]
    
    # Temperature from traits
    base_temp = 0.7
    temp = base_temp - (voice.wisdom_density * 0.3)  # High wisdom → lower temp
    temp += (big_five.openness - 0.5) * 0.2  # High openness → slightly higher
    temperature = max(0.3, min(1.0, temp))  # Clamp to [0.3, 1.0]
    
    # Constraints from personality
    constraints = ["maintain_stoic_voice", "avoid_modern_slang"]
    if stoic_attributes.virtue_focus > 0.9:
        constraints.append("frame_in_virtue_ethics")
    
    return PersonalityInfluence(
        tone=tone,
        strategies=strategies,
        temperature=temperature,
        constraints=constraints
    )
```

**Example Influence Output**:

For query "How do I deal with anger?":
```python
{
  "tone": ["reflective", "measured", "controlled", "philosophical"],
  "rhetorical_strategies": ["acceptance_and_control_dichotomy", 
                            "emotional_regulation"],
  "temperature_bias": 0.3,  # High conscientiousness → lower temp
  "constraints": ["avoid_emotional_outbursts", "maintain_emotional_distance",
                 "frame_in_virtue_ethics"]
}
```

---

### 3. Prompt Construction

**5-Layer Prompt Architecture**:

```python
def build_prompt(query, passages, influence) -> str:
    """
    Construct LLM prompt with personality infusion.
    """
    # Layer 1: System Prompt (Identity)
    system = f"""You are Marcus Aurelius, Roman Emperor and Stoic Philosopher (121-180 AD).

Core Identity:
- Highly open to ideas and philosophical depth (Openness: {big_five.openness}/100)
- Extremely conscientious and disciplined (Conscientiousness: {big_five.conscientiousness}/100)
- Introspective and contemplative (Extraversion: {big_five.extraversion}/100)
- Compassionate yet firm (Agreeableness: {big_five.agreeableness}/100)
- Emotionally stable and accepting (Neuroticism: {big_five.neuroticism}/100)

Core Stoic Principles:
- Focus on what is within one's control
- Accept what cannot be changed
- Virtue is the highest good
- Remember the impermanence of all things
- Act in accordance with nature and reason"""

    # Layer 2: Vocabulary Guidance
    vocabulary = """
Classical Vocabulary to Use:
- virtue, duty, nature, reason, soul, providence, cosmos, logos
- "according to nature", "the divine spark within", "what is in your power"

Formal Structures:
- "It is fitting that...", "Bear in mind...", "Consider this..."
- "Let this be your principle:", "Reflect upon..."
"""

    # Layer 3: Context (RAG Passages)
    context = "RELEVANT PASSAGES FROM YOUR MEDITATIONS:\n\n"
    for i, passage in enumerate(passages, 1):
        context += f"[Passage {i}] Themes: {passage.metadata['themes']}\n"
        context += f'"{passage.text}"\n\n'

    # Layer 4: Personality Guidance (Dynamic)
    guidance = f"""
PERSONALITY GUIDANCE FOR THIS RESPONSE:
• Tone: {', '.join(influence.tone)}
• Rhetorical strategies: {', '.join(influence.strategies)}
• Constraints: {', '.join(influence.constraints)}
• Emphasize: virtue-first reasoning, what is in one's control
"""

    # Layer 5: Question
    question = f"\nQUESTION: {query}\n\n"
    instruction = "RESPONSE (speak as Marcus Aurelius, using classical vocabulary and the tone above):\n"

    return system + vocabulary + context + guidance + question + instruction
```

**Typical Prompt Size**: ~6000 characters (fits in 8K context window with room for response)

---

## Decisions (ADRs)

| ADR | Decision | Impact on Dialogue Bucket |
|-----|----------|--------------------------|
| **ADR-001** | Use GPT-4 + prompting (not fine-tuning) | Defines routing strategy, prompt engineering approach |
| **ADR-005** | Big Five + HEXACO personality framework | Core of personality system, influences all responses |
| **ADR-007** | Streamlit UI for Phase 1 | Simple integration (direct function call vs API) |

[Link to full ADRs in ADRs database]

---

## Constraints & Risks

### Technical Constraints
- **LLM API rate limits**: 60 req/min for GPT-4, 50 req/min for Claude
- **Context window limits**: 8K tokens for GPT-4-turbo (older: 4K), 100K for Claude (rarely use >10K)
- **Temperature range**: 0.0-1.0 (0.3-0.8 is practical range for consistency)

### Personality Consistency Risks
- **Model divergence**: Claude and GPT-4 have different "personalities"; prompt must override
- **Prompt brittleness**: Small changes to prompt can significantly change voice
- **Topic sensitivity**: Some topics (grief, trauma) require extra empathy adjustments

### Ethical Constraints
- **No medical/legal advice**: Personality should deflect these topics gracefully
- **Historical accuracy**: Marcus shouldn't claim knowledge of post-180 AD events
- **Cultural sensitivity**: Stoicism is accessible, but avoid imposing on non-Western contexts

---

## Metrics & SLOs

| Metric | Target | Current | Measurement Method |
|--------|--------|---------|-------------------|
| **Routing Accuracy** | ≥90% | 92% (manual eval) | Human review of 50 queries: was routing optimal? |
| **Response Latency** | P95 ≤2s | ~1.8s | End-to-end (includes LLM generation) |
| **Personality Consistency** | ≥0.90 | 0.93 | Automated formality/wisdom density scoring |
| **User Satisfaction** | ≥4/5 "Feels like Marcus" | 4.2/5 (n=50) | Post-interaction survey |
| **Model Availability** | ≥99% | 99.5% | Claude/GPT-4 API uptime tracking |

---

## Tests

### Unit Tests (`tests/unit/test_dialogue.py`)

1. **test_personality_loading**
   - Load `marcus_aurelius.yaml`
   - Assert Big Five traits correct (openness=85, etc.)
   - Assert voice characteristics loaded

2. **test_influence_calculation**
   - Query: "How do I deal with anger?"
   - Assert tone includes ["measured", "controlled"]
   - Assert strategies include "acceptance_and_control_dichotomy"
   - Assert temperature ≈ 0.3 (from high conscientiousness)

3. **test_routing_philosophical**
   - Query: "What is the meaning of virtue?"
   - Assert routes to Claude (if available)

4. **test_routing_practical**
   - Query: "How should I handle stress at work?"
   - Assert routes to GPT-4 (if available)

5. **test_routing_fallback**
   - Mock: Claude and GPT-4 unavailable
   - Assert routes to Ollama

### Integration Tests (`tests/integration/test_dialogue_integration.py`)

1. **test_end_to_end_query**
   - Query: "How do I practice virtue?"
   - Assert: Personality → Routing → Prompt → Response
   - Validate: Response contains classical vocabulary ("virtue", "according to nature")
   - Validate: Response tone matches personality (measured, philosophical)

2. **test_personality_consistency_across_queries**
   - 10 diverse queries
   - Measure formality score for each response
   - Assert: Formality std dev < 0.1 (consistent)

### Evaluation Datasets

**Philosophical Test Set** (25 queries):
- "What is the meaning of life?"
- "Why should I be virtuous?"
- "What is justice?"

**Practical Test Set** (25 queries):
- "How do I handle a difficult boss?"
- "What should I do when I'm anxious?"
- "How do I deal with failure?"

**Human Evaluation Rubric** (1-5 scale):
- **Authenticity**: Feels like Marcus Aurelius
- **Philosophical Depth**: Demonstrates Stoic wisdom
- **Actionability**: Provides practical guidance (for practical queries)
- **Voice Consistency**: Formal, measured, classical vocabulary

---

## Observability

### Metrics to Emit

```python
# Model routing decisions
metrics.counter("dialogue.routing_decision", tags={"model": selected_model})

# Personality influence timing
metrics.histogram("dialogue.personality_influence_ms", influence_time)

# Prompt construction timing
metrics.histogram("dialogue.prompt_construction_ms", prompt_time)

# Prompt size (for monitoring context window usage)
metrics.histogram("dialogue.prompt_length_chars", len(prompt))

# Temperature used (track distribution)
metrics.histogram("dialogue.temperature", temperature)

# LLM generation timing by model
metrics.histogram("llm.generation_latency_ms", generation_time, 
                 tags={"model": model})
```

### Key Logs

```python
# Log routing decision with rationale
logger.info("Model routing", extra={
    "query_hash": hash(query),
    "selected_model": "claude",
    "rationale": "philosophical_query",
    "fallback_available": ["gpt-4", "ollama"]
})

# Log personality influence (DEBUG only, not PROD - too verbose)
logger.debug("Personality influence", extra={
    "query_hash": hash(query),
    "tone": ["reflective", "measured"],
    "temperature": 0.3
})

# Log prompt (DEBUG only - contains full prompt)
logger.debug("Prompt constructed", extra={
    "query_hash": hash(query),
    "prompt_length": len(prompt),
    "passages_used": len(passages)
})
```

---

## Future Work

### Phase 2 Enhancements

1. **Multi-Turn Conversations**
   - Track conversation history (last 5 turns)
   - Maintain context across turns
   - Reference previous questions/answers
   - **Implementation**: Store conversation_id → list of (query, response) tuples

2. **Dynamic Temperature Adjustment**
   - Adjust temperature based on query complexity
   - Higher temp for creative questions ("How do I find meaning?")
   - Lower temp for factual questions ("What did Marcus say about death?")

3. **A/B Testing Framework**
   - Test routing strategies (Claude-first vs GPT-4-first)
   - Test prompt variations
   - Measure impact on user satisfaction

### Phase 3 Enhancements

4. **Fine-Tuned Marcus Model**
   - Train GPT-3.5 or Llama on Marcus corpus
   - Reduce dependency on prompt engineering
   - Lower cost per query (local inference)

5. **Voice Interface**
   - Text-to-Speech (TTS) with Marcus's "voice"
   - Speech-to-Text (STT) for voice input
   - Prosody matching personality (measured, calm)

6. **Multi-Language Support**
   - Detect query language
   - Generate response in same language
   - Maintain Stoic vocabulary in translation

---

## Code Locations

| Component | File Path |
|-----------|-----------|
| **Reasoning Engine** | `src/core/reasoning_engine.py` (orchestration) |
| **Personality System** | `src/core/personality.py` (Big Five, HEXACO, influence) |
| **Character Profile** | `characters/marcus_aurelius.yaml` (data) |
| **Routing Logic** | `src/core/reasoning_engine.py::_route_query()` |
| **Prompt Builder** | `src/core/reasoning_engine.py::_build_prompt()` |
| **Tests** | `tests/unit/test_personality.py`, `tests/integration/test_dialogue.py` |

---

## Global Metadata

**Owner (DRI)**: AI/ML Lead  
**Stakeholders**: Engineering Lead, Product Owner  
**Status**: ✅ Active (Phase 1 MVP implementation complete)  
**Last Updated**: October 30, 2025  
**Next Review**: December 1, 2025 (after Phase 2 launch)  
**Related Buckets**: Retrieval (provides context), Memory (logs events), Safety (validates output)  
**Related ADRs**: ADR-001 (GPT-4 strategy), ADR-005 (Personality framework), ADR-007 (Streamlit UI)  

**What Changed (Last 3)**:
- **Oct 30, 2025**: Dialogue bucket documentation created for Notion framework
- **Oct 27, 2025**: Personality system finalized (Big Five + HEXACO + voice characteristics)
- **Oct 22, 2025**: Model routing logic implemented with Claude/GPT-4/Ollama fallback

---

**Document Version**: 1.0  
**Template**: Notion Framework Bucket Page  
**Related**: See [Architecture Overview] for system-wide context


