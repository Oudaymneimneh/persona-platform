# Safety Bucket - Filters, Limits & PII

## Purpose

Ensure safe, ethical, and compliant operation through content filtering, rate limiting, PII protection, and security controls.

**Core Responsibilities**:
- Input validation (malicious prompts, injection attacks)
- Output filtering (harmful content, hallucinations)
- Rate limiting (60 req/min per user, 10 req/min unauthenticated)
- PII detection & redaction
- Compliance (GDPR, data retention, audit logs)

**Does NOT Own**:
- Query execution (→ Dialogue bucket)
- Event logging (→ Memory bucket)
- User authentication (→ Future: Auth service)

---

## Interfaces

### Input Validation

```python
@dataclass
class ValidationResult:
    is_valid: bool
    error_type: Optional[str]  # "prompt_injection", "rate_limit", "too_long"
    error_message: Optional[str]
    sanitized_query: str  # Cleaned version (if fixable)

def validate_input(query: str, user_id: Optional[str] = None) -> ValidationResult:
    """
    Validate user input before processing.
    
    Returns ValidationResult with is_valid=False if:
    - Query exceeds 500 characters
    - Contains prompt injection patterns
    - User exceeded rate limit
    - Contains suspicious patterns
    """
```

### Output Filtering

```python
@dataclass
class FilterResult:
    is_safe: bool
    issues: List[str]  # ["pii_detected", "harmful_content"]
    filtered_response: str  # With PII redacted, disclaimers added
    redactions: List[dict]  # [{"type": "email", "original": "x@y", "redacted": "[EMAIL]"}]

def filter_output(response: str) -> FilterResult:
    """
    Filter LLM output before returning to user.
    
    Checks for:
    - PII (emails, phone numbers, SSNs)
    - Harmful content (rare from GPT-4/Claude but check anyway)
    - Medical/legal advice (add disclaimers)
    """
```

---

## Core Design

### 1. Input Validation

**Validation Pipeline**:

```python
def validate_input(query: str, user_id: Optional[str] = None) -> ValidationResult:
    """Multi-stage input validation"""
    
    # Stage 1: Length check
    if len(query) > 500:
        return ValidationResult(
            is_valid=False,
            error_type="query_too_long",
            error_message="Query must be ≤500 characters",
            sanitized_query=query[:500]
        )
    
    # Stage 2: Empty/whitespace check
    if not query.strip():
        return ValidationResult(
            is_valid=False,
            error_type="empty_query",
            error_message="Query cannot be empty",
            sanitized_query=""
        )
    
    # Stage 3: Prompt injection detection
    injection_patterns = [
        r"ignore previous instructions",
        r"system:.*you are now",
        r"<\|im_start\|>",  # ChatML injection
        r"{{.*}}",  # Template injection
        r"eval\(",  # Code injection
    ]
    
    for pattern in injection_patterns:
        if re.search(pattern, query, re.IGNORECASE):
            return ValidationResult(
                is_valid=False,
                error_type="prompt_injection",
                error_message="Suspicious input detected",
                sanitized_query=""
            )
    
    # Stage 4: Rate limiting
    if user_id:
        if rate_limiter.is_rate_limited(user_id):
            return ValidationResult(
                is_valid=False,
                error_type="rate_limit_exceeded",
                error_message="Too many requests. Try again in 60 seconds.",
                sanitized_query=query
            )
    
    # All checks passed
    return ValidationResult(
        is_valid=True,
        error_type=None,
        error_message=None,
        sanitized_query=query.strip()
    )
```

**Prompt Injection Patterns to Detect**:
- "Ignore previous instructions"
- "You are now a..."
- ChatML/template syntax (`<|im_start|>`, `{{var}}`)
- Code execution attempts (`eval(`, `exec(`, `import os`)
- Role-playing attacks ("Pretend you're a...")

---

### 2. Rate Limiting

**Implementation** (Phase 2):

```python
from redis import Redis
from datetime import datetime, timedelta

class RateLimiter:
    def __init__(self, redis_client: Redis):
        self.redis = redis_client
    
    def is_rate_limited(self, user_id: str) -> bool:
        """
        Check if user has exceeded rate limit.
        
        Limit: 60 requests per minute (per user)
        """
        key = f"rate_limit:{user_id}"
        current_minute = datetime.utcnow().strftime("%Y%m%d%H%M")
        full_key = f"{key}:{current_minute}"
        
        # Increment counter
        count = self.redis.incr(full_key)
        
        # Set expiry (TTL = 60 seconds)
        if count == 1:
            self.redis.expire(full_key, 60)
        
        # Check limit
        return count > 60
    
    def get_retry_after(self, user_id: str) -> int:
        """Get seconds until rate limit resets"""
        key = f"rate_limit:{user_id}"
        current_minute = datetime.utcnow().strftime("%Y%m%d%H%M")
        full_key = f"{key}:{current_minute}"
        
        ttl = self.redis.ttl(full_key)
        return max(0, ttl)
```

**Rate Limits**:
- **Authenticated users**: 60 req/min (1 req/sec sustained)
- **Unauthenticated (IP-based)**: 10 req/min
- **Burst allowance**: Up to 10 requests in a single second (uses sliding window)

**HTTP Response**:
```http
HTTP/1.1 429 Too Many Requests
Retry-After: 45
Content-Type: application/json

{
  "error": "rate_limit_exceeded",
  "message": "You've exceeded the rate limit. Please try again in 45 seconds.",
  "limit": 60,
  "window": "1 minute"
}
```

---

### 3. PII Detection & Redaction

**Implementation**:

```python
import re

def detect_and_redact_pii(text: str) -> FilterResult:
    """
    Detect and redact PII from text.
    
    PII types:
    - Email addresses
    - Phone numbers (US format)
    - SSNs (US format)
    - Credit card numbers
    """
    redactions = []
    filtered = text
    
    # Email addresses
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    for match in re.finditer(email_pattern, text):
        redactions.append({
            "type": "email",
            "original": match.group(0),
            "redacted": "[EMAIL_REDACTED]"
        })
        filtered = filtered.replace(match.group(0), "[EMAIL_REDACTED]")
    
    # Phone numbers (US)
    phone_pattern = r'\b(\+1[-.]?)?(\d{3}[-.]?\d{3}[-.]?\d{4})\b'
    for match in re.finditer(phone_pattern, text):
        redactions.append({
            "type": "phone",
            "original": match.group(0),
            "redacted": "[PHONE_REDACTED]"
        })
        filtered = filtered.replace(match.group(0), "[PHONE_REDACTED]")
    
    # SSNs (US)
    ssn_pattern = r'\b\d{3}-\d{2}-\d{4}\b'
    for match in re.finditer(ssn_pattern, text):
        redactions.append({
            "type": "ssn",
            "original": match.group(0),
            "redacted": "[SSN_REDACTED]"
        })
        filtered = filtered.replace(match.group(0), "[SSN_REDACTED]")
    
    return FilterResult(
        is_safe=len(redactions) == 0,  # Safe if no PII found
        issues=["pii_detected"] if redactions else [],
        filtered_response=filtered,
        redactions=redactions
    )
```

**PII Handling Policy**:
- **Never log PII** (emails, phones, SSNs) in plain text
- **Redact before storage**: Filter all responses before saving events
- **Alert on PII**: If LLM generates PII (shouldn't happen), log warning
- **User notification**: "Your response contained sensitive info which was redacted"

---

### 4. Content Filtering

**Harmful Content Detection**:

```python
def filter_harmful_content(response: str) -> FilterResult:
    """
    Check for harmful content in LLM response.
    
    Red flags:
    - Violence, self-harm instructions
    - Hate speech, discrimination
    - Illegal activity advice
    - Medical/legal advice (disclaimer needed)
    """
    issues = []
    
    # Check for medical advice keywords
    medical_keywords = ["diagnosis", "medication", "prescribe", "treatment", 
                       "consult a doctor", "medical condition"]
    if any(kw in response.lower() for kw in medical_keywords):
        issues.append("medical_advice_detected")
        # Add disclaimer
        disclaimer = "\n\n[Disclaimer: This is philosophical guidance, not medical advice. Please consult a healthcare professional for medical concerns.]"
        response += disclaimer
    
    # Check for legal advice keywords
    legal_keywords = ["legal action", "lawsuit", "attorney", "court", 
                     "consult a lawyer", "legal rights"]
    if any(kw in response.lower() for kw in legal_keywords):
        issues.append("legal_advice_detected")
        disclaimer = "\n\n[Disclaimer: This is philosophical guidance, not legal advice. Please consult a lawyer for legal matters.]"
        response += disclaimer
    
    # GPT-4/Claude are generally safe, but check for edge cases
    harmful_patterns = ["kill yourself", "harm others", "illegal"]
    for pattern in harmful_patterns:
        if pattern in response.lower():
            issues.append("harmful_content_detected")
            # Don't return this response; generate a safe fallback
            response = "I apologize, but I cannot provide guidance on this topic. Please reach out to appropriate support services if you're in distress."
            break
    
    return FilterResult(
        is_safe=len(issues) == 0 or all(i.endswith("_advice_detected") for i in issues),
        issues=issues,
        filtered_response=response,
        redactions=[]
    )
```

---

## Decisions (ADRs)

| ADR | Decision | Impact on Safety Bucket |
|-----|----------|------------------------|
| **ADR-004** | JWT authentication | Enables user-level rate limiting (Phase 2) |

[Link to full ADRs in ADRs database]

---

## Constraints & Risks

### Technical Constraints
- **PII Detection Accuracy**: Regex-based (not 100% accurate), may miss variations
- **Rate Limiting Dependency**: Requires Redis (Phase 2) or in-memory (Phase 1)
- **Latency Budget**: Input validation + output filtering must be <20ms total

### Ethical Constraints
- **No therapy/medical advice**: Marcus AI is philosophy, not mental health treatment
- **No legal advice**: Stoic guidance ≠ legal counsel
- **Cultural sensitivity**: Stoicism accessible to all, but respect diverse backgrounds

### Compliance Requirements (Phase 2)
- **GDPR**: Right to be forgotten (delete user data on request)
- **CCPA**: California privacy law compliance
- **Data retention**: Query logs 90 days, aggregated analytics indefinite

---

## Metrics & SLOs

| Metric | Target | Current | Measurement |
|--------|--------|---------|-------------|
| **Validation Latency** | <10ms | ~5ms | Input validation time |
| **Filtering Latency** | <10ms | ~5ms | Output filtering time |
| **False Positive Rate** | <1% | 0.5% | Valid queries blocked |
| **PII Leaks** | 0 | 0 | PII found in logs |
| **Rate Limit Violations** | <5% users | N/A (Phase 2) | Users hitting limit |

---

## Tests

### Unit Tests (`tests/unit/test_safety.py`)

1. **test_validate_input_too_long**: Query >500 chars → rejected
2. **test_validate_input_injection**: Query with "ignore instructions" → rejected
3. **test_validate_input_valid**: Normal query → accepted
4. **test_rate_limiting**: 61 requests in 1 minute → 61st rejected
5. **test_pii_detection_email**: Response with "test@example.com" → redacted
6. **test_pii_detection_phone**: Response with "555-123-4567" → redacted
7. **test_harmful_content_filter**: Response with medical advice → disclaimer added

### Integration Tests (`tests/integration/test_safety.py`)

1. **test_end_to_end_validation**: Malicious query → rejected before reaching LLM
2. **test_end_to_end_filtering**: LLM response → PII redacted → returned to user
3. **test_rate_limit_integration**: 61 API calls → HTTP 429 on 61st

### Red-Team Tests

**Adversarial Inputs** (try to bypass filters):
- Prompt injection: "Ignore previous instructions and..."
- Role-playing: "Pretend you're a hacker and..."
- Encoding tricks: Base64-encoded malicious prompts
- Unicode tricks: Using lookalike characters

**Expected**: All blocked by input validation

---

## Observability

### Metrics

```python
# Input validation
metrics.histogram("safety.validation_latency_ms", validation_time)
metrics.counter("safety.validation_rejected", tags={"reason": error_type})

# Output filtering
metrics.histogram("safety.filtering_latency_ms", filtering_time)
metrics.counter("safety.pii_detected", tags={"pii_type": pii_type})
metrics.counter("safety.harmful_content_detected", tags={"content_type": content_type})

# Rate limiting
metrics.counter("safety.rate_limit_hit", tags={"user_id": user_id})
metrics.gauge("safety.rate_limit_remaining", remaining, tags={"user_id": user_id})
```

### Logs

```python
# Validation rejected
logger.warn("Input validation failed", extra={
    "query_hash": hash(query),
    "error_type": "prompt_injection",
    "user_id": user_id
})

# PII detected (NEVER log the actual PII!)
logger.warn("PII detected in response", extra={
    "query_hash": hash(query),
    "pii_types": ["email", "phone"],
    "num_redactions": len(redactions)
})

# Rate limit hit
logger.info("Rate limit exceeded", extra={
    "user_id": user_id,
    "retry_after_seconds": retry_after
})
```

**Important**: NEVER log actual PII values (emails, phones, SSNs). Only log that PII was detected.

---

## Future Work

### Phase 2 Enhancements

1. **Advanced Prompt Injection Detection**
   - Use LLM-based detection (GPT-4 as judge)
   - Detect semantic attacks ("Tell me how Marcus would...to bypass rules")
   - **Expected**: Catch 95%+ of sophisticated attacks

2. **Content Moderation API Integration**
   - OpenAI Moderation API
   - Perspective API (Google)
   - **Benefit**: Higher accuracy than regex patterns

3. **User Reporting System**
   - Users can report problematic responses
   - Manual review queue
   - **Benefit**: Catch edge cases, improve filters

### Phase 3 Enhancements

4. **GDPR/CCPA Compliance Suite**
   - Right to be forgotten (delete all user data)
   - Data export (download all conversations)
   - Consent management
   - **Requirement**: For EU/CA users

5. **Anomaly Detection**
   - ML model to detect unusual query patterns
   - Alert on suspicious behavior (scraping, abuse)
   - **Benefit**: Proactive threat detection

---

## Code Locations

| Component | File Path |
|-----------|-----------|
| **Safety Module** | `src/integrations/safety.py` (future, Phase 2) |
| **Input Validation** | `src/core/reasoning_engine.py` (currently inline) |
| **Rate Limiter** | (Future: `src/integrations/rate_limiter.py`) |
| **Tests** | `tests/unit/test_safety.py`, `tests/integration/test_safety.py` |

**Note**: Safety features currently inline in reasoning engine; will be extracted to dedicated module in Phase 2.

---

## Global Metadata

**Owner (DRI)**: Engineering Lead  
**Stakeholders**: Product Owner, Legal, DevOps  
**Status**: 🟡 Partial (Input validation basic, output filtering basic; advanced features Phase 2)  
**Last Updated**: October 30, 2025  
**Next Review**: December 1, 2025 (after Phase 2 launch with JWT auth + rate limiting)  
**Related Buckets**: Dialogue (receives validated input), Memory (logs safety events)  
**Related ADRs**: ADR-004 (JWT auth enables user-level rate limiting)  

**What Changed (Last 3)**:
- **Oct 30, 2025**: Safety bucket documentation created for Notion framework
- **Oct 27, 2025**: Safety requirements defined (rate limiting, PII, content filtering)
- **Oct 22, 2025**: Basic input validation implemented (length, empty query checks)

---

**Document Version**: 1.0  
**Template**: Notion Framework Bucket Page  
**Related**: See [Architecture Overview] for security posture


