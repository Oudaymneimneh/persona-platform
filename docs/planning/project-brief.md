# Marcus AI Unified - Project Brief

**Version:** 1.0  
**Date:** October 27, 2025  
**Status:** Pre-Development Phase  
**Owner:** Marcus AI Team

---

## BLUF (Bottom Line Up Front)

Build an AI system that authentically embodies historical philosophical figures—starting with Marcus Aurelius—to provide deep, contextually-aware wisdom and guidance for modern problems, achieving what current character AI solutions fail to deliver: genuine philosophical depth, personality consistency, and actionable ancient wisdom applied to contemporary contexts.

---

## Problem Statement

**The Core Problem:**  
Current AI assistants lack authentic personality depth and philosophical consistency. Users seeking wisdom, mentorship, or guidance from historical figures receive surface-level quotes rather than genuine character embodiment that can reason through modern problems with accumulated historical wisdom.

**Sub-Problems We're Solving:**

1. **Superficial Responses** - Existing AI chatbots (Character.ai, Replika) provide generic responses that don't capture the true essence of historical figures
2. **Lack of Philosophical Depth** - Current solutions quote texts but don't think like the character would
3. **No Wisdom Transfer** - Historical wisdom isn't being effectively translated to modern contexts
4. **Static Personalities** - Characters don't demonstrate the full spectrum of human complexity (emotions, flaws, growth)
5. **Poor Contextual Understanding** - Characters don't maintain consistency across conversations or adapt to user's specific situations

**Market Evidence:**

- Character.ai valued at $1B+ but suffering from 28M→20M MAU decline due to shallow interactions
- Replika has 10M+ users but lacks philosophical depth and moral reasoning
- Philosophy apps (Daily Stoic) have millions of users seeking wisdom but no interactive dialogue
- Mental wellness market worth $450B globally with demand for non-clinical wisdom-based support

---

## Target Users

### Primary Users

1. **Knowledge Seekers** (25-45, educated professionals)
   - Want philosophical depth in daily decisions
   - Read self-help but want authentic wisdom
   - *Use Case:* "I want to ask Marcus Aurelius about handling my difficult boss"

2. **Students & Academics** (18-30)
   - Studying philosophy, history, or literature
   - Need interactive learning beyond textbooks
   - *Use Case:* "Help me understand Stoicism by talking to Marcus directly"

3. **Personal Development Enthusiasts** (30-50)
   - Already follow Daily Stoic, Ryan Holiday, etc.
   - Want deeper, personalized guidance
   - *Use Case:* "I've read Meditations 10 times, now I want to discuss it with Marcus"

4. **Mental Wellness Seekers** (20-60)
   - Looking for wisdom-based support (not therapy)
   - Want historical perspectives on modern problems
   - *Use Case:* "How would Marcus deal with anxiety about the future?"

### Secondary Users

- Writers & Creators needing character insights
- Business Leaders wanting historical leadership wisdom
- Educators seeking interactive teaching tools for philosophy/history

---

## In Scope

### MVP (Weeks 1-2)

✅ **Marcus Aurelius Character**
- Fully functional Stoic philosopher with 303 chunks from Meditations
- Psychologically-modeled personality (Big Five + HEXACO frameworks)
- Consistent character voice and reasoning patterns

✅ **RAG System**
- Hybrid retrieval (semantic search + BM25 + cross-encoder reranking)
- 85%+ retrieval accuracy from knowledge base
- Context-aware response generation

✅ **Conversation System**
- Session-based memory within conversations
- Context accumulation and summarization
- Response quality assurance checks

✅ **Web Interface**
- Clean, accessible chat interface
- Conversation history display
- Simple authentication

### Phase 2 (Weeks 3-6)

- Production deployment with monitoring
- Long-term memory across sessions
- 2nd character addition (Epictetus or Seneca)
- Mobile-responsive design improvements

---

## Out of Scope

❌ **Not Therapy** - Philosophical guidance only, not mental health treatment or crisis intervention  
❌ **Not Historical Encyclopedia** - Focus on wisdom/philosophy, not comprehensive biographical facts  
❌ **Not Entertainment-First** - Prioritize depth over engagement metrics or addictive patterns  
❌ **Not Romantic/Adult Content** - Professional philosophical discourse only  
❌ **Not General Assistant** - Won't set reminders, check weather, perform web searches  
❌ **Not Medical/Legal Advice** - Philosophy and wisdom only, no professional advice  

---

## Success Metrics

### Technical Excellence

| Metric | Target | Measurement |
|--------|--------|-------------|
| Retrieval Accuracy | ≥85% relevance | Regular passage evaluation |
| Response Time | <2 seconds P95 | API monitoring |
| Character Consistency | ≥90% adherence | Personality scoring tests |
| System Uptime | 99.9% availability | Monitoring dashboards |
| Error Rate | <0.5% requests | Log analysis |

### User Satisfaction

| Metric | Target | Measurement |
|--------|--------|-------------|
| User Retention | >40% WAU/MAU | Analytics tracking |
| Session Length | >10 min average | Usage analytics |
| User Rating | >4.5/5 stars | In-app surveys |
| Repeat Conversations | >60% users | Engagement metrics |
| Recommendation Rate | >50% NPS | User surveys |

### Business Viability

| Metric | Target | Timeframe |
|--------|--------|-----------|
| Active Users | 10,000 | 6 months |
| Monthly Revenue | $10K MRR | 12 months |
| Character Library | 3 figures | 12 months |
| Educational Partnership | 1 institution | 12 months |
| Organic Growth | 20% MoM | Ongoing |

### Quality Indicators

- **Philosophical Depth Score**: 4+/5 rated by philosophy educators
- **Historical Accuracy**: 95%+ consistency with source texts
- **User Testimonials**: 50+ positive stories of applied wisdom
- **Media Coverage**: 5+ articles in philosophy/tech publications

---

## Risks & Assumptions

### High-Risk Items

| Risk | Impact | Mitigation |
|------|--------|------------|
| **LLM Output Quality** - AI generates inconsistent or inappropriate responses | Critical | Implement multi-layer quality checks, human review loop, strict prompting |
| **Competitive Pressure** - Character.ai or others copy approach | High | Move fast, build moat through quality and depth, patent if applicable |
| **User Safety** - Users treat as therapy or become over-dependent | High | Clear disclaimers, crisis resource links, usage limits if needed |
| **Content Quality at Scale** - Maintaining quality when adding characters | Medium | Rigorous character development process, quality benchmarks |
| **Cost Overruns** - LLM API costs exceed budget | Medium | Implement caching, optimize prompts, monitor costs closely |

### Medium-Risk Items

- **Historical Accuracy Challenges** - Balancing authentic voice with modern applicability
- **Regulatory Compliance** - AI ethics and content moderation requirements evolving
- **User Acquisition Cost** - May be higher than projected for niche philosophical audience
- **Technology Debt** - Rapid MVP development may require refactoring

### Key Assumptions

✓ **Market Demand**: Users value depth over entertainment in character AI  
✓ **Willingness to Pay**: Target users will pay $10-20/month for premium access  
✓ **LLM Capability**: Current LLMs can maintain character consistency with proper architecture  
✓ **Content Availability**: Sufficient public domain philosophical texts for multiple characters  
✓ **Team Capacity**: Current team can execute MVP in 2-week timeline  
✓ **Technology Stability**: Core dependencies (OpenAI API, ChromaDB, etc.) remain stable  

### Assumption Testing

- **Week 1**: Validate response quality with 10 test users
- **Week 2**: Test pricing with beta users ($5, $10, $20 tiers)
- **Week 4**: Measure actual LLM costs vs. projections
- **Week 6**: Survey users on depth vs. entertainment preference

---

## Dependencies

### External Dependencies

- **OpenAI API** - GPT-4 for response generation
- **ChromaDB** - Vector database for RAG system
- **PostgreSQL** - User data and analytics
- **Hosting Infrastructure** - Deployment platform (TBD)

### Internal Dependencies

- **Knowledge Base** - 303 semantic chunks from Meditations (✅ Complete)
- **Personality Model** - Big Five + HEXACO implementation (✅ Complete)
- **RAG Pipeline** - Hybrid retrieval system (✅ Complete)
- **Web Framework** - FastAPI backend (⏳ In Progress)

---

## Timeline

**Phase 1: MVP Completion** (Weeks 1-2)
- Week 1: Fix LLM integration, implement conversation memory
- Week 2: Build web interface, quality assurance implementation

**Phase 2: Production Ready** (Weeks 3-6)
- Weeks 3-4: Testing, optimization, bug fixes
- Weeks 5-6: Deploy, monitoring, user feedback integration

**Phase 3: Expansion** (Weeks 7-14)
- Weeks 7-10: Add 2nd character (Epictetus)
- Weeks 11-14: Mobile app development

---

## Stakeholder Communication

**Weekly Updates** - Progress, blockers, decisions needed  
**Bi-Weekly Demos** - Show working features to stakeholders  
**Monthly Reviews** - Metrics, learnings, strategy adjustments  

---

## Approval

This project brief serves as the foundation for development. Implementation should not begin until:

- [ ] Technical feasibility confirmed
- [ ] Resource allocation approved
- [ ] NFRs documented and accepted
- [ ] First scope cards defined
- [ ] Architecture decisions recorded

**Next Steps:** Review Non-Functional Requirements → Define Scope Cards → Architecture Design


