# Scope Cards - Marcus AI MVP

**Version:** 1.0  
**Date:** October 27, 2025  
**Sprint:** MVP - Weeks 1-2  

---

## Scope Card Template

Each scope card follows this structure:
- **Outcome**: One-sentence description of what success looks like
- **In Scope**: What we're building
- **Out of Scope**: What we're explicitly NOT building
- **Affected Interfaces**: Systems/components that will change
- **Known Complications**: Risks and challenges identified upfront
- **Definition of Done**: Specific, testable acceptance criteria

---

## SC-001: LLM Integration & Response Generation

### Outcome

Marcus AI generates contextually-aware, philosophically consistent responses using GPT-4 with personality-weighted prompting, achieving >90% character consistency in test scenarios.

### In Scope

✅ **OpenAI API Integration**
- GPT-4 client with error handling and retries
- Async request handling for better performance
- Token counting and cost tracking
- Response streaming support

✅ **Prompt Engineering**
- System prompt incorporating Marcus's personality profile
- Dynamic context assembly (RAG passages + conversation history)
- Temperature and parameter tuning for consistency
- Few-shot examples for voice calibration

✅ **Response Quality Controls**
- Character consistency scoring (0-1 scale)
- Inappropriate content filtering
- Response length management (200-600 tokens)
- Fallback responses for API failures

✅ **Cost Optimization**
- Prompt compression techniques
- Conversation history summarization
- Response caching for similar queries

### Out of Scope

❌ Fine-tuning custom models (using base GPT-4 only)  
❌ Multi-model routing (GPT-4 only for MVP)  
❌ Image generation or multimodal responses  
❌ Voice/audio generation  
❌ Real-time web search integration  

### Affected Interfaces

**Modified Components:**
- `src/core/reasoning_engine.py` - Complete refactor of LLM integration
- `src/core/personality.py` - Add prompt generation methods
- `config/prompts.py` - New prompt templates
- `config/model_config.py` - OpenAI configuration

**New Components:**
- `src/integrations/openai_client.py` - OpenAI API wrapper
- `src/core/response_quality.py` - Quality checking logic

**Integration Points:**
- RAG system (receives passages as input)
- Conversation memory (receives history as input)
- Web API (returns generated responses)

### Known Complications

⚠️ **LLM Inconsistency**: Even with careful prompting, GPT-4 may occasionally break character
- *Mitigation*: Implement quality scoring and regeneration for low-scoring responses

⚠️ **API Latency**: OpenAI API can have variable latency (500ms - 3s)
- *Mitigation*: Set timeout at 10s, implement retry logic, stream responses

⚠️ **Cost Overruns**: Token usage may exceed budget if not carefully controlled
- *Mitigation*: Implement strict prompt length limits, monitor costs in real-time

⚠️ **API Rate Limits**: OpenAI has rate limits (10K TPM for tier 1)
- *Mitigation*: Implement request queuing and backoff strategies

### Definition of Done

**Functional Requirements:**
- [ ] GPT-4 API successfully generates responses for 100 test queries
- [ ] Character consistency score averages ≥0.90 on 50-query test set
- [ ] Response time P95 ≤2 seconds (including RAG retrieval)
- [ ] Cost per response ≤$0.08 on average
- [ ] Inappropriate content filter catches 100% of test cases

**Technical Requirements:**
- [ ] Error handling covers all OpenAI API error types
- [ ] Retry logic implemented with exponential backoff
- [ ] Timeout protection prevents requests hanging >10s
- [ ] Token counting accurately tracks usage
- [ ] Response streaming works in web interface

**Quality Requirements:**
- [ ] 10 philosophy experts rate responses 4+/5 for authenticity
- [ ] Zero instances of modern slang or anachronistic language in 100-response sample
- [ ] System maintains personality under adversarial prompting (10 test cases)

**Documentation:**
- [ ] Prompt engineering decisions documented
- [ ] API integration guide written
- [ ] Cost optimization strategies documented
- [ ] Troubleshooting guide for common API issues

---

## SC-002: Conversation Memory System

### Outcome

Marcus AI maintains contextually-aware conversations by storing, retrieving, and summarizing conversation history, enabling natural multi-turn dialogues with reference to previous exchanges within a session.

### In Scope

✅ **Session Management**
- Create/retrieve conversation sessions
- Associate messages with sessions
- Session timeout handling (24-hour expiry)
- Session ID generation and validation

✅ **Message Storage**
- Store user and assistant messages in PostgreSQL
- Include metadata (timestamp, token count, cost)
- Link messages to sessions and users
- Support message editing/deletion

✅ **Context Window Management**
- Retrieve last N messages for context
- Implement sliding window (last 10 exchanges)
- Conversation summarization after 10+ exchanges
- Token budget management for context

✅ **Memory Retrieval**
- Fetch conversation history for session
- Format history for LLM prompt inclusion
- Support conversation export/download

### Out of Scope

❌ Long-term memory across sessions (Phase 2)  
❌ Semantic search across conversation history  
❌ Conversation branching or alternate timelines  
❌ Multi-user shared conversations  
❌ Real-time collaborative editing  

### Affected Interfaces

**Modified Components:**
- `src/database/notes_db.py` - Rename/repurpose for conversation storage
- `src/utils/session.py` - Enhance session management

**New Components:**
- `src/core/conversation_manager.py` - Conversation logic
- `database/schema.sql` - New conversations and messages tables

**Database Schema Changes:**

```sql
CREATE TABLE conversations (
    id UUID PRIMARY KEY,
    user_id UUID NOT NULL,
    created_at TIMESTAMP NOT NULL,
    updated_at TIMESTAMP NOT NULL,
    status VARCHAR(20) NOT NULL,
    message_count INT DEFAULT 0,
    total_tokens INT DEFAULT 0,
    total_cost DECIMAL(10,4) DEFAULT 0
);

CREATE TABLE messages (
    id UUID PRIMARY KEY,
    conversation_id UUID REFERENCES conversations(id),
    role VARCHAR(20) NOT NULL,  -- 'user' or 'assistant'
    content TEXT NOT NULL,
    tokens INT,
    cost DECIMAL(10,4),
    created_at TIMESTAMP NOT NULL,
    metadata JSONB
);
```

### Known Complications

⚠️ **Context Window Limits**: GPT-4 has 8K-128K token limits
- *Mitigation*: Implement automatic summarization and sliding window

⚠️ **Database Growth**: Conversation storage can grow rapidly
- *Mitigation*: Implement data retention policy (90 days), archival strategy

⚠️ **Concurrent Updates**: Multiple requests in same session could conflict
- *Mitigation*: Use database transactions, optimistic locking

⚠️ **Privacy Concerns**: Storing user conversations is sensitive
- *Mitigation*: Encryption at rest, clear retention policy, user deletion API

### Definition of Done

**Functional Requirements:**
- [ ] Users can start new conversations
- [ ] Messages are stored and retrieved correctly
- [ ] Conversation history included in LLM prompts
- [ ] Conversations timeout after 24 hours of inactivity
- [ ] Users can view conversation history in UI
- [ ] Users can delete conversations (with confirmation)

**Technical Requirements:**
- [ ] Database schema created and migrated
- [ ] CRUD operations for conversations and messages
- [ ] Transaction safety for concurrent operations
- [ ] Efficient queries (indexed on user_id, conversation_id)
- [ ] Token counting accurate for context budget

**Quality Requirements:**
- [ ] Load test: 100 concurrent users, 10 conversations each
- [ ] Context window stays under token limits in 100 test conversations
- [ ] Summarization maintains key context in blind test (5 samples)
- [ ] No data loss in failure scenarios (DB connection drop, etc.)

**Documentation:**
- [ ] Database schema documented
- [ ] API endpoints documented
- [ ] Data retention policy published
- [ ] Privacy implications documented

---

## SC-003: Web Interface & Chat UI

### Outcome

Users can interact with Marcus AI through a clean, responsive web interface featuring real-time chat, conversation history, and intuitive UX, achieving >4/5 usability rating from 10 test users.

### In Scope

✅ **Chat Interface**
- Message input with multi-line support
- Message display (user vs assistant styling)
- Real-time message streaming
- Loading states and typing indicators
- Error message display

✅ **Conversation Management**
- Start new conversation button
- Conversation list sidebar
- Switch between conversations
- Delete conversation option

✅ **User Experience**
- Responsive design (desktop, tablet, mobile)
- Keyboard shortcuts (Enter to send, Shift+Enter for newline)
- Auto-scroll to latest message
- Message timestamps
- Character counter for input

✅ **Basic Authentication**
- Simple login page
- Session management
- Logout functionality
- Protected routes

### Out of Scope

❌ Advanced social features (sharing, likes, comments)  
❌ Multi-character selection (Marcus only for MVP)  
❌ Voice input/output  
❌ Rich text editing or markdown rendering  
❌ Mobile native app  
❌ Social authentication (Google/Facebook login)  

### Affected Interfaces

**New Components:**
- `src/api/routes/conversations.py` - Conversation API endpoints
- `src/api/routes/auth.py` - Authentication endpoints
- `frontend/` directory - New React/Vue/Svelte app (TBD)

**API Endpoints:**

```
POST   /api/v1/auth/login
POST   /api/v1/auth/logout
GET    /api/v1/auth/me

GET    /api/v1/conversations
POST   /api/v1/conversations
GET    /api/v1/conversations/{id}
DELETE /api/v1/conversations/{id}

POST   /api/v1/conversations/{id}/messages
GET    /api/v1/conversations/{id}/messages
```

**Tech Stack Decision:**
- Backend: FastAPI (existing)
- Frontend: React + TypeScript (or simple HTML/JS for MVP)
- Styling: Tailwind CSS
- Deployment: Docker containers

### Known Complications

⚠️ **Response Streaming**: Implementing SSE or WebSocket for real-time responses
- *Mitigation*: Use Server-Sent Events (SSE) for simplicity in MVP

⚠️ **Mobile Responsiveness**: Chat UIs can be tricky on mobile
- *Mitigation*: Test on multiple devices, use mobile-first design

⚠️ **Authentication Security**: JWT implementation needs to be secure
- *Mitigation*: Use proven library (PyJWT), follow OWASP guidelines

⚠️ **CORS Configuration**: Frontend-backend communication setup
- *Mitigation*: Configure CORS properly, test cross-origin requests

### Definition of Done

**Functional Requirements:**
- [ ] Users can register and login
- [ ] Users can start new conversations
- [ ] Users can send messages and see Marcus's responses
- [ ] Messages stream in real-time (not all at once)
- [ ] Users can view conversation history
- [ ] Users can delete conversations
- [ ] Users can logout

**Technical Requirements:**
- [ ] API endpoints implemented and documented
- [ ] Frontend deployed and accessible
- [ ] Authentication working with JWT
- [ ] CORS configured correctly
- [ ] HTTPS enabled in production
- [ ] Mobile responsive (tested on iOS and Android)

**UX Requirements:**
- [ ] UI loads in <2 seconds
- [ ] Chat feels responsive (immediate feedback on send)
- [ ] Error messages are clear and actionable
- [ ] Design is clean and minimal (not cluttered)
- [ ] 10 test users rate usability 4+/5

**Accessibility:**
- [ ] Keyboard navigation works
- [ ] Screen reader compatible (basic ARIA labels)
- [ ] Sufficient color contrast (WCAG AA)

**Documentation:**
- [ ] User guide for basic features
- [ ] API documentation (Swagger/OpenAPI)
- [ ] Deployment instructions
- [ ] Environment setup guide

---

## SC-004: RAG System Optimization & Integration

### Outcome

RAG system reliably retrieves relevant Stoic passages with ≥85% accuracy and ≤300ms P95 latency, seamlessly integrating with LLM to provide authentic, grounded responses.

### In Scope

✅ **Retrieval Performance**
- Optimize vector search queries
- Tune BM25 parameters
- Optimize cross-encoder reranking
- Implement query caching

✅ **Retrieval Quality**
- Evaluate relevance of retrieved passages
- Tune retrieval parameters (top-k, thresholds)
- Handle edge cases (no relevant passages)
- Query expansion/reformulation

✅ **Integration with LLM**
- Format retrieved passages for prompts
- Passage selection logic (max tokens)
- Fallback behavior when retrieval fails
- Citation/source tracking

✅ **Monitoring**
- Log retrieval latency
- Track relevance scores
- Monitor cache hit rates
- Alert on retrieval failures

### Out of Scope

❌ Adding new knowledge sources beyond Meditations  
❌ Real-time knowledge base updates  
❌ User-provided document upload  
❌ Multi-lingual retrieval  
❌ Question answering over structured data  

### Affected Interfaces

**Modified Components:**
- `src/core/rag_system.py` - Performance optimizations
- `src/integrations/rag_pipeline.py` - Integration logic
- `data/knowledge_base/` - Validation of existing chunks

**New Components:**
- `src/core/query_processor.py` - Query preprocessing
- `src/core/passage_formatter.py` - Format passages for prompts

**Integration Points:**
- ChromaDB (vector database)
- LLM client (receives formatted passages)
- Monitoring system (logs metrics)

### Known Complications

⚠️ **Relevance Evaluation**: Measuring retrieval quality is subjective
- *Mitigation*: Create gold standard test set with human-labeled relevance

⚠️ **Latency Variance**: Vector search can have variable latency
- *Mitigation*: Set strict timeouts, implement caching, monitor P95/P99

⚠️ **ChromaDB Performance**: May degrade with concurrent queries
- *Mitigation*: Load test, consider connection pooling or migration to production vector DB

⚠️ **Query Understanding**: Users may phrase questions in ways that don't match knowledge base
- *Mitigation*: Query reformulation, synonym expansion, fallback to general responses

### Definition of Done

**Functional Requirements:**
- [ ] RAG retrieves passages for 100% of test queries (no crashes)
- [ ] Retrieved passages are relevant ≥85% of the time (human eval)
- [ ] System gracefully handles queries with no relevant passages
- [ ] Passages are properly formatted in LLM prompts
- [ ] Citations track back to source passages

**Performance Requirements:**
- [ ] P95 retrieval latency ≤300ms
- [ ] P99 retrieval latency ≤500ms
- [ ] Cache hit rate ≥20% after 24 hours of usage
- [ ] Handles 10 QPS without degradation

**Quality Requirements:**
- [ ] Test set of 50 queries with gold standard passages
- [ ] Retrieval achieves ≥85% Precision@3
- [ ] Zero queries return empty results inappropriately
- [ ] LLM responses demonstrate grounding in retrieved passages

**Documentation:**
- [ ] RAG architecture documented
- [ ] Retrieval parameters and tuning explained
- [ ] Query preprocessing logic documented
- [ ] Troubleshooting guide for retrieval issues

---

## SC-005: Quality Assurance & Testing Framework

### Outcome

Comprehensive testing framework validates system quality across retrieval, generation, and integration, with automated tests catching regressions before production deployment.

### In Scope

✅ **Unit Tests**
- Core logic (personality, RAG, conversation manager)
- Utility functions
- Data models
- 80%+ code coverage target

✅ **Integration Tests**
- RAG system end-to-end
- LLM integration end-to-end
- API endpoints
- Database operations

✅ **Quality Evaluation**
- Character consistency test suite
- Response quality rubric
- Retrieval relevance evaluation
- Regression test set (50+ queries)

✅ **Performance Tests**
- Load testing (100 concurrent users)
- Stress testing (5x expected load)
- Latency benchmarking
- Cost per conversation validation

✅ **CI/CD Pipeline**
- Automated test execution on commit
- Linting and code quality checks
- Security vulnerability scanning
- Deployment automation

### Out of Scope

❌ Formal penetration testing (defer to pre-launch)  
❌ User acceptance testing with real users (manual process)  
❌ A/B testing framework (Phase 2)  
❌ Chaos engineering / failure injection  

### Affected Interfaces

**New Components:**
- `tests/unit/` - Unit test suite
- `tests/integration/` - Integration test suite
- `tests/quality/` - Quality evaluation tests
- `tests/performance/` - Load/stress tests
- `.github/workflows/` or similar - CI/CD configuration

**Tools:**
- pytest for test execution
- pytest-cov for coverage
- locust or k6 for load testing
- pre-commit hooks for linting

### Known Complications

⚠️ **LLM Non-Determinism**: GPT-4 outputs vary, making tests flaky
- *Mitigation*: Use temperature=0 for tests, test properties not exact strings

⚠️ **Test Data Management**: Need realistic test data without exposing real user data
- *Mitigation*: Create synthetic test data, use fixtures

⚠️ **Mocking External APIs**: OpenAI API calls need mocking in tests
- *Mitigation*: Use pytest-mock, create mock responses library

⚠️ **Performance Test Environment**: Need production-like environment
- *Mitigation*: Use Docker Compose for local testing, staging environment for full tests

### Definition of Done

**Test Coverage:**
- [ ] 80%+ code coverage on core modules
- [ ] 100% coverage on critical paths (authentication, data storage)
- [ ] All API endpoints have integration tests
- [ ] Edge cases identified and tested

**Quality Tests:**
- [ ] 50-query regression test set created
- [ ] Character consistency test suite (20+ test cases)
- [ ] Response quality rubric documented and validated
- [ ] All tests passing in CI/CD

**Performance Tests:**
- [ ] Load test with 100 concurrent users passes
- [ ] Stress test at 500 concurrent users identified breaking points
- [ ] Latency benchmarks recorded as baseline
- [ ] Cost per conversation validated with real API calls

**CI/CD:**
- [ ] GitHub Actions (or equivalent) configured
- [ ] Tests run automatically on every PR
- [ ] Linting and security scanning enabled
- [ ] Deployment to staging automated
- [ ] Production deployment requires manual approval

**Documentation:**
- [ ] Testing guide for developers
- [ ] How to run tests locally
- [ ] CI/CD pipeline documentation
- [ ] Quality standards documented

---

## Cross-Cutting Concerns

### Logging & Monitoring

**Applies to all scope cards:**
- All components emit structured logs
- Performance metrics tracked (latency, cost)
- Error tracking with stack traces
- User analytics (privacy-preserving)

### Security

**Applies to all scope cards:**
- Input validation on all API endpoints
- SQL injection prevention
- XSS prevention in web UI
- Rate limiting on API endpoints
- PII protection in logs

### Documentation

**Applies to all scope cards:**
- Code comments for complex logic
- API documentation (OpenAPI spec)
- Architecture diagrams updated
- README files for new components

---

## Dependencies & Sequencing

### Parallel Work (can be done simultaneously)

- **SC-001 (LLM Integration)** + **SC-004 (RAG Optimization)** - Different developers
- **SC-003 (Web Interface)** - Can start with mock API while SC-001/SC-002 in progress

### Sequential Dependencies

1. **SC-002 (Conversation Memory)** should complete before **SC-003 (Web Interface)** fully integrates
2. **SC-005 (Quality Assurance)** runs throughout all other work

### Critical Path

```
Week 1: SC-001 (LLM) + SC-004 (RAG) + SC-002 (Memory) in parallel
       ↓
Week 1.5: SC-002 completes → enables SC-003 (Web UI) integration
       ↓
Week 2: SC-003 (Web UI) + SC-005 (Testing) + Integration work
       ↓
Week 2 End: All scope cards complete, MVP ready for beta
```

---

## Risk Mitigation Summary

| Risk | Probability | Impact | Mitigation Scope Card |
|------|------------|--------|----------------------|
| LLM consistency issues | Medium | High | SC-001, SC-005 |
| Performance bottlenecks | Medium | Medium | SC-004, SC-005 |
| Security vulnerabilities | Low | High | SC-003, SC-005 |
| Cost overruns | Medium | Medium | SC-001, SC-004 |
| Poor UX | Low | High | SC-003 |

---

## Approval & Sign-Off

**Scope Cards Approved By:**
- [ ] Engineering Lead
- [ ] Product Owner
- [ ] QA Lead

**Ready to Begin Implementation:** _____________ (Date)

**Next Steps:**
1. Review Architecture One-Pager
2. Review ADRs for key technical decisions
3. Team kickoff meeting
4. Begin Sprint 1 (Week 1)


