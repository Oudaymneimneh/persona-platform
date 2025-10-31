# Marcus AI - Project Home 🏛️

## Mission

Build an authentic AI embodiment of Marcus Aurelius through advanced RAG, personality-driven reasoning, and multi-model orchestration. Deliver philosophically grounded wisdom that feels genuinely Stoic.

**Core Value Proposition**: Unlike generic character AIs that lack depth, Marcus AI combines scientific personality modeling (Big Five + HEXACO) with hybrid RAG retrieval to create responses that are both philosophically authentic and contextually grounded.

---

## Vision (Next 6 Months)

- **Production-Ready System**: 95%+ success rate, <2s response time (P95)
- **Retrieval Excellence**: Hybrid RAG achieving 89% accuracy on philosophical queries
- **Full Observability**: Event-sourced production dashboard with complete audit trail
- **Scalable Foundation**: Architecture proven for multi-character expansion (Epictetus, Seneca)
- **Real Impact**: 10K+ user conversations delivering authentic Stoic guidance

---

## Current Objectives (Phase 1 MVP - Active)

1. **RAG Optimization**: Hybrid retrieval (semantic + BM25 + cross-encoder reranking) achieving 89% accuracy vs 72% for semantic-only
2. **Personality System**: Big Five + HEXACO framework creating consistent Marcus voice across all interactions
3. **Production Dashboard**: Event-sourced monitoring with SQLite WAL + Parquet analytics for stateless operation
4. **Multi-Model Routing**: Intelligent Claude/GPT-4/Ollama selection based on query type (philosophical vs practical)
5. **Testing Framework**: Comprehensive unit/integration tests for core components with quality gates

---

## In Scope (Phase 1)

✅ **Marcus Aurelius personality** (single character - Meditations as source)  
✅ **701 semantic chunks** from Meditations (deduplicated, enriched with metadata)  
✅ **Hybrid RAG** (semantic search + BM25 keyword + cross-encoder reranking)  
✅ **GPT-4 + Claude + Ollama** with intelligent routing based on query classification  
✅ **Event-sourced dashboard** (Streamlit UI, SQLite event store, DuckDB analytics)  
✅ **PostgreSQL + ChromaDB** dual storage (ACID + fast vectors)  
✅ **JWT authentication** foundation (stateless tokens, 24h access + 30d refresh)  

---

## Out of Scope (Phase 1)

❌ **Multiple characters** → Phase 2 (Epictetus, Seneca)  
❌ **Mobile app** → Phase 3  
❌ **Voice interface** → Phase 3  
❌ **Real-time streaming** → Phase 2  
❌ **Therapy/medical advice** features (ethical boundary)  
❌ **Multi-language support** → Phase 3  

---

## Core Team

| Role | Responsibilities | Current DRI |
|------|------------------|-------------|
| **Product Owner** | Vision, roadmap, priorities, stakeholder management | [Name TBD] |
| **Engineering Lead** | Architecture, implementation, technical decisions | [Name TBD] |
| **AI/ML Lead** | Models, RAG optimization, personality tuning, evaluation | [Name TBD] |
| **DevOps** | Production deployment, monitoring, infrastructure | [Name TBD] |
| **QA/Testing** | Test strategy, quality gates, evaluation | [Name TBD] |

---

## Quick Links

### Core Documentation
- **Architecture Overview** → [Link to Architecture page]
- **Architecture Decision Records (ADRs)** → [Link to ADRs database]
- **Milestones & Roadmap** → [Link to Milestones database]
- **Tasks Index** → [Link to Tasks database]
- **Experiments & Evaluations** → [Link to Experiments database]

### System Modules (Buckets)
- **Dialogue Bucket** (Routing & Turn Management) → [Link to Dialogue page]
- **Retrieval Bucket** (Hybrid RAG System) → [Link to Retrieval page]
- **Memory Bucket** (Event Sourcing & Storage) → [Link to Memory page]
- **Safety Bucket** (Filters & Limits) → [Link to Safety page]

### Code & Repository
- **GitHub Repository** → [Your GitHub URL]
- **Main README** → `/README.md`
- **Quickstart Guide** → `/QUICKSTART.md`
- **Architecture Docs** → `/docs/architecture/ARCHITECTURE.md`
- **Planning Docs** → `/docs/planning/`

### Running the System
```bash
# Production Dashboard
streamlit run tools/production_dashboard/app.py

# Quick Backend Demo
python examples/quick_backend_demo.py

# Interactive Example
python examples/example.py
```

---

## What's New (Last 3 Changes)

- **Oct 30, 2025**: Created Notion documentation framework (Phase 1 MVP) with 6 pages, 4 databases, pre-filled content
- **Oct 27, 2025**: Completed 5 core ADRs (GPT-4 strategy, Hybrid RAG, Storage architecture, JWT auth, Personality framework)
- **Oct 22, 2025**: Production dashboard with event sourcing deployed (SQLite WAL + Parquet analytics, restart-safe)

---

## Key Metrics Dashboard

### Current Performance (As of Oct 30, 2025)

| Metric | Target | Current | Status |
|--------|--------|---------|--------|
| **RAG Retrieval Accuracy** | ≥85% | 89% | ✅ Exceeds |
| **Response Latency (P95)** | ≤2s | ~1.8s | ✅ Meets |
| **Success Rate** | ≥95% | 98% | ✅ Exceeds |
| **Event Store Write Latency** | <50ms | 8ms (P95) | ✅ Exceeds |
| **Knowledge Base Size** | N/A | 701 chunks (5.9MB) | ℹ️ Stable |

### Technology Stack Summary

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **UI** | Streamlit | Production dashboard (Phase 1) |
| **LLMs** | GPT-4, Claude, Ollama | Response generation with routing |
| **RAG** | ChromaDB + BM25 + Cross-Encoder | Hybrid retrieval (89% accuracy) |
| **Storage** | PostgreSQL + SQLite WAL | User data + event store |
| **Analytics** | DuckDB + Parquet | Fast columnar queries |

---

## Database Views

### 📋 Recent ADRs
[Linked view: ADRs database, filtered by Date DESC, limit 5]

### 🎯 Active Milestones
[Linked view: Milestones database, filtered by Status = "In Progress"]

### ⚡ This Week's Tasks
[Linked view: Tasks database, filtered by Due Date = This Week, sorted by Priority]

### 🧪 Running Experiments
[Linked view: Experiments database, filtered by Status = "Running"]

---

## Risks & Assumptions

### Key Risks (Top 3)

1. **LLM API Reliability**: Dependency on OpenAI/Anthropic APIs
   - *Mitigation*: Multi-model fallback (Claude → GPT-4 → Ollama)

2. **Cost Scaling**: LLM costs grow linearly with usage
   - *Mitigation*: Target $0.08/response, caching (20% hit rate)

3. **Personality Consistency**: Different models (Claude vs GPT-4) may diverge in style
   - *Mitigation*: Automated scoring (≥0.90 consistency), A/B testing

### Key Assumptions

1. 701 semantic chunks from Meditations are sufficient for Phase 1
2. Users will accept 1-2s latency for thoughtful responses
3. Single-character MVP validates architecture before multi-character expansion

---

## Roadmap Snapshot

### ✅ Phase 0: Pre-Development (COMPLETE)
- Research, planning, 5 core ADRs, architecture design
- Duration: Oct 1-27, 2025

### 🔄 Phase 1: MVP Development (IN PROGRESS)
- Core system with Marcus Aurelius, hybrid RAG, production dashboard
- Duration: Oct 28 - Nov 15, 2025
- **Next Milestone**: Complete unit tests for core modules

### 📅 Phase 2: Production Launch (PLANNED)
- Security audit, 100 beta users, monitoring/alerting
- Duration: Nov 16 - Dec 15, 2025

### 📅 Phase 3: Multi-Character Expansion (PLANNED)
- Add Epictetus + Seneca, personality framework validation
- Duration: Q1 2026

---

## Contributing & Contact

### How to Contribute
1. Review relevant bucket page (Dialogue, Retrieval, Memory, Safety)
2. Check ADRs for architectural decisions
3. Create GitHub issue, link it in Tasks database
4. Follow Definition of Done from scope cards

### Questions or Feedback
- **Technical Questions**: Engineering Lead
- **Product Questions**: Product Owner
- **Bug Reports**: GitHub Issues → [Link]
- **Documentation Issues**: Update this Notion directly (keep it fresh!)

---

## Global Metadata

**Owner (DRI)**: Product Owner  
**Stakeholders**: Engineering Lead, AI/ML Lead, DevOps, QA  
**Status**: ✅ Active Development  
**Last Updated**: October 30, 2025  
**Next Review**: November 30, 2025 (monthly cadence)  
**Phase**: Phase 1 MVP  

**What Changed (Last 3)**:
- **Oct 30, 2025**: Notion framework created with 4 databases, 6 pages, full migration
- **Oct 27, 2025**: 5 core ADRs finalized (GPT-4, RAG, Storage, Auth, Personality)
- **Oct 22, 2025**: Event-sourced production dashboard deployed with SQLite WAL

---

**Document Version**: 1.0  
**Template Version**: Notion Framework Phase 1 MVP  
**Related Documents**: All pages inherit from this home page structure


