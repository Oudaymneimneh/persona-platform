# Non-Functional Requirements (NFRs)

**Version:** 1.0  
**Date:** October 27, 2025  
**Project:** Marcus AI Unified  

---

## Overview

This document defines the Top-5 Non-Functional Requirements for Marcus AI Unified. These requirements are measurable, testable, and critical to system success. Each NFR includes specific targets, measurement methods, and acceptance criteria.

---

## 1. Availability

### Requirement

The Marcus AI system shall maintain **99.5% monthly uptime** for core conversation functionality, measured as the percentage of time the system is accessible and responsive to user requests.

### Specific Targets

| Metric | Target | Measurement Window |
|--------|--------|-------------------|
| Monthly Uptime | ≥99.5% | Calendar month |
| Unplanned Downtime | ≤3.6 hours/month | Rolling 30 days |
| Planned Maintenance | ≤2 hours/month | Scheduled windows only |
| Time to Recovery (MTTR) | ≤15 minutes | Per incident |
| P95 Health Check | ≤500ms response | 1-minute intervals |

### Exclusions

- Scheduled maintenance windows (announced 48h in advance)
- Third-party service outages (OpenAI API, hosting provider) if properly handled with user messaging
- DDoS attacks or force majeure events

### Measurement Method

```python
# Uptime calculation
uptime_percentage = (total_minutes - downtime_minutes) / total_minutes * 100

# Downtime = time when health check fails or error rate >5%
downtime_trigger = health_check_fail OR error_rate > 0.05
```

### Implementation Requirements

✅ **Health Monitoring**
- `/health` endpoint checked every 60 seconds
- Automated alerting on 2 consecutive failures
- StatusPage.io or equivalent for public status

✅ **Redundancy**
- Load balancing across ≥2 application instances
- Database replication with automated failover
- Multi-region deployment (if budget allows)

✅ **Graceful Degradation**
- Cached responses if RAG system temporarily unavailable
- Queue system for LLM requests during high load
- User-friendly error messages, never raw errors

### Acceptance Criteria

- [ ] 30-day monitoring period shows ≥99.5% uptime
- [ ] Automated alerting successfully triggers within 2 minutes of incident
- [ ] Mean time to recovery (MTTR) ≤15 minutes over 5 incidents
- [ ] Public status page shows real-time system health

---

## 2. Performance

### Requirement

The Marcus AI system shall deliver **P95 API response times ≤2 seconds** for conversation requests, measured from request received to response delivered, ensuring responsive user experience.

### Specific Targets

| Metric | Target | Measurement |
|--------|--------|-------------|
| P95 Response Time | ≤2.0 seconds | End-to-end conversation API |
| P99 Response Time | ≤4.0 seconds | End-to-end conversation API |
| Median Response Time | ≤1.2 seconds | End-to-end conversation API |
| RAG Retrieval | ≤300ms P95 | Vector search + reranking |
| LLM Generation | ≤1.5s P95 | OpenAI API call time |
| Database Queries | ≤50ms P95 | Per query |

### Component Breakdown

```
Total Response Time Budget: 2.0 seconds (P95)
├── API Gateway/Auth:        50ms
├── RAG Retrieval:          300ms
│   ├── Vector Search:      150ms
│   ├── BM25 Search:        100ms
│   └── Reranking:           50ms
├── Context Assembly:        50ms
├── LLM Generation:       1500ms
└── Response Assembly:      100ms
```

### Load Requirements

| Scenario | Target | Notes |
|----------|--------|-------|
| Concurrent Users | 100 users | MVP phase |
| Requests per Second | 10 RPS | Average load |
| Peak RPS | 50 RPS | 5x average |
| Response under load | P95 ≤2.5s | At peak RPS |

### Measurement Method

```python
# Response time tracking
response_time = time_response_sent - time_request_received

# P95 calculation over 5-minute windows
p95_response_time = percentile(response_times, 95)

# Component timing
with timer("rag_retrieval"):
    passages = rag_system.retrieve(query)
```

### Implementation Requirements

✅ **Optimization Strategies**
- Connection pooling for database (min 10, max 50)
- Redis caching for frequent RAG queries (TTL: 1 hour)
- LLM response streaming to reduce perceived latency
- Async I/O for all external API calls

✅ **Monitoring**
- Distributed tracing (OpenTelemetry or similar)
- APM tool (DataDog, New Relic, or Grafana)
- Real-time dashboard showing P50/P95/P99
- Alerting on P95 >2.5s for 5 minutes

✅ **Testing**
- Load testing with 100 concurrent users
- Stress testing at 5x expected load
- Performance regression tests in CI/CD

### Acceptance Criteria

- [ ] Load test with 100 concurrent users maintains P95 ≤2.0s
- [ ] 7-day production monitoring shows P95 ≤2.0s
- [ ] All component SLAs met (RAG ≤300ms, etc.)
- [ ] Performance dashboard operational with alerts configured

---

## 3. Security & PII Protection

### Requirement

The Marcus AI system shall **encrypt all data at rest and in transit**, implement secure authentication, and ensure **no raw PII appears in logs or monitoring systems**, protecting user privacy and complying with data protection regulations.

### Specific Targets

| Security Control | Target | Verification |
|-----------------|--------|--------------|
| Data Encryption (rest) | AES-256 | Database-level encryption |
| Data Encryption (transit) | TLS 1.3 | SSL Labs A+ rating |
| Authentication | JWT tokens | Industry standard OAuth 2.0 |
| Session Expiry | 24 hours max | Automatic token rotation |
| PII in Logs | 0% exposure | Automated PII scanning |
| Password Storage | bcrypt (12+ rounds) | Security audit |
| API Rate Limiting | 100 req/min/user | DDoS protection |

### PII Protection Standards

**Classified as PII:**
- User email addresses
- User full names
- IP addresses (treated as PII)
- Conversation content (user privacy)
- Payment information

**Protection Requirements:**

```python
# ✅ GOOD: Structured logging without PII
logger.info("User conversation started", extra={
    "user_id": hash(user_id),  # Hashed
    "session_id": session_id,
    "timestamp": timestamp
})

# ❌ BAD: Raw PII in logs
logger.info(f"User {user_email} asked: {user_question}")
```

### Implementation Requirements

✅ **Data Protection**
- PostgreSQL with encryption at rest enabled
- All API endpoints use HTTPS only (no HTTP)
- Database credentials in environment variables, never in code
- Secrets management system (AWS Secrets Manager or HashiCorp Vault)

✅ **Authentication & Authorization**
- JWT tokens with RS256 signing
- Refresh token rotation
- Rate limiting per user and IP
- CORS properly configured for web client only

✅ **PII Handling**
- PII detection library in logging pipeline
- Automated log scanning in CI/CD
- Data retention policy: conversation data deleted after 90 days (or user preference)
- Right to deletion: API endpoint for user data removal

✅ **Security Testing**
- OWASP Top 10 vulnerability scanning
- Dependency vulnerability scanning (Snyk or Dependabot)
- Penetration testing before public launch
- Security headers (CSP, HSTS, X-Frame-Options)

### Compliance Requirements

**GDPR Compliance** (if serving EU users):
- [ ] User consent for data collection
- [ ] Data portability (export conversations)
- [ ] Right to deletion (API implemented)
- [ ] Privacy policy published

**CCPA Compliance** (if serving California users):
- [ ] Privacy notice on data collection
- [ ] Opt-out mechanism for data sharing
- [ ] Data access request handling

### Acceptance Criteria

- [ ] SSL Labs scan shows A+ rating
- [ ] Automated PII scanner finds 0 violations in logs
- [ ] Security audit passes with 0 critical/high vulnerabilities
- [ ] Penetration test report shows no exploitable vulnerabilities
- [ ] Data deletion API successfully removes all user data

---

## 4. Cost Efficiency

### Requirement

The Marcus AI system shall maintain **operational costs ≤$0.10 per conversation**, enabling sustainable scaling while providing margin for business viability at target pricing of $15-20/month per user.

### Specific Targets

| Cost Category | Target | Max Acceptable |
|--------------|--------|----------------|
| Per Conversation | ≤$0.10 | $0.15 |
| LLM API Costs | ≤$0.08 | $0.12 |
| Infrastructure | ≤$0.01 | $0.02 |
| Database/Storage | ≤$0.005 | $0.01 |
| Other (monitoring, etc.) | ≤$0.005 | $0.01 |

### Cost Model Assumptions

**Usage Profile:**
- Average conversation: 10 message exchanges (20 messages total)
- Average message length: 200 tokens (user) + 500 tokens (Marcus)
- Monthly active user: 30 conversations/month
- Target ARPU: $15-20/month

**Break-Even Analysis:**

```
Revenue per user:      $15/month
Conversations per user: 30/month
Cost per conversation: $0.10
Total cost per user:   $3.00/month
Gross margin:          80% ✅

At scale (10K users):
Monthly revenue:       $150,000
Monthly costs:         $30,000 (operational)
Contribution margin:   $120,000 (80%)
```

### LLM Cost Optimization

**OpenAI GPT-4 Pricing** (as of Oct 2025):
- Input: $0.03 per 1K tokens
- Output: $0.06 per 1K tokens

**Per Message Cost:**

```python
# Typical conversation message
input_tokens = (
    system_prompt: 800 +
    rag_passages: 2000 +
    conversation_history: 1000 +
    user_message: 200
) = 4000 tokens

output_tokens = 500 tokens (Marcus response)

cost_per_message = (4000 * 0.03 / 1000) + (500 * 0.06 / 1000)
                 = $0.12 + $0.03
                 = $0.15 per message

# ❌ This exceeds our $0.10/conversation target!
```

**Optimization Strategies:**

✅ **Prompt Optimization**
- Reduce system prompt from 800 → 400 tokens (compress instructions)
- Limit RAG passages from 2000 → 1200 tokens (top 3 passages instead of 5)
- Implement conversation summarization after 5 exchanges
- Target: 2500 input tokens per message

✅ **Caching Strategy**
- Cache RAG retrievals for identical/similar queries (30% hit rate expected)
- Cache common conversation patterns
- Target: 20% cost reduction

✅ **Model Selection**
- Use GPT-4 for complex philosophical reasoning
- Consider GPT-3.5 Turbo for simpler queries (5x cheaper)
- Implement intelligent routing based on query complexity
- Target mix: 70% GPT-3.5, 30% GPT-4

**Optimized Cost:**

```python
# After optimizations
input_tokens = 2500
output_tokens = 500
cache_hit_rate = 0.20

# With mixed models (70% GPT-3.5 @ $0.001/1K in, 30% GPT-4)
average_cost = (
    0.70 * ((2500 * 0.0015 + 500 * 0.002) / 1000) +  # GPT-3.5
    0.30 * ((2500 * 0.03 + 500 * 0.06) / 1000)       # GPT-4
) * (1 - 0.20)  # Cache hit savings

average_cost ≈ $0.006 + $0.027 = $0.033 per message
Per conversation (10 exchanges) = $0.066 ✅ Under target!
```

### Infrastructure Cost Budget

**Monthly Infrastructure** (at 10K users):

| Service | Specification | Monthly Cost |
|---------|--------------|--------------|
| Application Servers | 2x 4GB RAM instances | $40 |
| PostgreSQL | Managed, 20GB storage | $25 |
| Redis Cache | 2GB instance | $15 |
| ChromaDB/Vectors | Self-hosted or managed | $20 |
| CDN/Load Balancer | Cloudflare or AWS | $10 |
| Monitoring | Grafana Cloud or similar | $30 |
| **Total** | | **$140/month** |

**Per conversation infrastructure cost:**
- 10K users × 30 conversations = 300K conversations/month
- $140 / 300K = $0.0005 per conversation ✅

### Acceptance Criteria

- [ ] 100 test conversations average ≤$0.10 per conversation
- [ ] Cost monitoring dashboard operational
- [ ] Automated alerts when cost exceeds $0.12 per conversation
- [ ] 30-day production period maintains target cost
- [ ] Break-even analysis validated with real usage data

---

## 5. Observability

### Requirement

The Marcus AI system shall implement **comprehensive logging, metrics, and alerting** to enable rapid issue detection, troubleshooting, and continuous improvement, with <5 minute mean time to detect (MTTD) for critical issues.

### Specific Targets

| Observability Metric | Target | Implementation |
|---------------------|--------|----------------|
| Mean Time to Detect (MTTD) | <5 minutes | Automated alerting |
| Log Retention | 30 days (hot), 90 days (cold) | Structured logging |
| Metrics Granularity | 1-minute intervals | Time-series database |
| Dashboard Load Time | <3 seconds | Optimized queries |
| Alert False Positive Rate | <5% | Tuned thresholds |
| Trace Sampling | 100% (errors), 10% (success) | Distributed tracing |

### Logging Strategy

**Log Levels:**

```python
# ERROR: System failures requiring immediate attention
logger.error("LLM API timeout", extra={
    "error_type": "timeout",
    "endpoint": "openai.chat.completions",
    "duration_ms": 30000,
    "retry_count": 3
})

# WARN: Degraded performance or unusual behavior
logger.warning("RAG retrieval slow", extra={
    "duration_ms": 850,
    "threshold_ms": 500,
    "query_hash": query_hash
})

# INFO: Normal operations, business events
logger.info("Conversation completed", extra={
    "session_id": session_id,
    "message_count": 12,
    "duration_seconds": 234
})

# DEBUG: Detailed troubleshooting info (disabled in production by default)
logger.debug("RAG passages retrieved", extra={
    "passage_ids": passage_ids,
    "scores": scores
})
```

**Structured Logging Format:**

```json
{
  "timestamp": "2025-10-27T14:32:11.123Z",
  "level": "INFO",
  "service": "marcus-ai",
  "component": "rag_system",
  "message": "Passages retrieved successfully",
  "user_id_hash": "a3f5c8e9...",
  "session_id": "sess_abc123",
  "duration_ms": 245,
  "passage_count": 3,
  "trace_id": "trace_xyz789"
}
```

### Metrics Collection

**Key Metrics to Track:**

**System Health:**
- `http_requests_total` (counter, by endpoint, status)
- `http_request_duration_seconds` (histogram)
- `system_cpu_usage` (gauge)
- `system_memory_usage` (gauge)
- `database_connections_active` (gauge)

**Business Metrics:**
- `conversations_started_total` (counter)
- `conversations_completed_total` (counter)
- `messages_sent_total` (counter, by role: user/assistant)
- `active_users_current` (gauge)
- `llm_api_cost_dollars` (counter)

**Quality Metrics:**
- `rag_retrieval_relevance_score` (histogram)
- `llm_response_length_tokens` (histogram)
- `personality_consistency_score` (histogram)
- `error_rate_by_type` (counter, by error_type)

**Performance Metrics:**
- `rag_retrieval_duration_seconds` (histogram)
- `llm_generation_duration_seconds` (histogram)
- `database_query_duration_seconds` (histogram)
- `cache_hit_rate` (gauge)

### Alerting Rules

**Critical Alerts** (Page on-call immediately):

```yaml
- name: SystemDown
  condition: health_check_failed for 2 minutes
  severity: critical
  notification: PagerDuty

- name: HighErrorRate
  condition: error_rate > 5% for 5 minutes
  severity: critical
  notification: PagerDuty

- name: LLMAPIDown
  condition: llm_api_success_rate < 50% for 2 minutes
  severity: critical
  notification: PagerDuty
```

**High Priority Alerts** (Slack notification):

```yaml
- name: SlowResponses
  condition: p95_response_time > 3s for 10 minutes
  severity: high
  notification: Slack #alerts

- name: HighCost
  condition: cost_per_conversation > $0.15 for 30 minutes
  severity: high
  notification: Slack #alerts

- name: LowRAGRelevance
  condition: avg_rag_relevance < 0.7 for 15 minutes
  severity: high
  notification: Slack #alerts
```

**Medium Priority** (Email digest):

```yaml
- name: IncreasedLatency
  condition: p95_response_time > 2.5s for 30 minutes
  severity: medium
  notification: Email daily digest

- name: CachePerformance
  condition: cache_hit_rate < 15% for 1 hour
  severity: medium
  notification: Email daily digest
```

### Dashboard Requirements

**Real-Time Operations Dashboard:**
- Current active users
- Requests per second (live)
- P50/P95/P99 response times (last hour)
- Error rate (last hour)
- System health (all green/yellow/red)

**Performance Dashboard:**
- Response time trends (24h, 7d, 30d)
- Component breakdown (RAG, LLM, DB)
- Slow query analysis
- Resource utilization (CPU, memory, database)

**Business Metrics Dashboard:**
- Daily/Weekly/Monthly active users
- Conversations per user distribution
- Message count trends
- User retention cohorts
- Cost per conversation trends

**Quality Dashboard:**
- RAG retrieval relevance scores
- Personality consistency scores
- User satisfaction ratings
- Error types and frequencies
- A/B test results (if applicable)

### Implementation Stack

**Recommended Tools:**

```yaml
Logging:
  - Solution: Structured JSON logs → Loki or ELK Stack
  - Library: Python structlog or loguru
  - Retention: 30d hot, 90d cold storage

Metrics:
  - Solution: Prometheus + Grafana
  - Instrumentation: Prometheus Python client
  - Retention: 15d high-res, 90d downsampled

Tracing:
  - Solution: Jaeger or Zipkin
  - Instrumentation: OpenTelemetry Python SDK
  - Sampling: 100% errors, 10% success

Alerting:
  - Critical: PagerDuty or Opsgenie
  - High/Medium: Slack + Email
  - Rules: Prometheus AlertManager

Dashboards:
  - Grafana for ops/performance
  - Custom internal dashboard for business metrics
```

### Acceptance Criteria

- [ ] All services emit structured logs with trace IDs
- [ ] Prometheus scraping all key metrics every 60s
- [ ] Grafana dashboards operational (4 dashboards minimum)
- [ ] Critical alerts configured and tested (trigger test alerts)
- [ ] MTTD <5 minutes validated through chaos testing
- [ ] Log query performance <3s for common troubleshooting queries
- [ ] On-call runbook documented with alert remediation steps

---

## NFR Governance

### Review & Updates

- **Quarterly Review**: Assess if NFRs remain appropriate
- **Post-Incident**: Update NFRs based on learnings
- **Major Features**: Re-evaluate NFRs before significant changes

### Enforcement

- **CI/CD Gates**: Automated tests for performance, security
- **Production Monitoring**: Continuous validation of NFRs
- **Incident Response**: NFR violations trigger defined escalation

### Approval

- [ ] Engineering Lead
- [ ] Product Owner
- [ ] Security Officer (if applicable)
- [ ] Operations Lead

**Last Updated:** October 27, 2025  
**Next Review:** January 27, 2026


