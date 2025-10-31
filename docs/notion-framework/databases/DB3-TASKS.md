# Tasks Index - Database Template

## Database Setup Instructions

### 1. Create Database in Notion
- Click "+ New" → "Database" → "Board" (Kanban view recommended)
- Name: "Tasks Index"
- Description: "Task tracker linking to GitHub issues. Notion serves as index/dashboard only; GitHub is canonical source."

### 2. Database Properties (Schema)

| Property Name | Type | Options/Settings |
|--------------|------|------------------|
| **Title** | Title | Main field (e.g., "Implement cross-encoder reranking") |
| **Status** | Select | Options: Backlog, Todo, In Progress, Done, Cancelled |
| **Priority** | Select | Options: P0 (Critical), P1 (High), P2 (Medium), P3 (Low) |
| **DRI** | Person | Responsible individual |
| **Due Date** | Date | Target completion |
| **Bucket** | Relation | Link to Buckets pages (Dialogue, Retrieval, Memory, Safety) |
| **Milestone** | Relation | Link to Milestones database |
| **ADR** | Relation | Link to ADRs database (if implementing a decision) |
| **GitHub Issue URL** | URL | Canonical source (GitHub issue or PR) |
| **Effort** | Select | Options: XS (1h), S (1d), M (1wk), L (2wk), XL (1mo+) |
| **Impact** | Select | Options: Low, Medium, High, Critical |
| **Tags** | Multi-select | Options: bug, feature, refactor, docs, tests, tech-debt |
| **Blocked By** | Text | What's blocking this task (if any) |

### 3. Recommended Views

**View 1: Board by Status (Default)**
- View type: Board
- Group by: Status
- Sort: Priority (P0 first), then Due Date

**View 2: My Tasks**
- Filter: DRI = "Me" AND Status NOT IN ["Done", "Cancelled"]
- Sort: Priority, then Due Date

**View 3: This Sprint**
- Filter: Due Date IN "This week" OR "Next week"
- Sort: Priority, then Bucket

**View 4: By Bucket**
- Group by: Bucket
- Sort: Priority, then Due Date

**View 5: Critical Path**
- Filter: Priority = "P0" OR Impact = "Critical"
- Sort: Due Date (Earliest first)

**View 6: Tech Debt**
- Filter: Tags CONTAINS "tech-debt"
- Sort: Impact (High first)

---

## Database Entries (Copy These Into Notion)

### Task 1: Implement cross-encoder reranking in RAG pipeline

**Status**: In Progress  
**Priority**: P1 (High)  
**DRI**: AI/ML Lead  
**Due Date**: November 5, 2025  
**Bucket**: Retrieval  
**Milestone**: Phase 1 MVP - Core System  
**ADR**: ADR-002 (Hybrid RAG Architecture)  
**GitHub Issue URL**: [Your GitHub URL]/issues/1  
**Effort**: M (1 week)  
**Impact**: High  
**Tags**: feature, rag  

**Description**:
Implement cross-encoder reranking as final step in hybrid RAG pipeline. Currently have semantic + BM25, need reranker to synthesize results.

**Acceptance Criteria**:
- Use ms-marco-MiniLM-L-6-v2 cross-encoder model
- Rerank combined results (15 candidates) → return top 3
- Measure latency impact (target: <100ms for reranking step)
- Achieve ≥89% accuracy on 50-query eval set
- Add unit tests for reranking logic

**Blocked By**: None

---

### Task 2: Add unit tests for personality.py Big Five trait loading

**Status**: Todo  
**Priority**: P2 (Medium)  
**DRI**: Engineering Lead  
**Due Date**: November 8, 2025  
**Bucket**: Dialogue  
**Milestone**: Phase 1 MVP - Core System  
**ADR**: ADR-005 (Personality Framework)  
**GitHub Issue URL**: [Your GitHub URL]/issues/2  
**Effort**: S (1 day)  
**Impact**: Medium  
**Tags**: tests, personality  

**Description**:
Create comprehensive unit tests for personality system to ensure Big Five traits load correctly from YAML and influence calculations work as expected.

**Acceptance Criteria**:
- Test YAML loading (marcus_aurelius.yaml)
- Test Big Five trait access (get_trait('conscientiousness') == 0.95)
- Test HEXACO trait access
- Test vocabulary style loading
- Test influence_response() returns correct tone/strategies
- Test temperature calculation based on traits
- Achieve ≥80% code coverage for personality.py

**Blocked By**: None

---

### Task 3: Create PostgreSQL backup/restore runbook

**Status**: Todo  
**Priority**: P1 (High)  
**DRI**: DevOps  
**Due Date**: November 20, 2025  
**Bucket**: Memory  
**Milestone**: Phase 2 - Production Launch  
**ADR**: ADR-003 (PostgreSQL + ChromaDB Storage)  
**GitHub Issue URL**: [Your GitHub URL]/issues/3  
**Effort**: S (1 day)  
**Impact**: Critical  
**Tags**: docs, ops, runbook  

**Description**:
Create step-by-step runbook for backing up and restoring PostgreSQL database. Critical for disaster recovery in Phase 2 production launch.

**Acceptance Criteria**:
- Document backup procedure (pg_dump)
- Document restore procedure (pg_restore)
- Document automated backup schedule (daily via cron/systemd)
- Document testing restore procedure (quarterly drill)
- Document S3/GCS backup storage location
- Test runbook end-to-end on staging
- Add to /docs/runbooks/ directory

**Blocked By**: Finalize S3 bucket for backups

---

### Task 4: Implement rate limiting for API endpoints

**Status**: Todo  
**Priority**: P1 (High)  
**DRI**: Engineering Lead  
**Due Date**: November 25, 2025  
**Bucket**: Safety  
**Milestone**: Phase 2 - Production Launch  
**ADR**: ADR-004 (JWT Authentication)  
**GitHub Issue URL**: [Your GitHub URL]/issues/4  
**Effort**: M (1 week)  
**Impact**: High  
**Tags**: feature, security, rate-limiting  

**Description**:
Implement rate limiting to prevent abuse. Target: 60 requests per minute per authenticated user, 10 requests per minute for unauthenticated.

**Acceptance Criteria**:
- Use Redis for distributed rate limiting (or in-memory for Phase 1)
- Implement per-user rate limits (60 req/min)
- Implement per-IP rate limits for unauthenticated (10 req/min)
- Return HTTP 429 with Retry-After header
- Log rate limit violations
- Add metrics for rate limit hits
- Test with load testing tool (vegeta/locust)

**Blocked By**: None

---

### Task 5: Create 50-query evaluation dataset for RAG

**Status**: Todo  
**Priority**: P2 (Medium)  
**DRI**: AI/ML Lead  
**Due Date**: November 10, 2025  
**Bucket**: Retrieval  
**Milestone**: Phase 1 MVP - Core System  
**ADR**: ADR-002 (Hybrid RAG Architecture)  
**GitHub Issue URL**: [Your GitHub URL]/issues/5  
**Effort**: M (1 week)  
**Impact**: High  
**Tags**: evaluation, dataset  

**Description**:
Create gold-standard evaluation dataset with 50 diverse queries and human-labeled relevant passages. Used to measure RAG accuracy.

**Acceptance Criteria**:
- 25 philosophical queries ("What is virtue?", "How do I find meaning?")
- 25 practical queries ("How do I handle stress?", "What should I do when angry?")
- Each query has 3-5 labeled relevant passages
- Cover diverse themes (anger, leadership, death, virtue, acceptance)
- Document inter-rater agreement (if multiple labelers)
- Store in /data/tests/rag_evaluation_set.json
- Run baseline evaluation (report accuracy)

**Blocked By**: None

---

### Task 6: Add monitoring dashboards (Grafana/Prometheus)

**Status**: Backlog  
**Priority**: P1 (High)  
**DRI**: DevOps  
**Due Date**: December 1, 2025  
**Bucket**: Memory  
**Milestone**: Phase 2 - Production Launch  
**ADR**: ADR-006 (Event Sourcing)  
**GitHub Issue URL**: [Your GitHub URL]/issues/6  
**Effort**: L (2 weeks)  
**Impact**: High  
**Tags**: feature, observability, monitoring  

**Description**:
Set up Prometheus + Grafana for production monitoring beyond Streamlit dashboard. Export metrics from Python backend.

**Acceptance Criteria**:
- Prometheus scraping metrics from /metrics endpoint
- Grafana dashboards for: RAG latency, LLM latency, success rate, error rate
- Alerting rules configured (P95 latency >3s, error rate >5%)
- PagerDuty/Slack integration for alerts
- Historical metrics retention (30 days)
- Document setup in /docs/guides/MONITORING_SETUP.md

**Blocked By**: Infrastructure setup (Prometheus/Grafana servers)

---

## Sample GitHub Issue Template

When creating GitHub issues, use this template for consistency:

```markdown
## Description
[Clear description of what needs to be done]

## Acceptance Criteria
- [ ] Criterion 1
- [ ] Criterion 2
- [ ] Criterion 3

## Related
- ADR: [Link to ADR if relevant]
- Milestone: [Phase X milestone]
- Bucket: [Which system module]

## Technical Notes
[Any implementation details, considerations, or constraints]

## Definition of Done
- [ ] Code written and reviewed
- [ ] Tests added (unit + integration)
- [ ] Documentation updated
- [ ] Deployed to staging and tested
- [ ] Notion task updated
```

---

## Notes for Database Maintenance

### Daily Workflow
1. Check "My Tasks" view (filter by your name)
2. Move tasks across board (Backlog → Todo → In Progress → Done)
3. Update blocked tasks (add "Blocked By" note)
4. Create new tasks as issues arise

### Weekly Workflow
1. Sprint planning: Move tasks from Backlog → Todo for this week
2. Review "This Sprint" view, adjust priorities
3. Update due dates if tasks slip
4. Close done tasks, update GitHub issues

### Linking Best Practices
- Always link Task → Milestone (which phase/milestone)
- Link Task → ADR if implementing a decision
- Link Task → Bucket (which system module)
- Add GitHub Issue URL as canonical source
- Don't duplicate details in Notion; link to GitHub for full context

### When to Create Tasks
- During sprint planning (break milestones into tasks)
- When bugs are discovered (GitHub issue → Notion task)
- When tech debt is identified
- During ADR implementation (each ADR may spawn multiple tasks)

### Effort Estimation Guidelines
- **XS (1 hour)**: Simple config change, minor doc update
- **S (1 day)**: Small feature, unit tests, bug fix
- **M (1 week)**: Medium feature, integration tests, refactor
- **L (2 weeks)**: Large feature, system integration, migration
- **XL (1+ month)**: Epic/milestone-level work (break into smaller tasks)

---

**Database Created**: October 30, 2025  
**Template Version**: 1.0  
**Total Tasks**: 6 sample tasks (mix of in-progress, todo, backlog)


