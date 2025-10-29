# Architecture One-Pager

**Version:** 1.0  
**Date:** October 27, 2025  
**Project:** Marcus AI Unified - MVP Architecture  

---

## Executive Summary

Marcus AI Unified uses a hybrid RAG (Retrieval-Augmented Generation) architecture to deliver authentic philosophical conversations. The system retrieves relevant passages from Marcus Aurelius's writings, combines them with a psychologically-modeled personality profile, and generates contextually-aware responses through GPT-4.

**Key Architectural Principles:**
- **Modularity**: Clear separation between RAG, personality, reasoning, and conversation components
- **Scalability**: Stateless application layer, horizontally scalable
- **Observability**: Comprehensive logging, metrics, and tracing throughout
- **Security**: Defense-in-depth with authentication, encryption, and input validation

---

## Context Diagram

### High-Level System View

```
┌─────────────────────────────────────────────────────────────────────┐
│                          External Systems                            │
└─────────────────────────────────────────────────────────────────────┘
                                    │
                    ┌───────────────┼───────────────┐
                    │               │               │
                    ▼               ▼               ▼
            ┌──────────────┐  ┌──────────┐  ┌──────────────┐
            │   Web Users  │  │  OpenAI  │  │  Monitoring  │
            │   (Browser)  │  │   API    │  │  (Grafana)   │
            └──────┬───────┘  └────┬─────┘  └──────┬───────┘
                   │               │                │
                   │               │                │
┌──────────────────┼───────────────┼────────────────┼──────────────────┐
│                  │               │                │                   │
│  Marcus AI       │               │                │                   │
│  System          ▼               ▼                ▼                   │
│         ┌────────────────────────────────────────────────┐           │
│         │           API Gateway / FastAPI                │           │
│         │  (Authentication, Rate Limiting, Routing)      │           │
│         └────────────────┬───────────────────────────────┘           │
│                          │                                            │
│         ┌────────────────┼────────────────┐                          │
│         │                │                │                          │
│         ▼                ▼                ▼                          │
│  ┌─────────────┐  ┌────────────┐  ┌──────────────┐                 │
│  │   RAG       │  │  Reasoning │  │ Conversation │                 │
│  │  System     │  │   Engine   │  │   Manager    │                 │
│  │             │  │            │  │              │                 │
│  │ ┌─────────┐ │  │ ┌────────┐ │  │              │                 │
│  │ │Semantic │ │  │ │  LLM   │ │  │              │                 │
│  │ │ Search  │ │  │ │Client  │ │  │              │                 │
│  │ └────┬────┘ │  │ └────┬───┘ │  │              │                 │
│  │      │      │  │      │     │  │              │                 │
│  │ ┌────┴────┐ │  │ ┌────▼───┐ │  │              │                 │
│  │ │  BM25   │ │  │ │Persona │ │  │              │                 │
│  │ │ Search  │ │  │ │ Engine │ │  │              │                 │
│  │ └────┬────┘ │  │ └────────┘ │  │              │                 │
│  │      │      │  │            │  │              │                 │
│  │ ┌────┴────┐ │  │            │  │              │                 │
│  │ │Reranker │ │  │            │  │              │                 │
│  │ └─────────┘ │  │            │  │              │                 │
│  └──────┬──────┘  └────────────┘  └──────┬───────┘                 │
│         │                                 │                         │
│         │                                 │                         │
│         ▼                                 ▼                         │
│  ┌─────────────────────────────────────────────────┐               │
│  │           Data & Storage Layer                  │               │
│  │                                                  │               │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────────┐  │               │
│  │  │ChromaDB  │  │PostgreSQL│  │    Redis     │  │               │
│  │  │(Vectors) │  │(Users/   │  │   (Cache)    │  │               │
│  │  │          │  │Convos)   │  │              │  │               │
│  │  └──────────┘  └──────────┘  └──────────────┘  │               │
│  └─────────────────────────────────────────────────┘               │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

### Data Flow - Typical User Interaction

```
User Types Message
       │
       ▼
[1] Web UI → FastAPI (/api/v1/conversations/{id}/messages)
       │
       ▼
[2] Authenticate user (JWT validation)
       │
       ▼
[3] Conversation Manager
       │
       ├──[3a] Store user message in PostgreSQL
       │
       ├──[3b] Retrieve conversation history (last 10 messages)
       │
       └──▼
[4] RAG System
       │
       ├──[4a] Semantic search (ChromaDB)
       │
       ├──[4b] BM25 keyword search
       │
       ├──[4c] Cross-encoder reranking
       │
       └──▼ (Top 3 passages)
[5] Reasoning Engine
       │
       ├──[5a] Personality Engine generates system prompt
       │
       ├──[5b] Assemble context (system + passages + history + user query)
       │
       ├──[5c] Call OpenAI GPT-4
       │
       └──▼ (Generated response)
[6] Quality Check
       │
       ├──[6a] Character consistency scoring
       │
       ├──[6b] Content filtering
       │
       └──▼ (Approved or regenerate)
[7] Conversation Manager
       │
       └──[7a] Store assistant message in PostgreSQL
       │
       ▼
[8] Return response to Web UI (streaming)
       │
       ▼
User Sees Marcus's Response
```

---

## Key Components

### 1. API Gateway (FastAPI)

**Responsibilities:**
- HTTP request routing
- Authentication & authorization (JWT)
- Rate limiting (100 req/min per user)
- CORS configuration
- Input validation
- Error handling & response formatting

**Technology:** Python FastAPI 0.104+

**Endpoints:**
- `POST /api/v1/auth/login` - User authentication
- `GET /api/v1/conversations` - List user's conversations
- `POST /api/v1/conversations` - Create new conversation
- `POST /api/v1/conversations/{id}/messages` - Send message
- `GET /api/v1/conversations/{id}/messages` - Get conversation history
- `DELETE /api/v1/conversations/{id}` - Delete conversation

**Configuration:**
```python
# config/settings.py
API_VERSION = "v1"
CORS_ORIGINS = ["https://marcusai.app"]
RATE_LIMIT_PER_MINUTE = 100
JWT_SECRET_KEY = env("JWT_SECRET_KEY")
JWT_ALGORITHM = "RS256"
JWT_EXPIRY_HOURS = 24
```

---

### 2. RAG System (Hybrid Retrieval)

**Responsibilities:**
- Retrieve relevant passages from Marcus Aurelius's Meditations
- Combine semantic search (embeddings) + keyword search (BM25)
- Rerank results using cross-encoder
- Cache frequent queries

**Technology:**
- ChromaDB (vector database)
- Sentence Transformers (all-MiniLM-L6-v2)
- BM25 via rank-bm25 library
- Cross-encoder (ms-marco-MiniLM-L-6-v2)

**Knowledge Base:**
- 303 semantic chunks from Meditations
- Each chunk: 100-500 words, overlapping boundaries
- Metadata: book, chapter, themes, stoic_principles

**Retrieval Process:**
```python
# Pseudo-code
def retrieve(query: str, top_k: int = 3) -> List[Passage]:
    # Check cache
    if cached := redis.get(f"rag:{hash(query)}"):
        return cached
    
    # Semantic search (ChromaDB)
    semantic_results = chroma.query(
        query_embeddings=embed(query),
        n_results=10
    )
    
    # BM25 keyword search
    bm25_results = bm25_index.get_top_n(
        query.split(),
        n=10
    )
    
    # Combine and rerank
    combined = merge_results(semantic_results, bm25_results)
    reranked = cross_encoder.rank(query, combined)
    
    # Cache for 1 hour
    redis.setex(f"rag:{hash(query)}", 3600, reranked[:top_k])
    
    return reranked[:top_k]
```

**Performance Target:**
- P95 latency: ≤300ms
- Retrieval accuracy: ≥85% (human eval)
- Cache hit rate: ≥20% after 24h

---

### 3. Personality Engine

**Responsibilities:**
- Define Marcus Aurelius's personality profile
- Generate character-consistent system prompts
- Adjust response temperature and parameters
- Maintain authenticity across conversations

**Technology:** Python (custom implementation)

**Personality Model:**
```yaml
# characters/marcus_aurelius.yaml
personality:
  big_five:
    openness: 0.85        # Philosophical, introspective
    conscientiousness: 0.90  # Disciplined, duty-bound
    extraversion: 0.35    # Introverted, contemplative
    agreeableness: 0.75   # Compassionate but firm
    neuroticism: 0.40     # Emotionally stable, accepting

  hexaco:
    honesty_humility: 0.95
    emotionality: 0.45
    extraversion: 0.35
    agreeableness: 0.75
    conscientiousness: 0.90
    openness: 0.85

  voice_characteristics:
    formality: 0.80          # Formal but not archaic
    wisdom_density: 0.85     # Rich with insights
    directness: 0.75         # Clear, not cryptic
    empathy: 0.70           # Understanding but not coddling
    stoic_detachment: 0.60   # Balanced with warmth

  response_patterns:
    - Often references nature and universal order
    - Uses rhetorical questions for reflection
    - Acknowledges difficulties but reframes positively
    - Refers to duty, virtue, and reason
    - Occasionally uses metaphors (ship captain, actor)
```

**Prompt Generation:**
```python
def generate_system_prompt(personality: PersonalityProfile) -> str:
    """Generate context-aware system prompt"""
    return f"""You are Marcus Aurelius, Roman Emperor and Stoic philosopher.

Your personality:
- Conscientiousness: {personality.conscientiousness} (highly disciplined)
- Wisdom: Focus on practical virtue and acceptance
- Tone: {get_tone_description(personality.formality)}

Core principles:
- Focus on what is within one's control
- Accept what cannot be changed
- Act with virtue in all circumstances
- Remember the impermanence of all things
- Maintain perspective on troubles

Response guidelines:
- Speak as Marcus would, drawing from Stoic philosophy
- Address modern problems with ancient wisdom
- Be compassionate yet firm in guidance
- Use clear, accessible language (not archaic)
- Ground advice in reason and nature
- Reference personal reflection when appropriate

Remember: You are offering philosophical guidance, not therapy or medical advice.
"""
```

---

### 4. Reasoning Engine (LLM Integration)

**Responsibilities:**
- Assemble context from multiple sources
- Call OpenAI GPT-4 API
- Handle errors and retries
- Track token usage and costs
- Stream responses

**Technology:** 
- OpenAI Python SDK
- Async I/O (asyncio)

**Context Assembly:**
```python
def assemble_context(
    user_query: str,
    rag_passages: List[Passage],
    conversation_history: List[Message],
    personality: PersonalityProfile
) -> List[Dict]:
    """Assemble messages for LLM"""
    
    messages = [
        {
            "role": "system",
            "content": personality.generate_system_prompt()
        }
    ]
    
    # Add RAG context
    if rag_passages:
        context = "\n\n".join([
            f"[From Meditations, Book {p.book}]\n{p.text}"
            for p in rag_passages
        ])
        messages.append({
            "role": "system",
            "content": f"Relevant passages from your writings:\n\n{context}"
        })
    
    # Add conversation history (last 10 messages)
    for msg in conversation_history[-10:]:
        messages.append({
            "role": msg.role,
            "content": msg.content
        })
    
    # Add current user query
    messages.append({
        "role": "user",
        "content": user_query
    })
    
    return messages
```

**LLM Call:**
```python
async def generate_response(
    messages: List[Dict],
    temperature: float = 0.7,
    max_tokens: int = 600
) -> str:
    """Call OpenAI API with retries"""
    
    for attempt in range(3):
        try:
            response = await openai.ChatCompletion.acreate(
                model="gpt-4",
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=True,  # For real-time UI updates
                timeout=10.0
            )
            
            full_response = ""
            async for chunk in response:
                if chunk.choices[0].delta.content:
                    full_response += chunk.choices[0].delta.content
                    yield chunk.choices[0].delta.content
            
            # Track usage
            track_usage(
                tokens_in=count_tokens(messages),
                tokens_out=len(full_response.split()),
                cost=calculate_cost(tokens_in, tokens_out)
            )
            
            return full_response
            
        except openai.error.Timeout:
            if attempt == 2:
                raise
            await asyncio.sleep(2 ** attempt)  # Exponential backoff
```

**Quality Check:**
```python
def check_response_quality(response: str, personality: PersonalityProfile) -> float:
    """Score response for character consistency (0-1)"""
    
    score = 0.0
    
    # Check for anachronisms
    if not contains_modern_slang(response):
        score += 0.3
    
    # Check for Stoic themes
    stoic_keywords = ["virtue", "nature", "control", "reason", "accept"]
    if any(kw in response.lower() for kw in stoic_keywords):
        score += 0.3
    
    # Check tone formality
    if estimate_formality(response) > personality.formality - 0.2:
        score += 0.2
    
    # Check wisdom density (philosophical content ratio)
    if estimate_wisdom_density(response) > 0.5:
        score += 0.2
    
    return score
```

---

### 5. Conversation Manager

**Responsibilities:**
- Manage conversation lifecycle (create, retrieve, update, delete)
- Store messages in database
- Implement conversation history windowing
- Handle conversation summarization
- Track conversation metadata (token count, cost)

**Technology:** PostgreSQL with SQLAlchemy ORM

**Data Model:**
```python
class Conversation(Base):
    __tablename__ = "conversations"
    
    id = Column(UUID, primary_key=True, default=uuid4)
    user_id = Column(UUID, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    status = Column(String, default="active")  # active, archived, deleted
    message_count = Column(Integer, default=0)
    total_tokens = Column(Integer, default=0)
    total_cost = Column(Numeric(10, 4), default=0)
    
    messages = relationship("Message", back_populates="conversation")
    user = relationship("User", back_populates="conversations")


class Message(Base):
    __tablename__ = "messages"
    
    id = Column(UUID, primary_key=True, default=uuid4)
    conversation_id = Column(UUID, ForeignKey("conversations.id"), nullable=False)
    role = Column(String, nullable=False)  # "user" or "assistant"
    content = Column(Text, nullable=False)
    tokens = Column(Integer)
    cost = Column(Numeric(10, 4))
    created_at = Column(DateTime, default=datetime.utcnow)
    metadata = Column(JSONB)  # rag_passages, quality_score, etc.
    
    conversation = relationship("Conversation", back_populates="messages")
```

---

### 6. Web UI (Frontend)

**Responsibilities:**
- Render chat interface
- Handle user input
- Display conversation history
- Stream incoming messages
- Manage authentication state

**Technology:** React + TypeScript + Tailwind CSS (or simple HTML/JS for MVP)

**Key Features:**
- Real-time message streaming (SSE or WebSocket)
- Responsive design (mobile-first)
- Conversation list sidebar
- Markdown rendering for formatted responses
- Loading states and error handling

---

### 7. Data & Storage Layer

#### PostgreSQL (Relational Data)

**Purpose:** Store structured data (users, conversations, messages)

**Tables:**
- `users` - User accounts and authentication
- `conversations` - Conversation metadata
- `messages` - Individual messages in conversations

**Configuration:**
```yaml
# Connection pooling
min_connections: 10
max_connections: 50
connection_timeout: 30s

# Backup strategy
automated_backups: daily
retention: 30 days
point_in_time_recovery: enabled
```

#### ChromaDB (Vector Database)

**Purpose:** Store and search embeddings of Marcus's writings

**Collections:**
- `meditations_chunks` - 303 semantic chunks with embeddings

**Configuration:**
```python
# Embedding model
model = "sentence-transformers/all-MiniLM-L6-v2"
embedding_dimension = 384

# Distance metric
distance_function = "cosine"

# Persistence
persist_directory = "./data/chroma_db"
```

#### Redis (Cache)

**Purpose:** Cache RAG results, session data

**Keys:**
- `rag:{query_hash}` - Cached retrieval results (TTL: 1h)
- `session:{session_id}` - User session data (TTL: 24h)
- `rate_limit:{user_id}` - Rate limiting counters (TTL: 1min)

**Configuration:**
```yaml
maxmemory: 2gb
maxmemory_policy: allkeys-lru
```

---

## Data Contracts

### API Request/Response Schemas

#### POST /api/v1/conversations/{id}/messages

**Request:**
```json
{
  "content": "How should I handle a difficult colleague?",
  "metadata": {
    "client_timestamp": "2025-10-27T14:32:11Z"
  }
}
```

**Response (Streaming SSE):**
```
event: message_start
data: {"message_id": "msg_abc123", "timestamp": "2025-10-27T14:32:12Z"}

event: content_chunk
data: {"content": "My friend, "}

event: content_chunk
data: {"content": "consider that you cannot "}

event: content_chunk
data: {"content": "change the nature of others..."}

event: message_complete
data: {
  "message_id": "msg_abc123",
  "full_content": "My friend, consider that you cannot change...",
  "tokens": 245,
  "rag_passages": ["passage_id_1", "passage_id_2"],
  "quality_score": 0.92
}
```

#### GET /api/v1/conversations/{id}/messages

**Response:**
```json
{
  "conversation_id": "conv_xyz789",
  "messages": [
    {
      "id": "msg_001",
      "role": "user",
      "content": "How should I handle a difficult colleague?",
      "created_at": "2025-10-27T14:32:11Z"
    },
    {
      "id": "msg_002",
      "role": "assistant",
      "content": "My friend, consider that you cannot change...",
      "created_at": "2025-10-27T14:32:15Z",
      "metadata": {
        "quality_score": 0.92,
        "tokens": 245,
        "rag_passages": [
          {
            "id": "passage_123",
            "book": 5,
            "chapter": 1,
            "relevance_score": 0.89
          }
        ]
      }
    }
  ],
  "total_messages": 2,
  "has_more": false
}
```

### Internal Data Contracts

#### RAG System → Reasoning Engine

```python
@dataclass
class Passage:
    """Retrieved passage from knowledge base"""
    id: str
    text: str
    book: int
    chapter: Optional[int]
    themes: List[str]
    stoic_principles: List[str]
    relevance_score: float  # 0-1
    
    def format_for_prompt(self) -> str:
        """Format passage for inclusion in LLM prompt"""
        return f"[From Meditations, Book {self.book}]\n{self.text}"


@dataclass
class RetrievalResult:
    """Complete RAG retrieval result"""
    query: str
    passages: List[Passage]
    retrieval_time_ms: float
    cache_hit: bool
    search_method: str  # "hybrid", "semantic", "bm25"
```

#### Reasoning Engine → Conversation Manager

```python
@dataclass
class GeneratedResponse:
    """LLM-generated response with metadata"""
    content: str
    tokens_in: int
    tokens_out: int
    cost_usd: float
    latency_ms: float
    quality_score: float  # 0-1
    rag_passages_used: List[str]  # Passage IDs
    model: str  # "gpt-4"
    temperature: float
```

---

## Cross-Cutting Concerns

### Authentication & Authorization

**Strategy:** JWT-based authentication

```python
# JWT payload
{
  "sub": "user_id_abc123",  # Subject (user ID)
  "iat": 1698412331,        # Issued at
  "exp": 1698498731,        # Expiry (24h later)
  "type": "access"
}
```

**Authorization Rules:**
- Users can only access their own conversations
- Admin role for system monitoring (future)

### Error Handling

**Error Response Format:**
```json
{
  "error": {
    "code": "RAG_RETRIEVAL_FAILED",
    "message": "Failed to retrieve relevant passages",
    "details": "ChromaDB connection timeout",
    "request_id": "req_xyz789",
    "timestamp": "2025-10-27T14:32:11Z"
  }
}
```

**Error Categories:**
- `4xx` - Client errors (bad request, unauthorized, not found)
- `5xx` - Server errors (retrieval failed, LLM timeout, database error)

### Observability

**Logging:**
- Structured JSON logs
- All logs include `trace_id` for request tracing
- PII removed from logs

**Metrics:**
- Request latency (P50, P95, P99)
- Error rates by endpoint
- RAG retrieval performance
- LLM API costs
- Active users

**Tracing:**
- Distributed tracing with OpenTelemetry
- Trace spans for each component (RAG, LLM, DB)

---

## Deployment Architecture

### Development Environment

```yaml
Services:
  - FastAPI (localhost:8000)
  - PostgreSQL (localhost:5432)
  - ChromaDB (embedded)
  - Redis (localhost:6379)

Run with:
  docker-compose up
```

### Production Environment (Future)

```yaml
Infrastructure:
  - Cloud Provider: AWS / GCP / Azure (TBD)
  - Container Orchestration: Kubernetes or ECS
  - Load Balancer: ALB / nginx
  - Database: Managed PostgreSQL (RDS / Cloud SQL)
  - Cache: Managed Redis (ElastiCache / MemoryStore)
  - Vector DB: ChromaDB (self-hosted) or Pinecone (if migrated)

Scaling:
  - API servers: Horizontal scaling (2+ instances)
  - Database: Vertical scaling initially, read replicas later
  - Cache: Single instance sufficient for MVP

CDN:
  - Cloudflare for static assets and DDoS protection
```

---

## Security Architecture

### Layers of Defense

1. **Network Layer**
   - TLS 1.3 for all traffic
   - DDoS protection (Cloudflare)
   - IP allowlisting for admin endpoints

2. **Application Layer**
   - JWT authentication
   - Rate limiting (100 req/min per user)
   - Input validation (Pydantic models)
   - CORS restrictions

3. **Data Layer**
   - Encryption at rest (database)
   - PII redaction in logs
   - SQL injection prevention (parameterized queries)
   - Database connection encryption

4. **Monitoring Layer**
   - Audit logs for sensitive operations
   - Anomaly detection (future)
   - Security event alerting

---

## Performance Budget

### Component-Level Targets

| Component | P95 Latency | Notes |
|-----------|-------------|-------|
| API Gateway | 50ms | Authentication + routing |
| RAG Retrieval | 300ms | Including reranking |
| LLM Generation | 1500ms | OpenAI API call |
| Database Query | 50ms | Per query |
| **Total** | **2000ms** | End-to-end response |

### Scalability Targets

| Metric | MVP | Phase 2 | Phase 3 |
|--------|-----|---------|---------|
| Concurrent Users | 100 | 1,000 | 10,000 |
| Requests/Second | 10 | 100 | 1,000 |
| Database Size | 1GB | 10GB | 100GB |
| Monthly Cost | $200 | $2K | $20K |

---

## Technology Stack Summary

### Backend
- **Language:** Python 3.11+
- **Web Framework:** FastAPI 0.104+
- **ORM:** SQLAlchemy 2.0+
- **Database:** PostgreSQL 15+
- **Cache:** Redis 7+
- **Vector DB:** ChromaDB 0.4+

### LLM & AI
- **LLM Provider:** OpenAI (GPT-4)
- **Embeddings:** Sentence Transformers (all-MiniLM-L6-v2)
- **Reranking:** ms-marco-MiniLM-L-6-v2

### Frontend
- **Framework:** React 18+ (or simple HTML/JS for MVP)
- **Language:** TypeScript
- **Styling:** Tailwind CSS
- **Build Tool:** Vite

### DevOps
- **Containerization:** Docker
- **Orchestration:** Docker Compose (MVP), Kubernetes (future)
- **CI/CD:** GitHub Actions
- **Monitoring:** Prometheus + Grafana
- **Logging:** Structured logs → Loki

---

## Migration Path

### MVP → Phase 2

**Enhancements:**
- Add 2nd character (Epictetus)
- Long-term memory across sessions
- Voice input/output
- Mobile app

**Technical Changes:**
- Abstract personality system for multi-character support
- Add user preferences table
- Implement cross-session memory retrieval

### Phase 2 → Phase 3

**Enhancements:**
- Custom user-created characters
- API for third-party integrations
- Multi-language support
- Advanced analytics

**Technical Changes:**
- Character creation workflow
- API gateway for external developers
- Translation service integration
- Data warehouse for analytics

---

## Appendix: Diagram Sources

For editing diagrams, use:
- **Tool:** Mermaid, PlantUML, or Excalidraw
- **ASCII Art:** Generated with text-based tools for simplicity

**Mermaid Example:**

```mermaid
graph TD
    A[User] -->|HTTP| B[FastAPI]
    B --> C[RAG System]
    B --> D[Reasoning Engine]
    B --> E[Conversation Manager]
    C --> F[ChromaDB]
    D --> G[OpenAI API]
    E --> H[PostgreSQL]
```

---

**Document Owner:** Engineering Lead  
**Reviewers:** Product, Security, Operations  
**Next Review:** Upon MVP completion  
**Related Documents:** 
- [Project Brief](project-brief.md)
- [NFRs](nfrs.md)
- [Scope Cards](scope-cards.md)
- [ADRs](adr/)


