# Architecture Decision Records (ADRs) - Database Template

## Database Setup Instructions

### 1. Create Database in Notion
- Click "+ New" → "Database" → "Table"
- Name: "Architecture Decision Records (ADRs)"
- Description: "Architectural decisions with context, rationale, and consequences. Never edit existing ADRs; create new ones to supersede."

### 2. Database Properties (Schema)

| Property Name | Type | Options/Settings |
|--------------|------|------------------|
| **Title** | Title | Main field (e.g., "ADR-001: Use GPT-4 for Generation") |
| **Status** | Select | Options: Proposed, Accepted, Deprecated, Superseded |
| **Decision** | Text | Short (1 sentence summary of the decision) |
| **Context** | Text | Long (why this decision was needed) |
| **Consequences** | Text | Long (positive and negative impacts) |
| **Date** | Date | Decision date |
| **DRI** | Person | Decision Responsible Individual |
| **Buckets** | Multi-select | Options: Dialogue, Retrieval, Memory, Safety, (add more as needed) |
| **Review Date** | Date | When to revisit this decision |
| **Linked PRs/Issues** | URL | Link to GitHub PR or issue |
| **Alternatives Considered** | Text | Long (what other options were evaluated) |
| **Success Metrics** | Text | How to measure if this decision was right |

### 3. Recommended Views

**View 1: All ADRs (Default)**
- Sort: Date (Newest first)
- Filter: None
- Show: All properties

**View 2: Accepted Only**
- Filter: Status = "Accepted"
- Sort: Date (Newest first)

**View 3: Needs Review**
- Filter: Review Date ≤ Today
- Sort: Review Date (Oldest first)

**View 4: By Bucket**
- Group: Buckets
- Sort: Date (Newest first)

---

## Database Entries (Copy These Into Notion)

### ADR-001: Use GPT-4 + Prompting vs Fine-Tuning

**Status**: Accepted  
**Decision**: Use GPT-4 with personality-driven prompting instead of fine-tuning a custom model  
**Date**: October 27, 2025  
**DRI**: AI/ML Lead  
**Buckets**: Dialogue, Retrieval  
**Review Date**: January 27, 2026 (90 days)  

**Context**:
Marcus AI needs high-quality, authentic Stoic responses. We had to decide between:
1. Fine-tuning a smaller model (GPT-3.5, Llama) on Marcus's writings
2. Using GPT-4/Claude with advanced prompting

Fine-tuning would require significant training data (Marcus's Meditations is only ~80K words), expensive compute, and ongoing maintenance. GPT-4 is already excellent at philosophical reasoning and can be guided via system prompts.

**Consequences**:

✅ **Positive**:
- Faster to market (no training pipeline needed)
- Higher quality responses (GPT-4/Claude already excel at nuanced reasoning)
- Flexible (can adjust prompts immediately)
- Cost-effective: $0.08/response with caching
- Can switch models easily (Claude vs GPT-4)

❌ **Negative**:
- Ongoing API costs (vs one-time training cost)
- Dependency on external providers (OpenAI/Anthropic)
- Requires careful prompt engineering
- May not capture subtle stylistic nuances of Marcus

**Alternatives Considered**:
1. **Fine-tune GPT-3.5**: Rejected - Limited by training data quantity
2. **Fine-tune open-source LLM (Llama)**: Rejected - Compute cost, maintenance burden
3. **Use OpenAI Assistants API**: Rejected - Black box, less control

**Success Metrics**:
- Response quality ≥4.5/5 from philosophy experts
- Cost ≤$0.10 per conversation
- User satisfaction "Feels like Marcus" ≥4/5

**Linked PRs/Issues**: `/docs/planning/adr/001-use-gpt4-for-generation.md`

---

### ADR-002: Implement Hybrid RAG Architecture

**Status**: Accepted  
**Decision**: Combine semantic search + BM25 + cross-encoder reranking for 89% accuracy  
**Date**: October 27, 2025  
**DRI**: AI/ML Lead  
**Buckets**: Retrieval  
**Review Date**: January 27, 2026 (90 days after 30 days production)  

**Context**:
Retrieval quality directly impacts response authenticity. Testing showed:
- Semantic-only: 72% accuracy (misses keyword-specific queries)
- BM25-only: 68% accuracy (misses conceptual queries)
- Hybrid + reranking: 89% accuracy (best of both)

Requirements: ≥85% accuracy, P95 ≤300ms latency, support diverse query types (philosophical + keyword searches).

**Consequences**:

✅ **Positive**:
- High accuracy: 89% vs 72% (semantic-only)
- Handles diverse queries: "What did Marcus say about X?" AND "How do I handle stress?"
- Within latency budget: 285ms P95
- Explainable: Can see which method found each passage
- Flexible: Can tune weights between semantic/BM25

❌ **Negative**:
- Complexity: 3 components vs 1 (semantic + BM25 + reranker)
- More dependencies: ChromaDB, rank-bm25, sentence-transformers
- Memory: ~500MB (BM25 index + embedding model)
- Tuning: More hyperparameters to manage

**Alternatives Considered**:
1. **Semantic search only**: Rejected - 72% accuracy too low
2. **BM25 only**: Rejected - 68% accuracy, poor for conceptual queries
3. **LLM-based retrieval**: Rejected - Adds 500-1000ms latency, costs money
4. **Graph-based retrieval**: Rejected - Requires manual graph construction, unproven benefit

**Success Metrics**:
- Retrieval accuracy ≥85% on 50-query test set (currently 89%)
- P95 latency ≤300ms (currently 285ms)
- Cache hit rate ≥20% after 24 hours

**Linked PRs/Issues**: `/docs/planning/adr/002-hybrid-rag-architecture.md`

---

### ADR-003: PostgreSQL + ChromaDB Dual Storage

**Status**: Accepted  
**Decision**: Use PostgreSQL for structured data + ChromaDB for vectors (not single DB)  
**Date**: October 27, 2025  
**DRI**: Engineering Lead  
**Buckets**: Memory, Retrieval  
**Review Date**: December 27, 2025 (after Phase 2 production launch)  

**Context**:
Need to store:
- Structured data: Users, conversations, messages, profiles (relational)
- Vector embeddings: 701 semantic chunks with 384-dim vectors (similarity search)

Options: Single database (Postgres with pgvector) vs specialized databases.

**Consequences**:

✅ **Positive**:
- Best-of-breed: PostgreSQL excels at ACID, ChromaDB excels at vector search
- Flexibility: Can swap ChromaDB for Pinecone/Weaviate without affecting user data
- Performance: ChromaDB optimized for cosine similarity, faster than pgvector
- Scalability: Scale storage and vectors independently

❌ **Negative**:
- Operational complexity: 2 databases to maintain
- Data consistency: Must ensure user data + embeddings stay in sync
- Deployment: More moving parts (Postgres + ChromaDB containers)

**Alternatives Considered**:
1. **Postgres + pgvector (single DB)**: Rejected - pgvector slower for large-scale similarity search
2. **MongoDB + vector search**: Rejected - Less mature vector capabilities
3. **Supabase (Postgres + pgvector as service)**: Future consideration for Phase 2

**Success Metrics**:
- Vector search P95 ≤300ms (ChromaDB)
- User data queries P95 ≤50ms (PostgreSQL)
- Zero data consistency issues in production

**Linked PRs/Issues**: `/docs/planning/adr/003-postgresql-chromadb-storage.md`

---

### ADR-004: JWT Authentication

**Status**: Accepted  
**Decision**: Use stateless JWT tokens instead of session-based authentication  
**Date**: October 27, 2025  
**DRI**: Engineering Lead  
**Buckets**: Safety, Dialogue  
**Review Date**: December 27, 2025 (after Phase 2)  

**Context**:
Phase 2 requires user authentication for personalized conversations. Need to choose between:
- Session-based auth (store sessions in Redis/database)
- JWT tokens (stateless, no server-side storage)

**Consequences**:

✅ **Positive**:
- Stateless: No session storage needed, scales horizontally
- Fast: Auth check <10ms (just verify signature)
- Flexible: Can embed user metadata in token
- Standard: Well-understood, mature libraries

❌ **Negative**:
- Cannot revoke: Token valid until expiry (mitigate with short TTL)
- Larger payload: JWT sent with every request (~500 bytes)
- Secret management: Must protect JWT signing key

**Alternatives Considered**:
1. **Session-based (Redis)**: Rejected - Adds state, harder to scale
2. **OAuth2 only**: Rejected - Overkill for Phase 1, adds complexity

**Success Metrics**:
- Auth check latency P95 <10ms
- Zero token leaks (monitor for suspicious activity)
- Token refresh working smoothly (24h access, 30d refresh)

**Linked PRs/Issues**: `/docs/planning/adr/004-jwt-authentication.md`

---

### ADR-005: Big Five + HEXACO Personality Framework

**Status**: Accepted  
**Decision**: Use scientifically validated Big Five + HEXACO + custom voice params for personality  
**Date**: October 27, 2025  
**DRI**: AI/ML Lead  
**Buckets**: Dialogue  
**Review Date**: January 27, 2026 (after 60 days production)  

**Context**:
Marcus AI's core differentiator is authentic character embodiment. Need a personality framework that:
1. Creates consistent voice across conversations
2. Is grounded in psychology (not arbitrary)
3. Translates to LLM prompts effectively
4. Scales to multiple characters

**Consequences**:

✅ **Positive**:
- Scientific rigor: Big Five is most validated personality model
- Consistency: Quantified traits (0-1 scale) → predictable responses
- Scalability: Same framework for Epictetus, Seneca, etc.
- Nuance: Multi-dimensional (not flat stereotypes)
- Tunable: Can adjust traits based on user feedback
- Explainable: Team can articulate why Marcus responds a certain way

❌ **Negative**:
- Complexity: Many parameters to define per character
- Research burden: Must research each figure's psychology deeply
- Not perfect: Real people more complex than models
- Subjectivity: Some trait assignments are interpretive

**Alternatives Considered**:
1. **Myers-Briggs (MBTI)**: Rejected - Not scientifically validated
2. **Enneagram**: Rejected - No empirical basis, mystical origins
3. **Custom traits (ad hoc)**: Rejected - Reinventing the wheel, inconsistent
4. **LLM-only (no explicit model)**: Rejected - Inconsistent, not tunable

**Success Metrics**:
- Personality consistency score ≥0.90 (automated formality/wisdom checks)
- Expert rating ≥4.5/5 for authenticity (10 philosophy professors)
- User satisfaction "Feels like Marcus" ≥4/5

**Linked PRs/Issues**: `/docs/planning/adr/005-personality-modeling-framework.md`

---

### ADR-006: Event Sourcing for Production Dashboard

**Status**: Accepted  
**Decision**: Use event sourcing (SQLite WAL) for stateless, restart-safe dashboard  
**Date**: October 22, 2025  
**DRI**: Engineering Lead  
**Buckets**: Memory  
**Review Date**: November 22, 2025 (30 days after initial deployment)  

**Context**:
Production dashboard needs to survive restarts without losing metrics. Traditional approach would use in-memory state (lost on crash) or complex state management.

Event sourcing stores all state changes as immutable events. Current state = replay(all events). This makes the system restart-safe and provides complete audit trail.

**Consequences**:

✅ **Positive**:
- Restart-safe: Dashboard survives kills/restarts
- Complete audit trail: Every query, response, error logged
- Stateless UI: No complex state synchronization
- CQRS: Separate write (SQLite) and read (Parquet) paths for performance
- Debuggable: Can replay events to reproduce any state

❌ **Negative**:
- Complexity: Event sourcing has learning curve
- Storage growth: Events accumulate (mitigated by 90-day retention)
- Query performance: Must aggregate events for metrics (mitigated by Parquet caching)

**Alternatives Considered**:
1. **In-memory state**: Rejected - Lost on restart
2. **Traditional database with state updates**: Rejected - Loses audit trail
3. **External state store (Redis)**: Rejected - Adds dependency, overkill for Phase 1

**Success Metrics**:
- Dashboard restart < 5 seconds (rehydration from events)
- Event write latency P95 <50ms (currently 8ms)
- Zero data loss after restarts
- Storage growth <100KB/day

**Linked PRs/Issues**: `tools/production_dashboard/`, `docs/architecture/PRODUCTION_DASHBOARD.md`

---

### ADR-007: Streamlit for Production Dashboard UI

**Status**: Accepted  
**Decision**: Use Streamlit instead of custom React frontend for Phase 1  
**Date**: October 22, 2025  
**DRI**: Engineering Lead  
**Buckets**: Dialogue  
**Review Date**: December 22, 2025 (after Phase 2 launch)  

**Context**:
Phase 1 needs production monitoring UI. Options:
1. Custom React/Next.js frontend (full-featured, beautiful)
2. Streamlit (Python-native, rapid development)
3. Simple Flask + templates (minimal)

**Consequences**:

✅ **Positive**:
- Rapid development: Built dashboard in 2 days vs 2 weeks for React
- Python-native: Integrates seamlessly with backend (no API needed)
- Good-enough UX: Sufficient for internal/early users
- Low maintenance: No separate frontend deployment
- Iteration speed: Change UI with pure Python

❌ **Negative**:
- Limited customization: Streamlit's component library is constraining
- Performance: Reruns entire script on interaction (vs React's granular updates)
- Not production-grade: Would rebuild in React for large-scale consumer product

**Alternatives Considered**:
1. **React + Next.js**: Rejected for Phase 1 - Too slow to build, overkill
2. **Flask + Jinja templates**: Rejected - More work than Streamlit, less polished
3. **Dash (Plotly)**: Considered - Similar to Streamlit, went with Streamlit for simplicity

**Success Metrics**:
- Dashboard load time <2s
- Team uses daily for monitoring
- Zero blockers for Phase 1 launch

**Linked PRs/Issues**: `tools/production_dashboard/app.py`

---

## Notes for Database Maintenance

### Adding New ADRs
1. Always increment number (ADR-008, ADR-009, etc.)
2. Never edit existing ADRs (create new one to supersede)
3. Link new ADR to superseded one if replacing a decision
4. Update affected bucket pages to reference new ADR

### Review Cadence
- Monthly: Check "Needs Review" view
- After major milestones: Review all Phase-related ADRs
- When decision proves wrong: Create superseding ADR with learnings

### Linking Strategy
- Always link ADRs to affected Buckets (use multi-select)
- Link experiments that led to ADRs (in Experiments database)
- Link tasks implementing ADRs (in Tasks database)
- Link to full markdown files in `/docs/planning/adr/` for complete context

---

**Database Created**: October 30, 2025  
**Template Version**: 1.0  
**Total ADRs**: 7 (5 migrated + 2 new starters)


