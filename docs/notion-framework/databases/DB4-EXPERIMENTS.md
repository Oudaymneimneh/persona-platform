# Experiments & Evaluations - Database Template

## Database Setup Instructions

### 1. Create Database in Notion
- Click "+ New" → "Database" → "Table"
- Name: "Experiments & Evaluations"
- Description: "Track experiments, A/B tests, evaluations, and benchmarks. Document hypotheses, results, and decisions."

### 2. Database Properties (Schema)

| Property Name | Type | Options/Settings |
|--------------|------|------------------|
| **Title** | Title | Main field (e.g., "Hybrid RAG vs Semantic-Only Accuracy") |
| **Type** | Select | Options: Offline Eval, Online A/B, Benchmark, User Study |
| **Hypothesis** | Text | Long (what we expect to learn/prove) |
| **Metric** | Text | What we're measuring (e.g., "Retrieval accuracy %") |
| **Dataset** | Text | Which data used for eval |
| **Model/Variant** | Text | What's being tested (model, algorithm, parameter) |
| **Result** | Number | Measured outcome (numeric) |
| **Result Details** | Text | Long (full results, breakdown, insights) |
| **Significance** | Select | Options: Significant, Not Significant, Inconclusive |
| **Decision** | Relation | Link to ADRs database (if led to decision) |
| **DRI** | Person | Experiment owner |
| **Date** | Date | Experiment date |
| **Status** | Select | Options: Planned, Running, Completed, Cancelled |
| **Duration** | Number | How long it ran (days) |
| **Cost** | Number | If applicable (API costs, compute) |

### 3. Recommended Views

**View 1: All Experiments (Default)**
- Sort: Date (Newest first)
- Show: All properties

**View 2: Running Now**
- Filter: Status = "Running"
- Sort: Date (Oldest first, so we don't forget)

**View 3: Significant Findings**
- Filter: Significance = "Significant" AND Status = "Completed"
- Sort: Date (Newest first)

**View 4: By Type**
- Group by: Type
- Sort: Date (Newest first)

**View 5: Led to Decisions**
- Filter: Decision IS NOT EMPTY
- Sort: Date (Newest first)

---

## Database Entries (Copy These Into Notion)

### Experiment 1: Hybrid RAG vs Semantic-Only Accuracy

**Type**: Offline Eval  
**Hypothesis**: "Hybrid retrieval (semantic + BM25 + reranking) will achieve >85% accuracy vs ~72% for semantic-only"  
**Metric**: Retrieval accuracy (human eval on 50-query test set)  
**Dataset**: 50 diverse queries (25 philosophical, 25 practical) × 701 semantic chunks  
**Model/Variant**: 
- Variant A: Semantic-only (ChromaDB cosine similarity)
- Variant B: BM25-only (rank-bm25)
- Variant C: Hybrid (semantic + BM25 + cross-encoder reranking)  

**Result**: 89%  
**Result Details**:
- **Semantic-only**: 72% accuracy, 180ms P95 latency
  - Strong on conceptual queries ("How do I deal with anxiety?")
  - Weak on keyword queries ("What did Marcus say about death?")
- **BM25-only**: 68% accuracy, 120ms P95 latency
  - Strong on exact term matches
  - Weak on paraphrased/conceptual queries
- **Hybrid + Reranking**: 89% accuracy, 285ms P95 latency
  - Best of both: catches conceptual AND keyword queries
  - Reranker synthesizes results effectively

**Breakdown by Query Type**:
- Philosophical queries: Hybrid 92% vs Semantic 78%
- Practical queries: Hybrid 86% vs Semantic 66%

**Significance**: Significant (p < 0.01, 17-point improvement)  
**Decision**: Led to ADR-002 (Hybrid RAG Architecture)  
**DRI**: AI/ML Lead  
**Date**: October 27, 2025  
**Status**: Completed  
**Duration**: 3 days  
**Cost**: $0 (local compute)  

**Key Learnings**:
- Single retrieval method insufficient for diverse queries
- Reranking adds 80-100ms latency but +10% accuracy (worth it)
- Cache hit rate could reduce effective latency by 20%

---

### Experiment 2: Claude vs GPT-4 for Philosophical Questions

**Type**: Online A/B  
**Hypothesis**: "Claude produces more authentic Stoic responses for philosophical queries (deeper reasoning, more consistent voice)"  
**Metric**: User satisfaction score (1-5) + expert rating (1-5)  
**Dataset**: Live user queries classified as "philosophical" (50 queries per model)  
**Model/Variant**:
- Variant A: Claude (Anthropic)
- Variant B: GPT-4 (OpenAI)  

**Result**: TBD (in progress)  
**Result Details** (partial):
- **Claude**: User satisfaction 4.3/5 (n=25 queries so far)
  - Strengths: Nuanced reasoning, philosophical depth
  - Weaknesses: Occasionally verbose
- **GPT-4**: User satisfaction 4.1/5 (n=25 queries so far)
  - Strengths: Concise, practical
  - Weaknesses: Sometimes feels less "Stoic"

**Significance**: TBD (need n=50 per variant for statistical power)  
**Decision**: (Will inform model routing strategy if significant)  
**DRI**: AI/ML Lead  
**Date**: October 28, 2025 (started)  
**Status**: Running  
**Duration**: 7 days (target)  
**Cost**: ~$50 (API costs for 100 queries)  

**Next Steps**:
- Complete to n=50 per variant
- Get expert philosopher ratings (2-3 professors)
- Analyze latency differences
- Decide if Claude should be default for philosophical queries

---

### Experiment 3: Event Sourcing Performance Benchmark

**Type**: Benchmark  
**Hypothesis**: "SQLite WAL can handle 1000 writes/sec with <10ms P95 latency for event sourcing"  
**Metric**: Write throughput (writes/sec) + P95 write latency (ms)  
**Dataset**: 10,000 simulated query events  
**Model/Variant**: SQLite in WAL mode with fsync  

**Result**: 1200 writes/sec, 8ms P95 latency  
**Result Details**:
- **Throughput**: Sustained 1200 writes/sec for 10 seconds
- **Latency**: P50 = 3ms, P95 = 8ms, P99 = 15ms
- **Concurrency**: Tested with 10 concurrent writers
- **Disk I/O**: ~5 MB/s write rate (SSD)

**Test Setup**:
- MacBook Pro M1, 16GB RAM, 512GB SSD
- SQLite 3.37, WAL mode, synchronous=NORMAL
- 10 concurrent threads writing events
- Each event ~500 bytes (typical query event)

**Significance**: Significant (exceeds target of 1000 writes/sec, <10ms)  
**Decision**: Validated ADR-006 (Event Sourcing) performance assumptions  
**DRI**: Engineering Lead  
**Date**: October 22, 2025  
**Status**: Completed  
**Duration**: 1 day  
**Cost**: $0 (local benchmark)  

**Key Learnings**:
- SQLite WAL easily handles Phase 1 load (expect <100 writes/sec)
- Can scale to 10x current needs before needing Postgres
- fsync adds 5-10ms latency but ensures durability (worth it)

---

### Experiment 4: Personality Consistency Scoring (Planned)

**Type**: Offline Eval  
**Hypothesis**: "Automated personality consistency scoring (formality, wisdom density) will achieve ≥0.85 correlation with human ratings"  
**Metric**: Correlation between automated score and human expert ratings  
**Dataset**: 100 Marcus responses (50 authentic, 50 generated)  
**Model/Variant**: 
- Automated scoring: Linguistic analysis (formality, wisdom density)
- Human baseline: 3 philosophy professors rate each response 1-5  

**Result**: TBD (planned for Nov 10-15)  
**Result Details**: (Will measure once experiment runs)  

**Significance**: TBD  
**Decision**: (Will inform whether automated scoring can replace manual QA)  
**DRI**: AI/ML Lead  
**Date**: November 10, 2025 (planned start)  
**Status**: Planned  
**Duration**: 5 days  
**Cost**: ~$500 (expert time for 100 ratings × 3 raters)  

**Why This Matters**:
- Manual expert review doesn't scale (expensive, slow)
- Need automated quality gate for personality consistency
- If automated scoring works, can test every response

---

### Experiment 5: Cache Hit Rate for RAG Queries

**Type**: Benchmark  
**Hypothesis**: "20-30% of queries are similar enough to benefit from caching (1-hour TTL)"  
**Metric**: Cache hit rate (%) over 7 days  
**Dataset**: First 1000 production queries  
**Model/Variant**: Redis cache with query hash as key, 1-hour TTL  

**Result**: TBD (planned for Dec 1-7)  
**Result Details**: (Will measure once Phase 2 production launches)  

**Significance**: TBD  
**Decision**: (Will inform whether to invest in caching infrastructure)  
**DRI**: Engineering Lead  
**Date**: December 1, 2025 (planned)  
**Status**: Planned  
**Duration**: 7 days  
**Cost**: ~$20 (Redis hosting)  

**Success Criteria**:
- If cache hit rate ≥20%, invest in production Redis
- If < 20%, caching not worth operational complexity
- Measure latency savings (cached query should be <100ms)

---

## Notes for Database Maintenance

### Experiment Lifecycle

1. **Planned**: Hypothesis, metrics, dataset defined
2. **Running**: Data collection in progress
3. **Completed**: Results documented, significance assessed
4. **Cancelled**: Hypothesis invalidated or deprioritized

### When to Create Experiments

- Before major architectural decisions (validate assumptions)
- When choosing between alternatives (A/B test)
- After implementing features (measure impact)
- Quarterly (benchmark performance, check for regressions)

### Best Practices

**Hypothesis Writing**:
- ✅ Good: "Hybrid RAG will achieve >85% accuracy (vs 72% semantic-only)"
- ❌ Bad: "We should test hybrid RAG"

**Metrics**:
- Use specific, measurable metrics (accuracy %, latency ms, satisfaction score 1-5)
- Define success threshold upfront
- Track multiple metrics if relevant (latency AND accuracy)

**Statistical Significance**:
- For A/B tests: Need sufficient sample size (n ≥ 30 per variant)
- For benchmarks: Run multiple times, report mean + std dev
- Document p-values or confidence intervals for important decisions

### Linking to ADRs

When experiment leads to decision:
1. Mark "Significance" as "Significant"
2. Link to ADR in "Decision" field
3. Reference experiment in ADR's "Context" section
4. Document key learnings in both places

### Cost Tracking

- Track API costs (GPT-4: $0.01/1K input tokens, Claude similar)
- Track compute costs if using cloud (EC2, Lambda)
- Track human time costs (expert ratings, user studies)
- Total experiment costs help prioritize future experiments

---

**Database Created**: October 30, 2025  
**Template Version**: 1.0  
**Total Experiments**: 5 (3 completed, 1 running, 1 planned)


