# Database Architecture Analysis & Consolidation Plan

**Date**: October 26, 2025  
**Status**: Current State Analysis  
**Author**: Marcus AI Architecture Review

---

## 📊 Current Database Fragmentation Report

### **The Problem: 5+ Separate Storage Systems**

Your application currently uses **5 different databases/storage systems**, which creates:
- ❌ **Data integrity risks** - Same data in multiple places
- ❌ **Operational complexity** - Multiple migration/backup strategies
- ❌ **Performance issues** - Queries across multiple systems
- ❌ **Maintainability burden** - Different patterns for each storage layer

---

## 🔍 Current Storage Inventory

### **1. Astra DB (Cloud Database) 🌥️**
**Status**: Configured but may not be actively used  
**Location**: `src/database/astra_client.py`

**Purpose**: 
- Profiles (philosophical_profiles collection)
- Reflections (personal_reflections collection)
- Notes (via fallback in astra_client)
- Knowledge base (marcus_unified_knowledge)

**Issues**:
- ⚠️ **Requires Astra DB credentials** - Not configured in development
- ⚠️ **Expensive for production** - DataStax Astra DB is cloud service
- ⚠️ **Vector operations** - Astra has vector capabilities but underutilized
- ⚠️ **Code patterns inconsistent** - notes_db.py has fallback to Streamlit session state

**Code References**:
```python
# astra_client.py uses collections but vector operations limited
save_profile()      → Stores profile data as documents
save_reflection()   → Stores reflections with $vectorize field
search_similar_reflections() → Uses vector_find for similarity
```

---

### **2. SQLite Event Database 📝**
**Status**: In production use for events and analytics  
**Location**: `data/production/events.db` (+ .shm, .wal files for concurrency)

**Purpose**:
- Event tracking (user interactions, queries, selections)
- Analytics metrics (trending topics, popular passages)
- System insights (recommendations, analysis)
- RAG retrievals and user feedback

**Issues**:
- ✅ **Good for analytics** - Designed for time-series data
- ⚠️ **Separate from user data** - No foreign keys to profiles/reflections
- ⚠️ **No unified schema** - Events don't link to user profiles properly

**Schema** (inferred from analytics_engine.py):
```sql
CREATE TABLE user_interactions (
    id INTEGER PRIMARY KEY,
    user_id TEXT,
    timestamp TEXT,
    query TEXT,
    query_length INTEGER,
    passage_id TEXT,
    selected BOOLEAN,
    feedback_score REAL,
    time_of_day TEXT
);

CREATE TABLE rag_retrievals (
    id INTEGER PRIMARY KEY,
    timestamp TEXT,
    top_score REAL
);

CREATE TABLE system_insights (
    id INTEGER PRIMARY KEY,
    timestamp TEXT,
    insight_type TEXT,
    insight_data TEXT,
    applied BOOLEAN
);

CREATE TABLE analytics_metrics (
    id INTEGER PRIMARY KEY,
    timestamp TEXT,
    metric_name TEXT,
    metric_value REAL,
    metadata TEXT
);
```

---

### **3. ChromaDB (Vector Database) 🎯**
**Status**: In production use for RAG  
**Location**: `data/chroma_db/chroma.sqlite3`

**Purpose**:
- Semantic search for stoic philosophy content
- Embedding storage (384-dimensional vectors)
- Knowledge base retrieval

**Good Design**:
- ✅ **Optimized for semantic search**
- ✅ **Persistent storage** (SQLite backend)
- ✅ **No API key required** - Open source

**Issues**:
- ⚠️ **Read-only for knowledge base** - Stoic content is static
- ⚠️ **Separate from user data** - Knowledge base not connected to user profiles

---

### **4. JSON File Storage 📄**
**Status**: Static reference data  
**Location**: `data/knowledge_base/`

**Files**:
- `final_passages.json` - Stoic philosophy passages
- `semantic_chunks.json` - Processed knowledge chunks
- `deduplication_info.json` - Deduplication metadata

**Purpose**: Static Stoic philosophy content for RAG

**Issues**:
- ⚠️ **Should be in database** - JSON files are immutable at runtime
- ⚠️ **No search indexing** - Currently loaded entirely into memory
- ⚠️ **Version control problem** - Large files in git

---

### **5. Local SQLite Wrappers 🔌**
**Status**: Defined but not clearly used  
**Location**: `src/database/`

**Files**:
- `notes_db.py` - Wraps Astra DB (with fallback to Streamlit session state)
- `profile_db.py` - Wraps Astra DB for profiles
- `reflections_db.py` - Wraps Astra DB for reflections

**Issues**:
- ⚠️ **Confusing abstraction** - These aren't actually SQLite, they wrap Astra DB
- ⚠️ **Fallback patterns** - notes_db.py falls back to Streamlit session state
- ⚠️ **Session state persistence** - User data lost on page refresh

---

### **6. Streamlit Session State 🔄**
**Status**: Temporary storage during session  
**Location**: Streamlit's in-memory session state

**Issues**:
- ❌ **NOT PERSISTENT** - Data lost on page refresh
- ❌ **No isolation** - Multiple users would interfere
- ❌ **Security risk** - All data in memory

---

## 📋 Data Relationship Problems

### Current State: **NO UNIFIED SCHEMA**

```
PROBLEM: How do these relate?

┌─────────────────────────────────────────────────────────────┐
│ Profiles (Astra DB)                                         │
│ ├─ name, life_stage, life_situation                        │
│ ├─ virtues_to_develop, life_challenges                     │
│ └─ philosophy_practice {meditation_frequency, etc}         │
└─────────────────────────────────────────────────────────────┘
                         ?
                         (no FK)
                         ?
┌─────────────────────────────────────────────────────────────┐
│ Reflections (Astra DB)                                      │
│ ├─ profile_id (string, no validation)                       │
│ ├─ text, category, created_at                              │
│ └─ $vectorize (Astra-specific)                             │
└─────────────────────────────────────────────────────────────┘
                         ?
                         (no FK)
                         ?
┌─────────────────────────────────────────────────────────────┐
│ Events (SQLite)                                             │
│ ├─ user_id (string, no validation)                          │
│ ├─ query, timestamp, feedback_score                         │
│ └─ NO LINK TO PROFILES OR REFLECTIONS                       │
└─────────────────────────────────────────────────────────────┘
                         ?
                         (no FK)
                         ?
┌─────────────────────────────────────────────────────────────┐
│ Analytics (SQLite in same file as events)                  │
│ ├─ trending_topics, popular_passages                        │
│ ├─ user_patterns, system_performance                        │
│ └─ DERIVED, not source of truth                             │
└─────────────────────────────────────────────────────────────┘
```

### **Questions That Can't Be Answered Now:**

❓ "Get me all reflections for user X and their associated events"  
→ ❌ Requires joining Astra DB + SQLite (impossible)

❓ "What's the relationship between a user's feedback and their reflection content?"  
→ ❌ Data split across two databases

❓ "Delete user X and all their data"  
→ ❌ Must delete from Astra DB AND SQLite AND Chroma DB (if notes are embedded)

---

## 🎯 Recommended Architecture

### **Option A: Simplified (Recommended MVP) ⭐**

**Perfect for**:
- 📱 Getting to production quickly
- 🚀 MVP with real user data
- 💰 Cost-conscious approach

**Stack**:
```
┌──────────────────────────────────────────────────────────────┐
│ PostgreSQL (Single Source of Truth)                          │
│ ├── users                         (auth + base user data)    │
│ ├── profiles                      (user preferences)         │
│ ├── reflections                   (user reflections)         │
│ ├── notes                         (user notes)               │
│ ├── user_interactions             (all events/analytics)     │
│ ├── conversations                 (chat history)             │
│ ├── stoic_passages                (knowledge base)           │
│ └── rag_retrievals               (retrieval history)         │
└──────────────────────────────────────────────────────────────┘
       ↓                                    ↓
   ┌─────────────────┐        ┌──────────────────────────┐
   │ ChromaDB        │        │ Redis (Optional)         │
   │ (RAG vectors)   │        │ ├─ Session storage       │
   │ ├─ Embeddings   │        │ ├─ Rate limiting         │
   │ ├─ Passages     │        │ └─ Query caching         │
   │ └─ Reflections  │        └──────────────────────────┘
   └─────────────────┘
```

**Benefits**:
- ✅ Single source of truth for all user data
- ✅ Standard SQL - familiar, well-tested, proven at scale
- ✅ Easy to query - JOIN across all user data
- ✅ Easy backups - One database to backup
- ✅ Easy migrations - Standard database migrations
- ✅ Cost-effective - PostgreSQL is free/cheap
- ✅ Production-ready - Used by millions

**Cost**: ~$15-30/month for PostgreSQL hosting (AWS RDS, Heroku, etc.)

---

### **Option B: Scalable (Production Growth) 🚀**

**Perfect for**:
- 📊 1000s of concurrent users
- 🔥 High-velocity analytics
- 💼 Enterprise-grade infrastructure

**Stack**:
```
┌──────────────────────────────────────────────────────────────┐
│ PostgreSQL (Core Application Data)                           │
│ ├── users, profiles, reflections                             │
│ ├── notes, conversations                                     │
│ └── stoic_passages (static content)                          │
└──────────────────────────────────────────────────────────────┘
       ↓
┌──────────────────────────────────────────────────────────────┐
│ Separate Databases (Read Replicas)                           │
│ ├── Analytics DB (PostgreSQL replica)                        │
│ ├── ChromaDB (Vector search - Qdrant for scalability)        │
│ ├── TimescaleDB (Time-series data optimization)              │
│ └── Redis Cluster (Caching & sessions)                       │
└──────────────────────────────────────────────────────────────┘
       ↓
┌──────────────────────────────────────────────────────────────┐
│ Orchestration                                                │
│ ├── Event streaming (Kafka/Redis Streams)                    │
│ ├── Background jobs (Celery/APScheduler)                     │
│ └── Real-time sync (PostgreSQL→Analytics DB)                 │
└──────────────────────────────────────────────────────────────┘
```

**Benefits**:
- ✅ Horizontal scaling for heavy analytics
- ✅ Optimized time-series queries (TimescaleDB)
- ✅ Production-grade vector database (Qdrant scales to billions)
- ✅ Event-driven architecture
- ✅ Handles 1000s of concurrent users

**Cost**: $50-500+/month depending on scale

---

## 🔄 Migration Path (Option A - Recommended)

### **Phase 1: Planning & Setup (1-2 weeks)**

#### Step 1.1: Create Unified Schema
```sql
-- Users table (auth base)
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    username VARCHAR(255) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- User profiles
CREATE TABLE profiles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(255),
    life_stage VARCHAR(255),
    life_situation TEXT,
    primary_focus JSONB,
    virtues_to_develop JSONB,
    life_challenges JSONB,
    philosophy_practice JSONB,
    wisdom_preference VARCHAR(255),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(user_id)
);

-- Reflections
CREATE TABLE reflections (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    text TEXT NOT NULL,
    category VARCHAR(255),
    embedding_vector vector(384), -- For ChromaDB integration
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    INDEX idx_user_created (user_id, created_at DESC)
);

-- Notes
CREATE TABLE notes (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    text TEXT NOT NULL,
    note_type VARCHAR(50),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    INDEX idx_user_created (user_id, created_at DESC)
);

-- User interactions (analytics)
CREATE TABLE user_interactions (
    id BIGSERIAL PRIMARY KEY,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    query TEXT,
    query_length INTEGER,
    passage_id VARCHAR(255),
    selected BOOLEAN,
    feedback_score REAL,
    time_of_day VARCHAR(10),
    timestamp TIMESTAMP DEFAULT NOW(),
    INDEX idx_user_timestamp (user_id, timestamp DESC),
    INDEX idx_passage (passage_id)
);

-- Conversations
CREATE TABLE conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(255),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    INDEX idx_user_created (user_id, created_at DESC)
);

CREATE TABLE conversation_messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    role VARCHAR(20), -- 'user' or 'assistant'
    content TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    INDEX idx_conversation (conversation_id)
);

-- Static knowledge base (loaded once, reference for RAG)
CREATE TABLE stoic_passages (
    id VARCHAR(255) PRIMARY KEY,
    content TEXT NOT NULL,
    source VARCHAR(255),
    author VARCHAR(255),
    themes JSONB,
    embedding_vector vector(384), -- For semantic search
    created_at TIMESTAMP DEFAULT NOW()
);

-- RAG retrieval history (for analytics)
CREATE TABLE rag_retrievals (
    id BIGSERIAL PRIMARY KEY,
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    query TEXT,
    top_score REAL,
    passages_returned INTEGER,
    timestamp TIMESTAMP DEFAULT NOW(),
    INDEX idx_user_timestamp (user_id, timestamp DESC)
);

-- Analytics aggregations
CREATE TABLE analytics_metrics (
    id BIGSERIAL PRIMARY KEY,
    metric_name VARCHAR(255) NOT NULL,
    metric_value REAL,
    metadata JSONB,
    timestamp TIMESTAMP DEFAULT NOW(),
    INDEX idx_metric_timestamp (metric_name, timestamp DESC)
);
```

#### Step 1.2: Set Up PostgreSQL
- Local development: Docker with `docker-compose.yml`
- Production: AWS RDS, Heroku Postgres, or DigitalOcean
- Backups: Automated daily backups

#### Step 1.3: Create Migration Scripts
```python
# src/database/migrations/001_initial_schema.py
# Use Alembic for version control
```

---

### **Phase 2: Data Migration (1 week)**

#### Step 2.1: Extract from Astra DB
```python
# scripts/migrate_astra_to_postgres.py
def migrate_profiles():
    astra_profiles = get_astra_client().get_all_profiles()
    for profile in astra_profiles:
        pg_insert_profile(profile)

def migrate_reflections():
    astra_reflections = get_astra_client().get_all_reflections()
    for reflection in astra_reflections:
        pg_insert_reflection(reflection)
```

#### Step 2.2: Export from SQLite
```python
# scripts/migrate_sqlite_to_postgres.py
def migrate_events():
    sqlite_events = get_events_from_sqlite()
    for event in sqlite_events:
        pg_insert_interaction(event)
```

#### Step 2.3: Load Knowledge Base
```python
# scripts/load_stoic_passages.py
def load_passages():
    passages = json.load("data/knowledge_base/final_passages.json")
    for passage in passages:
        pg_insert_passage(passage)
        # Generate embedding and store
        embedding = generate_embedding(passage['content'])
        pg_update_passage_embedding(passage['id'], embedding)
```

---

### **Phase 3: Code Updates (1-2 weeks)**

#### Step 3.1: Replace Astra DB Wrapper
```python
# OLD: src/database/astra_client.py (remove)

# NEW: src/database/postgres_client.py
from sqlalchemy import create_engine, Column, String, DateTime, UUID
from sqlalchemy.orm import sessionmaker

class PostgresClient:
    def __init__(self):
        self.engine = create_engine(DATABASE_URL)
        self.Session = sessionmaker(bind=self.engine)
    
    def save_profile(self, user_id: str, profile_data: Dict) -> str:
        session = self.Session()
        profile = Profile(user_id=user_id, **profile_data)
        session.add(profile)
        session.commit()
        return str(profile.id)
    
    def get_profile(self, profile_id: str) -> Optional[Dict]:
        session = self.Session()
        profile = session.query(Profile).filter_by(id=profile_id).first()
        return profile.to_dict() if profile else None
```

#### Step 3.2: Update Database Layers
```python
# src/database/profile_db.py (updated)
from .postgres_client import PostgresClient

class ProfileDB:
    def __init__(self):
        self.client = PostgresClient()
    
    def save_profile(self, profile: Profile) -> str:
        return self.client.save_profile(profile.user_id, profile.to_dict())
```

#### Step 3.3: Update RAG Pipeline
```python
# src/integrations/rag_pipeline.py (updated)
def retrieve_passages(query: str, user_id: str, limit: int = 5):
    # Search in ChromaDB
    similar_passages = chroma_client.similarity_search(query, limit)
    
    # ALSO: Track in PostgreSQL
    track_retrieval(user_id, query, similar_passages)
    
    return similar_passages
```

---

### **Phase 4: Testing & Validation (1 week)**

#### Step 4.1: Unit Tests
```python
# tests/database/test_postgres.py
def test_save_profile():
    profile = Profile(user_id="test", name="Test User")
    db.save_profile(profile)
    retrieved = db.get_profile(profile.id)
    assert retrieved['name'] == "Test User"

def test_cascade_delete():
    # Create user → profile → reflection
    # Delete user
    # Verify all deleted
    pass
```

#### Step 4.2: Integration Tests
```python
def test_full_user_journey():
    user = create_user()
    profile = create_profile(user)
    reflection = create_reflection(user, profile)
    
    # Verify all data is retrievable
    assert get_user_reflections(user.id) == [reflection]
```

#### Step 4.3: Data Validation
```python
def validate_migration():
    astra_count = get_astra_client().get_profile_count()
    pg_count = postgres_client.get_profile_count()
    assert astra_count == pg_count, f"Profile count mismatch: {astra_count} vs {pg_count}"
```

---

### **Phase 5: Deployment (1 day)**

#### Step 5.1: Create Docker Setup
```dockerfile
# Dockerfile for app with PostgreSQL
FROM python:3.13
# ... dependencies ...
ENV DATABASE_URL=postgresql://user:pass@postgres:5432/marcus_ai
```

#### Step 5.2: Production Deployment
1. Create PostgreSQL RDS instance
2. Run migrations with Alembic
3. Deploy updated application
4. Enable PostgreSQL automated backups
5. Monitor for issues (1 week)
6. Decommission Astra DB after verification

---

## 🛠️ Implementation Checklist

### **Immediate (This Week)**
- [ ] Review and approve this architecture
- [ ] Set up PostgreSQL development environment
- [ ] Create schema SQL file
- [ ] Write data migration scripts
- [ ] Test migration with sample data

### **Short Term (Weeks 1-2)**
- [ ] Implement PostgreSQL client layer
- [ ] Update database wrappers (profile_db, reflections_db, notes_db)
- [ ] Migrate all data from Astra DB
- [ ] Migrate all data from SQLite
- [ ] Load stoic passages into PostgreSQL

### **Medium Term (Weeks 3-4)**
- [ ] Update RAG pipeline to use PostgreSQL
- [ ] Update analytics engine to use PostgreSQL
- [ ] Write comprehensive tests
- [ ] Manual testing and validation
- [ ] Update documentation

### **Deployment (Week 5)**
- [ ] Create production PostgreSQL instance
- [ ] Run full migration in staging
- [ ] Deploy application
- [ ] Monitor for 1 week
- [ ] Decommission old databases

---

## 📊 Expected Improvements

| Metric | Before | After |
|--------|--------|-------|
| **Data Stores** | 5+ fragmented | 1 unified |
| **Query Complexity** | Impossible joins | Standard SQL JOIN |
| **Backup Time** | 30+ min (multiple stores) | 5 min (one database) |
| **Recovery Time** | 2+ hours (complex) | 15 min (single restore) |
| **Dev Productivity** | Low (multiple patterns) | High (standard SQL) |
| **Production Readiness** | ⚠️ Risky | ✅ Proven |
| **Scalability** | Limited | Excellent |
| **Cost** | $50+/mo (Astra + storage) | $15-30/mo (PostgreSQL) |

---

## 🚀 Next Steps

1. **Review this document** with the team
2. **Choose Option A or B**
3. **Create PostgreSQL development environment**
4. **Begin Phase 1: Planning & Setup**
5. **Track progress** against the checklist

---

## 📖 References

- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Alembic Database Migrations](https://alembic.sqlalchemy.org/)
- [SQLAlchemy ORM](https://docs.sqlalchemy.org/)
- [Database Design Best Practices](https://en.wikipedia.org/wiki/Database_normalization)
