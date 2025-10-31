# ADR-003: Use PostgreSQL + ChromaDB for Data Storage

**Status:** Accepted  
**Date:** October 27, 2025  
**Deciders:** Engineering Lead, Backend Lead  

---

## Context

Marcus AI requires storage for two distinct types of data:

**1. Structured Data (OLTP)**
- User accounts and authentication
- Conversation metadata (created_at, message_count, cost)
- Individual messages in conversations
- User preferences and settings
- Analytics events

**2. Vector Data (Embeddings)**
- 303 semantic chunks from *Meditations* with embeddings
- Vector similarity search for RAG retrieval
- Potentially: conversation embeddings for semantic memory (future)

**Requirements:**
- **ACID compliance** for user data (can't lose conversations)
- **Fast vector search** (<150ms for 303-document corpus)
- **Cost-effective** for MVP (≤$50/month for database)
- **Easy deployment** (local dev + production)
- **Scalable** to 10K users, 100K conversations

We need to decide our database architecture for these distinct workloads.

---

## Decision

**We will use a two-database architecture:**

1. **PostgreSQL** for all structured data (users, conversations, messages, analytics)
2. **ChromaDB** for vector embeddings and semantic search

**Rationale:** Specialized databases for specialized workloads, avoiding compromises.

---

## Rationale

### Why PostgreSQL for Structured Data

**Advantages:**

✅ **Industry Standard**: Most proven OLTP database, used by millions  
✅ **ACID Compliance**: Guaranteed data consistency for user conversations  
✅ **Rich Querying**: Complex SQL for analytics, joins, aggregations  
✅ **Ecosystem**: ORMs (SQLAlchemy), tools, managed services everywhere  
✅ **Cost-Effective**: Free self-hosted, ~$25/month managed (e.g., Supabase, RDS)  
✅ **Vector Support**: Has pgvector extension (though we're not using it, see below)  
✅ **JSON Support**: JSONB for flexible metadata storage  
✅ **Full-Text Search**: For conversation search (future feature)  

**Our Use Cases:**
- User authentication (bcrypt passwords, JWT sessions)
- Conversation CRUD operations
- Message storage with timestamps and metadata
- Analytics queries (daily active users, message counts)
- Transactional integrity (e.g., message + conversation update in one transaction)

### Why ChromaDB for Vector Search

**Advantages:**

✅ **Specialized**: Built specifically for embeddings and similarity search  
✅ **Simple API**: Pythonic, easy to use  
✅ **Embeddable**: Can run in-process (great for local dev) or as service  
✅ **Fast**: Optimized HNSW index for sub-150ms searches on small corpus  
✅ **Metadata Filtering**: Can filter by book, chapter, themes before similarity search  
✅ **No Overhead**: Zero ops burden for MVP (embedded mode)  
✅ **Production-Ready**: Can migrate to persistent server deployment later  

**Our Use Cases:**
- Semantic search over 303 Meditations chunks
- Store embeddings (384 dimensions from all-MiniLM-L6-v2)
- Filter by metadata (e.g., "Find passages from Book 5 about virtue")
- Development: Embedded mode (SQLite-backed)
- Production: Persistent server mode

### Why NOT pgvector (PostgreSQL Extension for Vectors)

**pgvector** adds vector similarity search to PostgreSQL. Why not use it?

**Considered Pros:**
- Single database (simpler architecture?)
- Transactional consistency across structured + vector data
- One less dependency

**Rejection Reasons:**

❌ **Performance**: pgvector slower than specialized DBs for high-dimensional vectors  
❌ **Indexing**: HNSW index less mature than ChromaDB's  
❌ **Operational Risk**: Extension adds complexity to PostgreSQL management  
❌ **No Real Benefit**: We don't need transactions across structured + vector data  
❌ **Separate Concerns**: Vector search is a distinct workload from OLTP  

**When pgvector Makes Sense:**
- If you need joins between tables and vectors
- If you have one database constraint (e.g., managed service limitation)
- If your vector corpus is small and performance isn't critical

**For us:** We don't need these. ChromaDB is faster and simpler.

### Why NOT Supabase (All-in-One Backend)

Supabase provides PostgreSQL + Auth + Storage + Realtime out of the box.

**Considered Pros:**
- Managed PostgreSQL (no ops)
- Built-in authentication
- Real-time subscriptions
- Simple deployment

**Rejection Reasons:**

❌ **Lock-In**: Harder to migrate away from Supabase-specific features  
❌ **Cost at Scale**: More expensive than self-managed (~$25/mo → $100+/mo at scale)  
❌ **Less Control**: Can't optimize PostgreSQL configuration  
❌ **Not Needed**: We're already building custom FastAPI backend  
❌ **Vector Story**: pgvector support, but (see above) not ideal for us  

**Verdict:** We prefer **control and cost optimization** over convenience for MVP.

---

## Consequences

### Positive

✅ **Best-of-Breed**: Each database optimized for its workload  
✅ **Performance**: Fast vector search (ChromaDB) + reliable OLTP (PostgreSQL)  
✅ **Flexibility**: Can swap ChromaDB for Pinecone/Weaviate if needed without touching PostgreSQL  
✅ **Cost**: ~$25/month for managed PostgreSQL, $0 for ChromaDB (self-hosted)  
✅ **Development**: Easy local setup (PostgreSQL + ChromaDB embedded)  
✅ **Scalability**: Can scale each database independently  

### Negative

❌ **Two Dependencies**: More components to deploy and monitor  
❌ **No Cross-DB Transactions**: Can't update PostgreSQL + ChromaDB atomically (not needed for us)  
❌ **Dual Backups**: Need backup strategy for both databases  
❌ **Learning Curve**: Team must know both PostgreSQL and ChromaDB  

### Mitigations

**Deployment Complexity:**
- Docker Compose for local development (single `docker-compose up`)
- Clear deployment docs for production
- Consider managed PostgreSQL (RDS, Supabase DB-only, etc.)

**Backup Strategy:**
```yaml
PostgreSQL:
  - Automated daily backups (pg_dump or managed service)
  - Point-in-time recovery enabled
  - 30-day retention

ChromaDB:
  - Nightly export to S3/GCS
  - Version controlled source data (semantic_chunks.json)
  - Can rebuild from source if needed (takes ~5 minutes)
```

**Monitoring:**
- PostgreSQL: Connection pool, query latency, disk usage
- ChromaDB: Query latency, index size, memory usage
- Unified dashboard showing both databases

---

## Alternatives Considered

### Alternative 1: PostgreSQL + pgvector Only

**Description:** Use PostgreSQL with pgvector extension for everything.

**Pros:**
- Single database (simpler ops)
- Transactional consistency
- One backup strategy

**Cons:**
- Slower vector search (200-300ms vs. <150ms)
- Operational risk (extension stability)
- Less flexible (harder to swap vector DB)

**Verdict:** ❌ **Rejected** - Performance and flexibility are more important than simplicity.

### Alternative 2: MongoDB + Atlas Vector Search

**Description:** Use MongoDB for all data, including vectors.

**Pros:**
- Single database (document model)
- Schema flexibility (JSON-native)
- Atlas Vector Search for embeddings

**Cons:**
- No ACID transactions (MongoDB's transactions are limited)
- Less proven for OLTP workloads
- Team unfamiliar with MongoDB
- Atlas pricing can get expensive
- Overkill for our structured data needs

**Verdict:** ❌ **Rejected** - PostgreSQL is better for our OLTP needs.

### Alternative 3: Pinecone for Vectors

**Description:** Use managed Pinecone instead of ChromaDB.

**Pros:**
- Fully managed (zero ops)
- Excellent performance at scale
- Built-in monitoring and alerts

**Cons:**
- **Cost**: $70/month minimum (free tier limited)
- Vendor lock-in
- Overkill for 303 documents
- Network latency (external API call)

**Verdict:** 💰 **Too Expensive for MVP** - ChromaDB is free and sufficient. Reconsider Pinecone if we scale to millions of vectors.

### Alternative 4: Weaviate for Vectors

**Description:** Use Weaviate (open-source vector database) instead of ChromaDB.

**Pros:**
- More features (GraphQL, multi-modal, etc.)
- Production-ready
- Can self-host or use managed service

**Cons:**
- Heavier (requires more resources)
- More complex setup
- Overkill for our simple use case
- Team unfamiliar with Weaviate

**Verdict:** ❌ **Over-Engineered for MVP** - ChromaDB is simpler and sufficient.

### Alternative 5: DynamoDB + OpenSearch (AWS Stack)

**Description:** Use AWS-managed services for everything.

**Pros:**
- Fully managed (low ops burden)
- Scales automatically
- Integrated with AWS ecosystem

**Cons:**
- **Vendor lock-in**: Hard to leave AWS
- **Cost**: More expensive than self-hosted
- **Complexity**: Need to learn DynamoDB + OpenSearch
- **Overkill**: We don't need AWS-scale yet

**Verdict:** ❌ **Rejected** - Too expensive and complex for MVP. Consider for Phase 3+ if on AWS.

---

## Implementation Details

### PostgreSQL Setup

**Development:**
```yaml
# docker-compose.yml
services:
  postgres:
    image: postgres:15-alpine
    environment:
      POSTGRES_DB: marcus_ai
      POSTGRES_USER: marcus
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./database/schema.sql:/docker-entrypoint-initdb.d/schema.sql
    ports:
      - "5432:5432"
```

**Production Options:**
1. **Managed**: AWS RDS, GCP Cloud SQL, Supabase (DB-only)
2. **Self-Hosted**: Docker on EC2/GCE with automated backups

**Connection Pooling:**
```python
from sqlalchemy.pool import QueuePool

engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=10,       # Normal connections
    max_overflow=20,    # Burst capacity
    pool_timeout=30,    # Wait 30s for connection
    pool_recycle=3600,  # Recycle connections every hour
)
```

### ChromaDB Setup

**Development (Embedded):**
```python
import chromadb

client = chromadb.PersistentClient(path="./data/chroma_db")
collection = client.get_or_create_collection(
    name="meditations_chunks",
    metadata={"hnsw:space": "cosine"}
)
```

**Production (Server Mode):**
```yaml
# docker-compose.yml
services:
  chromadb:
    image: chromadb/chroma:latest
    environment:
      IS_PERSISTENT: TRUE
      PERSIST_DIRECTORY: /chroma/chroma
    volumes:
      - chroma_data:/chroma/chroma
    ports:
      - "8000:8000"
```

```python
# Client connection in prod
client = chromadb.HttpClient(host="chromadb", port=8000)
```

### Data Migration Strategy

**If we need to switch vector databases later:**

1. Export embeddings from ChromaDB
2. Transform to new format
3. Import to new vector DB
4. Update client code (abstract interface)
5. Run parallel (old + new) for validation
6. Cut over

**Estimated migration time:** 1-2 days for code + testing.

---

## Schema Design

### PostgreSQL Schema

```sql
-- users table
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    last_login TIMESTAMP
);

-- conversations table
CREATE TABLE conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    status VARCHAR(20) DEFAULT 'active',
    message_count INTEGER DEFAULT 0,
    total_tokens INTEGER DEFAULT 0,
    total_cost DECIMAL(10, 4) DEFAULT 0
);

-- messages table
CREATE TABLE messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID REFERENCES conversations(id) ON DELETE CASCADE,
    role VARCHAR(20) NOT NULL,  -- 'user' or 'assistant'
    content TEXT NOT NULL,
    tokens INTEGER,
    cost DECIMAL(10, 4),
    created_at TIMESTAMP DEFAULT NOW(),
    metadata JSONB  -- RAG passages, quality scores, etc.
);

-- indexes for performance
CREATE INDEX idx_conversations_user_id ON conversations(user_id);
CREATE INDEX idx_conversations_updated_at ON conversations(updated_at DESC);
CREATE INDEX idx_messages_conversation_id ON messages(conversation_id);
CREATE INDEX idx_messages_created_at ON messages(created_at);
```

### ChromaDB Schema

```python
# Collection: meditations_chunks
{
    "id": "chunk_001",
    "document": "The universe is change; our life is what our thoughts make it...",
    "embedding": [0.123, -0.456, ...],  # 384 dimensions
    "metadata": {
        "book": 5,
        "chapter": 1,
        "themes": ["change", "thought", "perspective"],
        "stoic_principles": ["logos", "acceptance"],
        "word_count": 234
    }
}
```

---

## Success Metrics

We will consider this architecture successful if:

✅ **Performance**: 
- PostgreSQL queries P95 <50ms
- ChromaDB vector search P95 <150ms

✅ **Reliability**:
- Zero data loss events
- 99.9% database uptime

✅ **Cost**:
- Total database costs ≤$50/month for MVP

✅ **Scalability**:
- Handles 10K users, 100K conversations without issues

**Review Date:** After 60 days in production

---

## Future Considerations

**If we grow to 100K+ users:**
- **PostgreSQL**: Add read replicas for analytics queries
- **ChromaDB**: Consider migration to Pinecone or Weaviate
- **Caching**: Add Redis layer for hot data (top conversations, user profiles)

**If we add more characters (5+ philosophers):**
- **ChromaDB**: Multiple collections (one per character) or single collection with filtering
- **PostgreSQL**: Add `character_id` to conversations table

---

## References

- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [ChromaDB Documentation](https://docs.trychroma.com/)
- [pgvector GitHub](https://github.com/pgvector/pgvector)
- [Choosing a Vector Database (Pinecone Blog)](https://www.pinecone.io/learn/vector-database/)
- Internal: `docs/planning/nfrs.md` (Performance requirements)
- Internal: `database/schema.sql` (Current PostgreSQL schema)

---

**Decision Owner:** Backend Lead  
**Approved By:** Engineering Lead, DevOps  
**Status:** ✅ **Accepted** and implemented









