# ADR-001: Use GPT-4 for Response Generation

**Status:** Accepted  
**Date:** October 27, 2025  
**Deciders:** Engineering Lead, Product Owner  

---

## Context

Marcus AI needs to generate responses that authentically embody Marcus Aurelius's philosophical perspective and communication style. The system must:

1. Maintain consistent character voice across conversations
2. Apply Stoic philosophy appropriately to modern problems
3. Generate contextually-aware, nuanced responses
4. Achieve this with reasonable development time and cost

We need to decide between:
- Using a pre-trained LLM (like GPT-4) with careful prompting
- Fine-tuning an existing model on Marcus Aurelius texts
- Training a model from scratch

This is a critical decision that affects:
- Development timeline (weeks vs. months)
- Ongoing operational costs ($0.08/response target)
- Response quality and consistency
- Flexibility to add more characters later

---

## Decision

**We will use OpenAI's GPT-4 with sophisticated prompting and RAG integration, rather than fine-tuning or training custom models.**

The response generation will work as follows:

1. **System Prompt**: Detailed personality profile and guidelines
2. **RAG Context**: Relevant passages from Meditations retrieved for each query
3. **Conversation History**: Last 10 message exchanges for continuity
4. **GPT-4 Generation**: Using optimized parameters (temperature=0.7, max_tokens=600)
5. **Quality Filtering**: Post-generation consistency checking

---

## Rationale

### Why GPT-4 Over Fine-Tuning

**Advantages of GPT-4 + Prompting:**

✅ **Faster Time to Market**
- No training time required (saves weeks/months)
- Can iterate on prompts in minutes, not days
- MVP can launch in 2 weeks vs. 2-3 months

✅ **Superior Base Capabilities**
- GPT-4 already has strong reasoning abilities
- Better at applying ancient wisdom to modern contexts
- More flexible with different query types

✅ **Lower Initial Investment**
- No GPU training costs ($5K-50K for fine-tuning)
- No ML engineering expertise required
- Pay-as-you-go pricing aligns with early-stage risk

✅ **Flexibility**
- Easy to add new characters (just change prompts)
- Can experiment with different personality parameters
- Can switch models if better options emerge

✅ **Quality**
- GPT-4's instruction-following is excellent
- With good RAG, generates highly authentic responses
- Quality scoring shows 90%+ consistency achievable

**Disadvantages We Accept:**

❌ **Higher Per-Request Cost**
- GPT-4: ~$0.08/response (optimized)
- Fine-tuned model: ~$0.02/response
- *Mitigation*: Still within our $0.10 budget, optimize with caching

❌ **Dependency on OpenAI**
- Vendor lock-in risk
- API changes could disrupt service
- *Mitigation*: Abstract LLM client, plan migration path to alternatives

❌ **Less Specialized**
- Won't learn Marcus's exact writing patterns as deeply
- May occasionally break character
- *Mitigation*: Quality filtering, regeneration for poor responses

### Why NOT Fine-Tuning

**Challenges with Fine-Tuning:**

❌ **Time Investment**: 2-4 weeks for data prep, training, evaluation  
❌ **Data Requirements**: Need 1000+ high-quality training examples  
❌ **Expertise Required**: ML engineering skills for training and evaluation  
❌ **Rigidity**: Hard to iterate; each change requires retraining  
❌ **Quality Uncertainty**: No guarantee fine-tuning improves over GPT-4 + prompting  
❌ **Multi-Character Scaling**: Would need to fine-tune separately for each character  

**When We Might Reconsider:**
- If we reach 100K+ users and cost becomes prohibitive
- If GPT-4 quality proves insufficient (unlikely based on testing)
- If we want to create a proprietary model for competitive moat

### Why NOT Training From Scratch

Training a custom LLM from scratch is **not viable** for our use case:

❌ **Prohibitive Cost**: $500K - $5M in compute  
❌ **Time**: 6-12 months to train and tune  
❌ **Data**: Need billions of tokens of training data  
❌ **Expertise**: Requires top-tier ML research team  
❌ **Quality Risk**: Unlikely to match GPT-4's general capabilities  

---

## Consequences

### Positive

✅ **Rapid Development**: Can build and test quickly  
✅ **High Quality**: GPT-4's reasoning abilities are excellent  
✅ **Flexibility**: Easy to iterate on personality and voice  
✅ **Scalability**: Can add new characters efficiently  
✅ **Lower Risk**: Proven technology, no training uncertainty  
✅ **Focus**: Team can focus on RAG, UX, and product, not ML engineering  

### Negative

❌ **Ongoing Cost**: $0.06-0.08 per response adds up at scale  
❌ **Vendor Dependency**: Reliant on OpenAI's API availability and pricing  
❌ **Rate Limits**: OpenAI has rate limits that could constrain growth  
❌ **Prompt Sensitivity**: Small prompt changes can affect quality  
❌ **Latency**: API calls add 1-2 second latency  

### Mitigations

**Cost Management:**
- Aggressive prompt optimization (target 2500 tokens input)
- Redis caching for similar queries (20%+ hit rate expected)
- Consider GPT-3.5 Turbo for simpler queries (future optimization)
- Monitor cost per conversation, alert on >$0.12

**Vendor Risk:**
- Abstract LLM client interface
- Plan migration path to Anthropic Claude, Cohere, or open models
- Monitor OpenAI alternatives (Llama 3, Mistral, etc.)
- Keep prompt engineering documentation for easy porting

**Rate Limits:**
- Implement request queuing
- Consider OpenAI enterprise tier if needed
- Have fallback graceful degradation

**Quality Assurance:**
- Automated consistency scoring for all responses
- Regeneration for responses scoring <0.7
- A/B test prompt variations
- Continuous evaluation with test set

---

## Alternatives Considered

### Alternative 1: Fine-Tune GPT-3.5 or Llama 2

**Description:** Fine-tune an open model on Marcus Aurelius texts and example conversations.

**Pros:**
- Lower per-request cost (~$0.02 vs. $0.08)
- More specialized to Marcus's style
- Less vendor dependency (if using open model)

**Cons:**
- 3-4 weeks additional development time
- Need to create 1000+ training examples
- Quality uncertain (may not exceed GPT-4 + prompting)
- Hard to iterate (retraining required)
- Expensive to scale to multiple characters

**Verdict:** ❌ **Rejected** - Doesn't justify time/cost for MVP; reconsider in Phase 2 if costs become prohibitive.

### Alternative 2: Use GPT-3.5 Turbo Instead of GPT-4

**Description:** Use cheaper GPT-3.5 Turbo ($0.001/1K tokens) instead of GPT-4.

**Pros:**
- 20x cheaper per request (~$0.003 vs. $0.08)
- Faster response times (~800ms vs. 1500ms)
- Same API, easy to switch

**Cons:**
- Significantly lower reasoning quality
- Poorer instruction following
- More likely to break character
- Less nuanced philosophical responses

**Verdict:** ❌ **Rejected for MVP** - Quality is paramount; cost optimization can come later. Consider hybrid approach in Phase 2 (GPT-3.5 for simple queries, GPT-4 for complex).

### Alternative 3: Use Anthropic Claude

**Description:** Use Claude 2 instead of GPT-4.

**Pros:**
- Similar quality to GPT-4
- Potentially better at long-form philosophical discourse
- Less likely to refuse requests
- Competitive pricing

**Cons:**
- Less market-tested than GPT-4
- API less mature
- Smaller context window (100K vs. 128K, though still ample)
- Team less familiar with Claude

**Verdict:** ⚠️ **Considered for Future** - Good backup option if OpenAI becomes problematic. Keep abstraction layer to make switching easy.

### Alternative 4: Hybrid Approach (GPT-4 + Fine-Tuned Model)

**Description:** Use GPT-4 for complex queries, fine-tuned GPT-3.5 for simple queries.

**Pros:**
- Optimize cost/quality tradeoff
- 70% of queries could use cheaper model
- Still maintain quality for hard questions

**Cons:**
- Complexity of maintaining two models
- Classification logic needed (which model to use?)
- Inconsistent quality across conversation
- More things to monitor and maintain

**Verdict:** 🔄 **Defer to Phase 2** - Good optimization but too complex for MVP. Implement after validating core concept.

---

## Implementation Details

### Model Configuration

```python
# config/model_config.py

OPENAI_MODEL = "gpt-4"  # Or "gpt-4-1106-preview" for latest
OPENAI_API_KEY = env("OPENAI_API_KEY")

# Generation parameters
TEMPERATURE = 0.7  # Balance creativity and consistency
MAX_TOKENS = 600   # Reasonable response length
TOP_P = 0.9        # Nucleus sampling
FREQUENCY_PENALTY = 0.3  # Reduce repetition
PRESENCE_PENALTY = 0.1   # Encourage topic diversity

# Operational parameters
REQUEST_TIMEOUT = 10.0  # seconds
MAX_RETRIES = 3
RETRY_BACKOFF = 2  # exponential backoff multiplier
```

### Cost Optimization Strategy

```python
# Target cost breakdown per conversation (10 message exchanges)

Base cost (no optimizations):
- Input: 4000 tokens * 10 messages * $0.03/1K = $1.20
- Output: 500 tokens * 10 messages * $0.06/1K = $0.30
- Total: $1.50 per conversation ❌ (exceeds budget)

Optimized cost:
- Input: 2500 tokens * 10 messages * $0.03/1K = $0.75
- Output: 500 tokens * 10 messages * $0.06/1K = $0.30
- Cache savings: 20% = -$0.21
- Total: $0.84 per conversation ✅ (under $1.00 budget)

Per-message cost: $0.084 ✅ (under $0.10 target)
```

### Fallback Strategy

If OpenAI API fails:

1. **Retry with backoff** (3 attempts)
2. **Use cached response** if query is similar to recent queries
3. **Fallback to static response**: "I apologize, but I'm having difficulty responding at the moment. Please try again in a few moments."
4. **Alert team** if error rate >5% for 5 minutes

---

## Success Metrics

We will consider this decision successful if:

✅ **Quality**: Character consistency score ≥0.90 on test set  
✅ **Cost**: Average cost per conversation ≤$0.10  
✅ **Performance**: P95 response time ≤2 seconds  
✅ **Reliability**: 99.5% successful generation rate  
✅ **User Satisfaction**: >4.5/5 rating on authenticity  

**Review Date:** After 30 days in production (approximately November 27, 2025)

---

## References

- [OpenAI GPT-4 Pricing](https://openai.com/pricing)
- [GPT-4 Technical Report](https://arxiv.org/abs/2303.08774)
- [Fine-Tuning GPT-3.5 Guide](https://platform.openai.com/docs/guides/fine-tuning)
- Internal: `docs/planning/nfrs.md` (Cost efficiency requirements)
- Internal: `docs/planning/scope-cards.md` (SC-001: LLM Integration)

---

**Decision Owner:** Engineering Lead  
**Approved By:** Product Owner, CTO  
**Status:** ✅ **Accepted** and being implemented









