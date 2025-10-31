# Pre-Development Planning Documentation

**Project:** Marcus AI Unified  
**Phase:** Pre-Development  
**Date:** October 27, 2025  
**Status:** ✅ Complete

---

## Overview

This directory contains comprehensive pre-development phase documentation for Marcus AI Unified, following industry best practices for docs-as-code. All planning documents are version-controlled, maintainable, and serve as the foundation for implementation.

---

## Document Structure

### 📋 Core Planning Documents

| Document | Purpose | Audience | Status |
|----------|---------|----------|--------|
| [Project Brief](project-brief.md) | High-level project overview, goals, scope | All stakeholders | ✅ Complete |
| [NFRs](nfrs.md) | Non-functional requirements with specific targets | Engineering, Ops | ✅ Complete |
| [Scope Cards](scope-cards.md) | Detailed task breakdowns with DoD | Engineering team | ✅ Complete |
| [Architecture One-Pager](architecture-onepager.md) | System architecture and data contracts | Engineering, Architects | ✅ Complete |
| [ADRs](adr/) | Architecture decision records | Engineering, Future teams | ✅ Complete (5 ADRs) |

---

## Quick Navigation

### For Product Owners
👉 Start with [Project Brief](project-brief.md)
- Understand problem statement, users, and success metrics
- Review in/out of scope boundaries
- See risks and assumptions

### For Engineers
👉 Start with [Architecture One-Pager](architecture-onepager.md)
- Understand system components and data flow
- Review technology stack and deployment architecture
- See data contracts between components

Then review:
- [Scope Cards](scope-cards.md) for implementation tasks
- [ADRs](adr/) for key technical decisions
- [NFRs](nfrs.md) for performance/security requirements

### For QA/Testing
👉 Start with [Scope Cards](scope-cards.md)
- Review Definition of Done criteria
- Understand acceptance criteria for each component
- See integration points and known complications

Then review:
- [NFRs](nfrs.md) for quality targets
- [Architecture One-Pager](architecture-onepager.md) for test boundaries

### For Operations/DevOps
👉 Start with [NFRs](nfrs.md)
- Review availability, performance, observability requirements
- Understand cost targets
- See monitoring and alerting specifications

Then review:
- [Architecture One-Pager](architecture-onepager.md) for deployment architecture
- [ADR-003](adr/003-postgresql-chromadb-storage.md) for database architecture

---

## Document Summaries

### 1. Project Brief (18 pages)

**What it covers:**
- BLUF: Build authentic AI embodiment of Marcus Aurelius
- Problem: Current character AIs lack philosophical depth and consistency
- Target Users: Knowledge seekers, students, personal development enthusiasts
- In Scope: Marcus MVP with RAG, personality engine, web interface
- Out of Scope: Multiple characters, therapy, entertainment-first features
- Success Metrics: 85% retrieval accuracy, <2s response time, 10K users in 6 months
- Risks: LLM quality, cost overruns, user safety, competitive pressure

**Key Takeaway:** Marcus AI solves the "shallow character AI" problem by combining scientific personality modeling with authentic philosophical grounding.

### 2. Non-Functional Requirements (35 pages)

**What it covers:**
- **Availability**: 99.5% monthly uptime, <15min MTTR
- **Performance**: P95 ≤2s response time, <300ms RAG retrieval
- **Security**: TLS 1.3, no PII in logs, bcrypt passwords, JWT auth
- **Cost**: ≤$0.10 per conversation, enables sustainable scaling
- **Observability**: <5min MTTD, structured logs, metrics, alerting

**Key Takeaway:** Specific, measurable targets ensure quality at scale while maintaining cost efficiency.

### 3. Scope Cards (50 pages)

**What it covers:**
- **SC-001**: LLM Integration & Response Generation
- **SC-002**: Conversation Memory System
- **SC-003**: Web Interface & Chat UI
- **SC-004**: RAG System Optimization & Integration
- **SC-005**: Quality Assurance & Testing Framework

Each scope card includes:
- Outcome statement
- Detailed in/out scope
- Affected interfaces
- Known complications
- Definition of Done (testable acceptance criteria)

**Key Takeaway:** Clear, actionable tasks with explicit DoD prevent scope creep and ensure completeness.

### 4. Architecture One-Pager (45 pages)

**What it covers:**
- High-level context diagram (user → API → RAG/LLM → storage)
- Detailed data flow for typical interaction (8 steps)
- Component descriptions (API gateway, RAG system, personality engine, etc.)
- Data contracts (API schemas, internal interfaces)
- Technology stack (FastAPI, PostgreSQL, ChromaDB, GPT-4)
- Deployment architecture (dev vs. production)
- Performance budgets per component

**Key Takeaway:** Complete technical blueprint enabling implementation without ambiguity.

### 5. Architecture Decision Records (5 ADRs, ~80 pages total)

**What it covers:**

| ADR | Decision | Rationale |
|-----|----------|-----------|
| [001](adr/001-use-gpt4-for-generation.md) | Use GPT-4 + prompting vs. fine-tuning | Faster to market, higher quality, more flexible. Cost optimized to $0.08/response. |
| [002](adr/002-hybrid-rag-architecture.md) | Hybrid RAG (semantic + BM25 + reranking) | 89% accuracy vs. 72% semantic-only. <300ms latency. |
| [003](adr/003-postgresql-chromadb-storage.md) | PostgreSQL + ChromaDB vs. single DB | Best-of-breed: ACID for users, fast vectors. Flexible, scalable. |
| [004](adr/004-jwt-authentication.md) | JWT tokens vs. session auth | Stateless, scalable, <10ms auth check. 24h access, 30d refresh. |
| [005](adr/005-personality-modeling-framework.md) | Big Five + HEXACO + custom traits | Scientific rigor + practical implementation. Consistent, tunable, scalable. |

**Key Takeaway:** Irreversible technical decisions are well-documented with rationale, alternatives considered, and success criteria.

---

## How to Use This Documentation

### ✅ Before Implementation

- [ ] All stakeholders review and approve Project Brief
- [ ] Engineering reviews Architecture One-Pager
- [ ] Team reviews relevant Scope Cards
- [ ] Key decisions understood from ADRs
- [ ] NFRs accepted as realistic and measurable

### 🏗️ During Implementation

- **Engineers**: Reference Scope Cards for DoD, Architecture for integration
- **QA**: Use Scope Card acceptance criteria for test plans
- **PM**: Track progress against Scope Cards, ensure within Project Brief scope
- **DevOps**: Implement monitoring per NFRs

### 🔄 After Implementation

- **Retrospective**: Update documents based on learnings
- **New Features**: Create new Scope Cards following template
- **Technical Changes**: Document as new ADRs
- **Metrics**: Validate against NFR targets, adjust if needed

---

## Document Maintenance

### Update Frequency

- **Project Brief**: Review quarterly, update on major scope changes
- **NFRs**: Review after 30 days production, adjust targets if needed
- **Scope Cards**: Create new for each sprint, archive when complete
- **Architecture**: Update on major technical changes
- **ADRs**: Create new for irreversible decisions, never edit existing

### Version Control

All documents are in Git:
- Version history preserved
- Changes reviewed in PRs
- Linked from code when relevant

### Document Owners

| Document Type | Owner | Approver |
|--------------|-------|----------|
| Project Brief | Product Owner | CTO, Stakeholders |
| NFRs | Engineering Lead | Product, Ops |
| Scope Cards | Engineering Lead | Team |
| Architecture | Architect/Tech Lead | Engineering Lead |
| ADRs | Decision Maker | Engineering Lead |

---

## Next Steps

### Phase 1: MVP Implementation (Weeks 1-2)

1. **Week 1**: 
   - SC-001 (LLM Integration)
   - SC-004 (RAG Optimization)
   - SC-002 (Conversation Memory)

2. **Week 2**:
   - SC-003 (Web Interface)
   - SC-005 (Testing Framework)
   - Integration & bug fixes

### Phase 2: Production Launch (Weeks 3-6)

1. **Weeks 3-4**: Testing, optimization, security audit
2. **Weeks 5-6**: Deploy, monitoring, user feedback

### Phase 3: Expansion (Weeks 7-14)

1. Add 2nd character (Epictetus)
2. Long-term memory
3. Mobile app

---

## Related Documentation

### External References

- [Project Root README](../../README.md)
- [Implementation Guide](../../IMPLEMENTATION_GUIDE.md)
- [Database Setup](../../docs/DATABASE_SETUP_GUIDE.md)

### Internal References

- Source Code: `src/` directory
- Database Schema: `database/schema.sql`
- Character Configs: `characters/marcus_aurelius.yaml`

---

## Questions or Feedback?

For questions about this documentation:
1. Check if answer is in relevant document
2. Review related ADRs for technical decisions
3. Contact document owner listed above
4. Create issue for documentation improvements

---

## Approval Sign-Off

**Pre-Development Phase Complete:** ✅

| Role | Name | Date | Signature |
|------|------|------|-----------|
| Product Owner | _________ | _______ | _________ |
| Engineering Lead | _________ | _______ | _________ |
| Tech Architect | _________ | _______ | _________ |
| QA Lead | _________ | _______ | _________ |
| DevOps/Ops Lead | _________ | _______ | _________ |

**Ready for Implementation:** _____________ (Date)

---

**Last Updated:** October 27, 2025  
**Next Review:** November 27, 2025 (30 days after implementation start)









