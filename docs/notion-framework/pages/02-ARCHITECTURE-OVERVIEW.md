# Architecture Overview

## High-Level System Diagram

```
┌──────────────────────────────────────────────────────────────────────┐
│                           USER LAYER                                  │
│  ┌────────────────────────────────────────────────────────────────┐  │
│  │  User Query: "How should I deal with stress at work?"          │  │
│  │  Interface: Streamlit Dashboard / API (future)                 │  │
│  └──────────────────────────────────────────────────────────────────┘  │
└────────────────────────────┬─────────────────────────────────────────┘
                             │
┌────────────────────────────▼─────────────────────────────────────────┐
│                     ORCHESTRATION LAYER                               │
│  ┌────────────────────────────────────────────────────────────────┐  │
│  │  UnifiedReasoningEngine.ask(query)                             │  │
│  │  • Coordinates: Dialogue + Retrieval + Memory + Safety         │  │
│  │  • Query → Context → Personality → Model → Prompt → Response   │  │
│  └────────────────────────────────────────────────────────────────┘  │
└────────────┬──────────────┬──────────────┬──────────────┬────────────┘
             │              │              │              │
    ┌────────▼────┐ ┌──────▼──────┐ ┌────▼─────┐ ┌─────▼──────┐
    │  DIALOGUE   │ │  RETRIEVAL  │ │  MEMORY  │ │   SAFETY   │
    │  Bucket     │ │  Bucket     │ │  Bucket  │ │   Bucket   │
    ├─────────────┤ ├─────────────┤ ├──────────┤ ├────────────┤
    │• Model      │ │• Semantic   │ │• Event   │ │• Input     │
    │  routing    │ │  search     │ │  store   │ │  validation│
    │• Personality│ │• BM25       │ │• SQLite  │ │• Rate      │
    │  system     │ │  keyword    │ │  WAL     │ │  limiting  │
    │• Prompt     │ │• Cross-     │ │• Parquet │ │• PII       │
    │  builder    │ │  encoder    │ │  analytics│ │  detection │
    │• Claude/    │ │  reranking  │ │• Backup  │ │• Output    │
    │  GPT-4/     │ │• 701 chunks │ │  /restore│ │  filtering │
    │  Ollama     │ │• ChromaDB   │ │          │ │            │
    └──────┬──────┘ └──────┬──────┘ └────┬─────┘ └─────┬──────┘
           │               │              │             │
           └───────────────┴──────────────┴─────────────┘
                           │
           ┌───────────────▼───────────────┐
           │      STORAGE LAYER             │
           ├────────────────────────────────┤
           │• ChromaDB (vectors)            │
           │• PostgreSQL (users, convos)    │
           │• SQLite WAL (events)           │
           │• Parquet (analytics)           │
           └────────────────────────────────┘
                           │
           ┌───────────────▼───────────────┐
           │   EXTERNAL SERVICES            │
           ├────────────────────────────────┤
           │• OpenAI API (GPT-4)            │
           │• Anthropic API (Claude)        │
           │• Ollama (local LLM)            │
           └────────────────────────────────┘
```

---

## Component Flow Narrative

### Typical Query Processing (8 Steps)

**User Query**: "How should I handle stress at work?"

**Step 1: Input Validation** (Safety Bucket)
- Validate query length (≤500 chars)
- Check rate limits (60 req/min per user)
- Detect prompt injection attempts
- **Latency**: <10ms

**Step 2: Hybrid Retrieval** (Retrieval Bucket)
- **2a. Semantic Search**: Embed query with sentence-transformers → ChromaDB search → top 10 by cosine similarity
- **2b. BM25 Search**: Tokenize query → BM25 scoring on 701 chunks → top 10 by keyword relevance
- **2c. Merge**: Combine + deduplicate → ~15 unique candidates
- **2d. Rerank**: Cross-encoder scores all 15 → return top 3 passages
- **Latency**: 285ms P95 (semantic 80ms + BM25 50ms + rerank 100ms)

**Step 3: Personality Influence** (Dialogue Bucket)
- Load Marcus Aurelius personality from `characters/marcus_aurelius.yaml`
- Apply Big Five traits (Openness=85, Conscientiousness=95, Extraversion=40, Agreeableness=70, Neuroticism=35)
- Calculate tone: ["reflective", "measured", "practical"]
- Calculate temperature: 0.4 (high conscientiousness → lower temp)
- Select strategies: ["control_dichotomy", "practical_wisdom"]
- **Latency**: <50ms

**Step 4: Model Routing** (Dialogue Bucket)
- Classify query type: "stress at work" → **practical** (has "how" + "work")
- Routing decision: Practical → **GPT-4** (better for actionable advice)
- Fallback: If GPT-4 unavailable → Claude → Ollama
- **Latency**: <5ms

**Step 5: Prompt Construction** (Dialogue Bucket)
- Combine 5 layers:
  1. System prompt (personality identity)
  2. Vocabulary guidance (classical Stoic terms)
  3. Context (top 3 passages from retrieval)
  4. Personality guidance (tone, strategies, constraints)
  5. User question
- **Total prompt**: ~6000 characters
- **Latency**: <10ms

**Step 6: LLM Generation** (External Service)
- Call GPT-4 API with personality-tuned prompt
- Temperature: 0.4 (from personality influence)
- Max tokens: 1024
- **Latency**: 1-4s (varies by model, load)

**Step 7: Output Filtering** (Safety Bucket)
- Check for harmful content (none expected from GPT-4)
- Detect and redact PII (emails, phone numbers)
- Add disclaimers if needed (medical/legal advice)
- **Latency**: <10ms

**Step 8: Event Logging** (Memory Bucket)
- Create domain event: `query_executed`
- Store: {query, response, model, latency_ms, passages, timestamp}
- Write to SQLite WAL (ACID transaction)
- Export to Parquet (analytics, optional async)
- **Latency**: <50ms (synchronous write), analytics async

**Total P95 Latency**: <2s (budget breakdown: 10ms + 285ms + 50ms + 5ms + 10ms + 1500ms + 10ms + 50ms = ~1.9s)

---

## Key Architectural Decisions (ADRs)

| ADR | Decision | Rationale | Status |
|-----|----------|-----------|--------|
| **ADR-001** | Use GPT-4 + prompting (not fine-tuning) | Faster to market, higher quality, cost $0.08/response | ✅ Accepted |
| **ADR-002** | Hybrid RAG (semantic + BM25 + reranking) | 89% accuracy vs 72% semantic-only | ✅ Accepted |
| **ADR-003** | PostgreSQL + ChromaDB (dual storage) | Best-of-breed: ACID + fast vectors | ✅ Accepted |
| **ADR-004** | JWT tokens (stateless auth) | Scalable, <10ms auth check | ✅ Accepted |
| **ADR-005** | Big Five + HEXACO personality framework | Scientific rigor + practical implementation | ✅ Accepted |
| **ADR-006** | Event sourcing for dashboard | Stateless, restart-safe, complete audit trail | ✅ Accepted |
| **ADR-007** | Streamlit UI for Phase 1 | Rapid development, Python-native | ✅ Accepted |

[Link each ADR to full entry in ADRs database]

---

## Technology Stack

| Layer | Technology | Purpose | Version |
|-------|-----------|---------|---------|
| **UI** | Streamlit | Production dashboard (Phase 1) | 1.28+ |
| **Backend** | Python | Core application logic | 3.9+ |
| **LLMs** | GPT-4, Claude, Ollama | Response generation | GPT-4-turbo, Claude-3 |
| **Embeddings** | sentence-transformers | Semantic search (all-MiniLM-L6-v2) | 2.2+ |
| **Vector DB** | ChromaDB | 701 chunks, cosine similarity | 0.4+ |
| **Relational DB** | PostgreSQL | Users, conversations, profiles | 15+ |
| **Event Store** | SQLite | Immutable event log (WAL mode) | 3.37+ |
| **Analytics** | DuckDB + Parquet | Fast columnar aggregations | 0.9+ |
| **Orchestration** | Custom Python | Model routing, RAG coordination | N/A |
| **Keyword Search** | rank-bm25 | BM25 algorithm for sparse retrieval | 0.2+ |
| **Reranker** | cross-encoder | ms-marco-MiniLM-L-6-v2 | N/A |

---

## Integration Points

### 1. Frontend ↔ Backend
- **Current**: Streamlit UI calls `UnifiedReasoningEngine.ask(query)` directly (same process)
- **Future (Phase 2)**: REST API (FastAPI) with JWT authentication
- **Protocol**: Python function call (Phase 1) → HTTP/JSON (Phase 2)

### 2. Backend ↔ LLM APIs
- **OpenAI API**: HTTPS POST to `https://api.openai.com/v1/chat/completions`
- **Anthropic API**: HTTPS POST to `https://api.anthropic.com/v1/messages`
- **Ollama**: HTTP POST to local `http://localhost:11434/api/generate`
- **Auth**: API keys via environment variables (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`)

### 3. Backend ↔ ChromaDB
- **Client**: `chromadb.PersistentClient(path="./data/chroma_db")`
- **Protocol**: Direct Python library call (local, in-process)
- **Operations**: `collection.query(query_texts=[query], n_results=10)`

### 4. Backend ↔ PostgreSQL
- **Client**: `psycopg2` or `SQLAlchemy` (Phase 2)
- **Connection**: `postgresql://marcus:password@localhost:5432/marcus_ai`
- **Purpose**: User accounts, conversation history, profiles

### 5. Dashboard ↔ Event Store
- **Mode**: Read-only queries for metrics
- **Connection**: SQLite connection (`sqlite3.connect("data/production/events.db")`)
- **Operations**: Aggregate queries (count, P95 latency, success rate)
- **Rehydration**: On startup, replay events to rebuild state

---

## Failure Modes & Mitigations

| Failure Scenario | Impact | Likelihood | Mitigation |
|-----------------|--------|-----------|-----------|
| **LLM API down** (OpenAI/Anthropic) | No responses generated | Medium | Multi-model fallback: Claude → GPT-4 → Ollama (local) |
| **ChromaDB corruption** | No retrieval, empty context | Low | Daily backups, rebuild from `semantic_chunks.json` (5 min) |
| **PostgreSQL unavailable** | No user data (Phase 2) | Low | Read replicas, automated failover, degraded mode (no auth) |
| **Event store full** (SQLite disk space) | Logging stops | Low | Retention policy (90 days), auto-archive to Parquet, alerts |
| **Rate limit exceeded** (LLM APIs) | Throttled requests | Medium | Queue requests, retry with backoff, cache common queries |
| **Streamlit crash** | Dashboard unavailable | Medium | Restart-safe design (event sourcing), systemd auto-restart |
| **Prompt injection attack** | Malicious behavior | Low | Input validation, output filtering, content safety checks |

---

## Observability

### Metrics (Prometheus/Custom)

| Metric | Type | Purpose | Target |
|--------|------|---------|--------|
| `rag.retrieval_latency_ms` | Histogram | RAG performance | P95 ≤300ms |
| `llm.generation_latency_ms` | Histogram (by model) | LLM performance | P95 ≤2s |
| `query.success_rate` | Gauge | System reliability | ≥95% |
| `event_store.write_latency_ms` | Histogram | Storage performance | P95 <50ms |
| `dialogue.routing_decision` | Counter (by model) | Model usage distribution | Monitor balance |
| `safety.rate_limit_hit` | Counter | Abuse detection | Alert if spike |
| `rag.cache_hit_rate` | Gauge | Cache effectiveness | Target ≥20% |

### Logs (Structured JSON)

**Log Levels**:
- **DEBUG**: Development only (includes prompts, full events)
- **INFO**: Production (query start/end, model routing, major steps)
- **WARN**: Degraded mode (fallback triggered, slow query >3s)
- **ERROR**: Failures (API errors, database errors, exceptions)

**Key Log Events**:
- `query_started`: {query_id, query_hash, timestamp}
- `retrieval_complete`: {query_id, num_passages, latency_ms}
- `model_routed`: {query_id, selected_model, rationale}
- `llm_called`: {query_id, model, prompt_length, temperature}
- `query_completed`: {query_id, total_latency_ms, success}

### Dashboards

**Current (Streamlit - Phase 1)**:
- **Overview**: Key metrics, model usage pie chart, recent activity table
- **Query Testing**: Live query execution with pipeline visualization
- **Metrics & Analytics**: P50/P95/P99 latency charts, success rate over time
- **System Health**: Repository status, ChromaDB status, event store size
- **Data Management**: Export/import/backup functions
- **Event Explorer**: Browse raw event log, filter by type/date

**Future (Grafana - Phase 2)**:
- Time-series dashboards for all metrics
- Alerting (PagerDuty/Slack) for SLO violations
- Custom queries and ad-hoc analysis
- Multi-environment view (dev/staging/prod)

---

## Service Level Objectives (SLOs)

### Phase 1 (MVP)

| Objective | Target | Current | Status |
|-----------|--------|---------|--------|
| **Response Latency** (P95) | ≤2s | ~1.8s | ✅ Meets |
| **RAG Accuracy** | ≥85% | 89% | ✅ Exceeds |
| **Success Rate** | ≥95% | 98% | ✅ Exceeds |

### Phase 2 (Production)

| Objective | Target | Measurement |
|-----------|--------|-------------|
| **Availability** | 99.5% monthly uptime | <3.6 hours downtime/month |
| **Response Latency** (P95) | ≤2s | Measure end-to-end |
| **Error Rate** | <5% | 5xx errors + LLM failures |
| **Mean Time to Detect** (MTTD) | <5 minutes | Alert fired → team notified |
| **Mean Time to Repair** (MTTR) | <15 minutes | Incident detected → resolved |

---

## Performance Budget (Latency Breakdown)

| Component | Budget (P95) | Current | Headroom |
|-----------|-------------|---------|----------|
| Input validation | 10ms | ~5ms | ✅ 5ms |
| RAG retrieval (hybrid) | 300ms | 285ms | ✅ 15ms |
| Personality influence | 50ms | ~20ms | ✅ 30ms |
| Model routing | 5ms | <5ms | ✅ OK |
| Prompt construction | 10ms | ~5ms | ✅ 5ms |
| **LLM generation** | **1500ms** | **1200-1800ms** | ✅ Variable |
| Output filtering | 10ms | ~5ms | ✅ 5ms |
| Event logging | 50ms | 8ms | ✅ 42ms |
| **Total** | **2000ms** | **~1800ms** | ✅ 200ms |

**Bottleneck**: LLM generation (60-75% of total latency)  
**Optimization opportunities**: Caching (20% hit rate), streaming responses (Phase 2)

---

## Security & Compliance

### Authentication (Phase 2)
- JWT tokens (ADR-004): 24h access token, 30d refresh token
- bcrypt password hashing (cost factor 12)
- TLS 1.3 for all API communication

### Data Protection
- **PII Detection**: Emails, phone numbers, SSNs redacted from logs
- **Data Retention**: Query logs 90 days, analytics indefinite (aggregated only)
- **Encryption**: At rest (database encryption), in transit (TLS)

### Rate Limiting (Phase 2)
- Authenticated users: 60 req/min
- Unauthenticated: 10 req/min
- IP-based for unauthenticated, user-based for authenticated

---

## Deployment Architecture

### Phase 1 (Current)
- **Single Server**: MacBook Pro / Linux server
- **Components**: Streamlit + Python backend + ChromaDB + SQLite (all local)
- **Deployment**: Manual (`streamlit run tools/production_dashboard/app.py`)

### Phase 2 (Planned)
```
┌─────────────────┐
│   Load Balancer │ (HTTPS, TLS termination)
└────────┬────────┘
         │
    ┌────▼─────┬─────────────┬──────────────┐
    │          │             │              │
┌───▼────┐ ┌──▼──────┐ ┌────▼─────┐ ┌─────▼──────┐
│Backend │ │Backend  │ │Backend   │ │ Backend    │
│Instance│ │Instance │ │Instance  │ │ Instance   │
│   #1   │ │   #2    │ │   #3     │ │    #4      │
└────┬───┘ └────┬────┘ └────┬─────┘ └──────┬─────┘
     └──────────┴───────────┴───────────────┘
                    │
         ┌──────────┴──────────┐
         │                     │
    ┌────▼────┐         ┌─────▼──────┐
    │PostgreSQL│        │  ChromaDB  │
    │ (Primary)│        │  (Sharded) │
    └────┬────┘         └────────────┘
         │
    ┌────▼────┐
    │PostgreSQL│
    │ (Replica)│
    └─────────┘
```

---

## Code Locations

| Component | File Path |
|-----------|-----------|
| **Orchestration** | `src/core/reasoning_engine.py` |
| **Dialogue Bucket** | `src/core/personality.py`, routing logic in reasoning_engine |
| **Retrieval Bucket** | `src/core/rag_system.py`, `tools/etl_pipeline/` |
| **Memory Bucket** | `tools/production_dashboard/infrastructure/`, `src/database/` |
| **Safety Bucket** | (Future: `src/integrations/safety.py`) |
| **Production Dashboard** | `tools/production_dashboard/app.py` |
| **Character Profiles** | `characters/marcus_aurelius.yaml` |
| **Knowledge Base** | `data/knowledge_base/semantic_chunks.json` (701 chunks) |

---

## Related Documentation

### In This Notion Workspace
- **Home** → [Link to Home page]
- **ADRs** → [Link to ADRs database]
- **Buckets**: [Dialogue] | [Retrieval] | [Memory] | [Safety]
- **Milestones** → [Link to Milestones database]

### In Repository (`/docs`)
- Full architecture: `/docs/architecture/ARCHITECTURE.md`
- Production dashboard: `/docs/architecture/PRODUCTION_DASHBOARD.md`
- Database setup: `/docs/DATABASE_SETUP_GUIDE.md`
- Quickstart: `/QUICKSTART.md`
- Planning (ADRs, scope cards): `/docs/planning/`

---

## Global Metadata

**Owner (DRI)**: Engineering Lead  
**Stakeholders**: Product Owner, AI/ML Lead, DevOps, QA  
**Status**: ✅ Active (Phase 1 MVP in progress)  
**Last Updated**: October 30, 2025  
**Next Review**: November 30, 2025 (monthly architecture review)  
**Related Buckets**: All (Dialogue, Retrieval, Memory, Safety)  
**Related ADRs**: ADR-001, ADR-002, ADR-003, ADR-005, ADR-006, ADR-007  

**What Changed (Last 3)**:
- **Oct 30, 2025**: Architecture overview created for Notion with system diagram, flow, tech stack
- **Oct 27, 2025**: 7 core ADRs finalized, architecture solidified for Phase 1
- **Oct 22, 2025**: Event sourcing pattern implemented for production dashboard

---

**Document Version**: 1.0  
**Template**: Notion Framework Architecture Page  
**Diagram Note**: Insert visual system diagram in Notion using draw.io, Lucidchart, or Excalidraw


