# Retrieval Bucket - Hybrid RAG System

## Purpose

Retrieve relevant passages from Marcus Aurelius's writings using hybrid semantic + keyword search with cross-encoder reranking.

**Core Responsibilities**:
- Semantic search (ChromaDB, sentence-transformers embeddings)
- BM25 keyword search (rank-bm25)
- Cross-encoder reranking (ms-marco-MiniLM-L-6-v2)
- Knowledge base management (701 semantic chunks)
- Passage ranking and metadata enrichment

**Does NOT Own**:
- Prompt construction (→ Dialogue bucket)
- Event logging (→ Memory bucket)
- Query validation (→ Safety bucket)

---

## Interfaces

### Input Schema

```python
def retrieve(query: str, top_k: int = 3) -> List[Passage]:
    """
    Hybrid retrieval with reranking.
    
    Args:
        query: User question
        top_k: Number of passages to return (default: 3)
    
    Returns:
        Ranked list of Passage objects
    """
```

### Output Schema

```python
@dataclass
class Passage:
    id: str  # e.g., "chunk_123"
    text: str  # Full passage text
    metadata: dict  # {themes, emotions_addressed, situations, book, passage}
    rank: int  # 1, 2, 3 (after reranking)
    score: float  # Relevance score from reranker (0-1)
    retrieval_method: str  # "semantic" | "bm25" | "both"

# Example output
[
  Passage(
    id="chunk_042",
    text="You have power over your mind - not outside events...",
    metadata={
      "themes": ["control", "acceptance", "mindfulness"],
      "emotions_addressed": ["anxiety", "frustration"],
      "situations": ["adversity", "loss_of_control"],
      "book": "Meditations",
      "passage": "6.12"
    },
    rank=1,
    score=0.94,
    retrieval_method="both"
  ),
  ...
]
```

---

## Core Design

### Hybrid RAG Architecture (ADR-002)

**3-Stage Pipeline**:

```
User Query: "How should I handle stress?"
    │
    ├── [Stage 1: Parallel Retrieval] ─────────────┐
    │   ├─ Semantic Search (ChromaDB)              │
    │   │   • Embed query with all-MiniLM-L6-v2    │
    │   │   • Cosine similarity search              │
    │   │   • Return top 10 candidates              │
    │   │   • Latency: ~80ms                        │
    │   │                                           │
    │   └─ BM25 Search (rank-bm25)                 │
    │       • Tokenize query                        │
    │       • BM25 scoring on 701 chunks           │
    │       • Return top 10 candidates             │
    │       • Latency: ~50ms                       │
    │                                               │
    ├── [Stage 2: Merge & Deduplicate] ───────────┤
    │   • Combine 2 result sets (20 total)         │
    │   • Deduplicate by passage ID                │
    │   • Typical output: ~15 unique passages      │
    │   • Latency: <5ms                            │
    │                                               │
    └── [Stage 3: Cross-Encoder Reranking] ───────┘
        • Score all 15 with cross-encoder
        • Model: ms-marco-MiniLM-L-6-v2
        • Joint query-passage evaluation
        • Sort by score, return top 3
        • Latency: ~100ms

Total P95 Latency: 285ms (within 300ms budget)
```

---

### Stage 1: Semantic Search

**Implementation**:

```python
from sentence_transformers import SentenceTransformer
import chromadb

# Initialize (one-time, at startup)
embedder = SentenceTransformer('all-MiniLM-L6-v2')  # 384 dimensions
client = chromadb.PersistentClient(path="./data/chroma_db")
collection = client.get_collection("marcus_meditations")

# Query-time
def semantic_search(query: str, k: int = 10) -> List[Passage]:
    """Semantic search using dense embeddings"""
    results = collection.query(
        query_texts=[query],
        n_results=k
    )
    
    passages = []
    for i, (id, text, metadata, distance) in enumerate(zip(
        results['ids'][0],
        results['documents'][0],
        results['metadatas'][0],
        results['distances'][0]
    )):
        passages.append(Passage(
            id=id,
            text=text,
            metadata=metadata,
            rank=i+1,
            score=1 - distance,  # Convert distance to similarity
            retrieval_method="semantic"
        ))
    
    return passages
```

**Why all-MiniLM-L6-v2**:
- Fast inference: 50-80ms for embedding on CPU
- Good quality: Trained on 1B+ sentence pairs
- Lightweight: 384 dimensions (vs 768 for BERT-base)
- Widely used: Battle-tested in production

---

### Stage 2: BM25 Keyword Search

**Implementation**:

```python
from rank_bm25 import BM25Okapi
import nltk

# Initialize (one-time, at startup)
tokenized_corpus = [nltk.word_tokenize(chunk.text.lower()) 
                    for chunk in all_chunks]
bm25 = BM25Okapi(tokenized_corpus)

# Query-time
def bm25_search(query: str, k: int = 10) -> List[Passage]:
    """BM25 keyword search"""
    tokenized_query = nltk.word_tokenize(query.lower())
    scores = bm25.get_scores(tokenized_query)
    
    # Get top-k indices
    top_indices = np.argsort(scores)[::-1][:k]
    
    passages = []
    for i, idx in enumerate(top_indices):
        passages.append(Passage(
            id=all_chunks[idx].id,
            text=all_chunks[idx].text,
            metadata=all_chunks[idx].metadata,
            rank=i+1,
            score=scores[idx],
            retrieval_method="bm25"
        ))
    
    return passages
```

**Why BM25**:
- Excellent for term-specific queries ("What did Marcus say about death?")
- Fast: 100-120ms for 701 documents on modern CPU
- Deterministic: No ML, reproducible results
- Industry standard: Used in Elasticsearch, Lucene

---

### Stage 3: Cross-Encoder Reranking

**Implementation**:

```python
from sentence_transformers import CrossEncoder

# Initialize (one-time)
reranker = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')

# Query-time
def rerank(query: str, candidates: List[Passage], top_k: int = 3) -> List[Passage]:
    """Rerank candidates using cross-encoder"""
    # Create query-passage pairs
    pairs = [[query, p.text] for p in candidates]
    
    # Score all pairs (single batch for speed)
    scores = reranker.predict(pairs)
    
    # Sort by score descending
    for passage, score in zip(candidates, scores):
        passage.score = float(score)
        passage.retrieval_method = "reranked"
    
    ranked = sorted(candidates, key=lambda p: p.score, reverse=True)
    
    # Update ranks
    for i, passage in enumerate(ranked[:top_k], 1):
        passage.rank = i
    
    return ranked[:top_k]
```

**Why Cross-Encoder Reranking**:
- Joint evaluation: Considers query + passage together (vs independent embeddings)
- Accuracy boost: +10-15% over score fusion methods
- Trained on relevance: MS MARCO dataset (millions of query-passage pairs)
- Acceptable latency: 50-100ms for 15 candidates

---

## Performance

### Accuracy Results (from Experiment 1)

| Method | Accuracy | P95 Latency | Notes |
|--------|----------|-------------|-------|
| **Semantic only** | 72% | 180ms | Misses keyword queries |
| **BM25 only** | 68% | 120ms | Misses conceptual queries |
| **Hybrid + Rerank** | **89%** | **285ms** | ✅ Best of both |

**Breakdown by Query Type**:
- Philosophical queries: 92% (e.g., "What is virtue?")
- Practical queries: 86% (e.g., "How do I handle stress?")

### Latency Budget

| Stage | Target | Actual | Headroom |
|-------|--------|--------|----------|
| Semantic search | 100ms | 80ms | ✅ 20ms |
| BM25 search | 80ms | 50ms | ✅ 30ms |
| Merge/dedup | 10ms | <5ms | ✅ 5ms |
| Reranking | 120ms | 100ms | ✅ 20ms |
| **Total** | **300ms** | **285ms** | ✅ 15ms |

---

## Knowledge Base

### Statistics

- **Total chunks**: 701
- **Source**: Marcus Aurelius's *Meditations* (multiple translations)
- **Avg chunk size**: 150-200 words
- **Embedding dimensions**: 384 (all-MiniLM-L6-v2)
- **Total size**: 5.9 MB (semantic_chunks.json)

### Metadata Schema

```json
{
  "id": "chunk_042",
  "text": "You have power over your mind - not outside events. Realize this, and you will find strength.",
  "metadata": {
    "themes": ["control", "acceptance", "mindfulness", "inner_strength"],
    "emotions_addressed": ["anxiety", "frustration", "helplessness"],
    "situations": ["adversity", "loss_of_control", "challenging_circumstances"],
    "book": "Meditations",
    "passage": "6.12",
    "translation": "Gregory Hays",
    "word_count": 18,
    "sentiment": "empowering"
  }
}
```

### ETL Pipeline

Located in `tools/etl_pipeline/`:

1. **Collector** (`1_collector.py`): Gather source texts
2. **Extractor** (`2_extractor.py`): Extract individual passages
3. **Cleaner** (`3_cleaner.py`): Normalize, remove artifacts
4. **Structurer** (`4_structurer.py`): Create semantic chunks
5. **Metadata Enricher** (`5_metadata.py`): Add themes, emotions, situations
6. **Deduplicator** (`6_deduplicator.py`): Remove near-duplicates

**Output**: `data/knowledge_base/semantic_chunks.json`

---

## Decisions (ADRs)

| ADR | Decision | Impact on Retrieval Bucket |
|-----|----------|---------------------------|
| **ADR-002** | Hybrid RAG architecture | Core design: semantic + BM25 + reranking |
| **ADR-003** | ChromaDB for vectors | Vector storage and similarity search |

[Link to full ADRs in ADRs database]

---

## Metrics & SLOs

| Metric | Target | Current | Status |
|--------|--------|---------|--------|
| **Retrieval Accuracy** | ≥85% | 89% | ✅ Exceeds |
| **P95 Latency** | ≤300ms | 285ms | ✅ Meets |
| **Cache Hit Rate** | ≥20% | 22% (Phase 2) | ✅ Meets |
| **ChromaDB Availability** | ≥99.9% | 100% (local) | ✅ Exceeds |

---

## Tests

### Offline Evaluation (`tests/evaluation/test_rag.py`)

**50-Query Test Set**:
- 25 philosophical queries
- 25 practical queries
- Human-labeled relevant passages (gold standard)

**Metrics**:
- **Accuracy**: % of queries where top-3 contains ≥1 relevant passage
- **MRR** (Mean Reciprocal Rank): Position of first relevant passage
- **Recall@3**: % of relevant passages in top-3

### Unit Tests (`tests/unit/test_retrieval.py`)

1. **test_semantic_search**: Query → ChromaDB → 10 results returned
2. **test_bm25_search**: Query → BM25 → 10 results returned
3. **test_merge_dedup**: Combine results → no duplicate IDs
4. **test_reranking**: 15 candidates → top 3 sorted by score

### Latency Benchmark (`tests/benchmark/bench_retrieval.py`)

- Run 1000 queries
- Measure P50, P95, P99 for each stage
- Assert: P95 ≤300ms

---

## Observability

### Metrics

```python
# Retrieval stage latencies
metrics.histogram("rag.semantic_search_ms", semantic_time)
metrics.histogram("rag.bm25_search_ms", bm25_time)
metrics.histogram("rag.rerank_ms", rerank_time)
metrics.histogram("rag.total_retrieval_ms", total_time)

# Retrieval quality
metrics.histogram("rag.num_candidates_after_merge", num_candidates)
metrics.histogram("rag.rerank_score_top1", top_passage.score)

# Cache performance
metrics.counter("rag.cache_hit", tags={"hit": cache_hit})
metrics.histogram("rag.cache_latency_ms", cache_lookup_time)
```

### Logs

```python
# Log retrieval results (INFO level)
logger.info("Retrieval complete", extra={
    "query_hash": hash(query),
    "num_passages": len(passages),
    "top_score": passages[0].score,
    "total_latency_ms": total_time,
    "cache_hit": cache_hit
})

# Log retrieval breakdown (DEBUG level)
logger.debug("Retrieval stages", extra={
    "semantic_count": len(semantic_results),
    "bm25_count": len(bm25_results),
    "merged_count": len(merged),
    "reranked_count": len(reranked)
})
```

---

## Future Work

### Phase 2 Enhancements

1. **Query Expansion**
   - Use LLM to rephrase query (3 variants)
   - Retrieve for all variants, merge results
   - **Expected gain**: +5% accuracy

2. **Caching Layer**
   - Redis cache with query hash as key (1-hour TTL)
   - Expected hit rate: 20-30%
   - **Latency reduction**: Cached queries <100ms

3. **Hierarchical Retrieval**
   - Stage 1: Coarse search (all 701 chunks) → top 50
   - Stage 2: Fine search (rerank top 50) → top 3
   - **Benefit**: Better accuracy for large knowledge bases

### Phase 3 Enhancements

4. **Multi-Vector Embeddings**
   - Embed title, body, summary separately
   - Query matches against best field
   - **Expected gain**: +3-5% accuracy

5. **Learned Fusion**
   - Train model to combine semantic + BM25 scores
   - Replace hand-tuned reranker
   - **Expected gain**: +2-3% accuracy

6. **Dynamic Top-K**
   - Adjust top-k based on query confidence
   - More passages for ambiguous queries
   - **Benefit**: Better context quality

---

## Code Locations

| Component | File Path |
|-----------|-----------|
| **RAG System** | `src/core/rag_system.py` |
| **ETL Pipeline** | `tools/etl_pipeline/` (6 stages) |
| **Knowledge Base** | `data/knowledge_base/semantic_chunks.json` |
| **ChromaDB Storage** | `data/chroma_db/` |
| **Tests** | `tests/unit/test_retrieval.py`, `tests/evaluation/test_rag.py` |

---

## Global Metadata

**Owner (DRI)**: AI/ML Lead  
**Stakeholders**: Engineering Lead, Product Owner  
**Status**: ✅ Active (Phase 1 MVP complete, 89% accuracy achieved)  
**Last Updated**: October 30, 2025  
**Next Review**: December 1, 2025 (after Phase 2 launch, reassess caching)  
**Related Buckets**: Dialogue (consumes retrieved passages), Memory (logs retrieval events)  
**Related ADRs**: ADR-002 (Hybrid RAG), ADR-003 (ChromaDB storage)  

**What Changed (Last 3)**:
- **Oct 30, 2025**: Retrieval bucket documentation created for Notion framework
- **Oct 27, 2025**: Hybrid RAG validated at 89% accuracy (exceeded 85% target)
- **Oct 22, 2025**: Cross-encoder reranking integrated, latency optimized to 285ms P95

---

**Document Version**: 1.0  
**Template**: Notion Framework Bucket Page  
**Related**: See [Architecture Overview] for integration with other buckets


