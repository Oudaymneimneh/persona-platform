# ADR-004: Implement JWT-Based Authentication

**Status:** Accepted  
**Date:** October 27, 2025  
**Deciders:** Backend Lead, Security Lead  

---

## Context

Marcus AI requires user authentication to:
- Associate conversations with specific users
- Protect user data and conversation privacy
- Track usage for billing/analytics
- Prevent abuse and rate limiting

**Requirements:**
- Secure authentication that scales to 10K+ users
- Stateless (no server-side session storage for MVP)
- Support for web and future mobile apps
- Token expiry and refresh mechanism
- Compatible with FastAPI backend

**Key Considerations:**
- Security: Prevent unauthorized access, token theft, replay attacks
- Performance: Authentication check must be fast (<10ms)
- Scalability: Stateless to enable horizontal scaling
- User Experience: Seamless login, infrequent re-authentication

---

## Decision

**We will implement JWT (JSON Web Token) based authentication with the following architecture:**

1. **Access Tokens**: Short-lived (24 hours), RS256 signed JWTs for API authorization
2. **Refresh Tokens**: Long-lived (30 days), stored in database, for obtaining new access tokens
3. **Token Storage**: JWTs stored in HTTP-only cookies (web) or secure storage (mobile)
4. **Password Hashing**: bcrypt with 12 rounds for password storage
5. **HTTPS Only**: All authentication endpoints require TLS

**Authentication Flow:**

```
[1] User Login
    ↓
[2] FastAPI validates credentials (email + password)
    ↓
[3] If valid:
    - Generate access token (JWT, 24h expiry)
    - Generate refresh token (random, 30d expiry, stored in DB)
    - Return both tokens
    ↓
[4] Client stores tokens securely
    ↓
[5] Subsequent requests include access token in Authorization header
    ↓
[6] FastAPI middleware validates JWT signature + expiry
    ↓
[7] If token expired:
    - Client uses refresh token to get new access token
    - POST /api/v1/auth/refresh with refresh token
    - Get new access token (old one invalidated)
```

---

## Rationale

### Why JWT

**Advantages:**

✅ **Stateless**: Server doesn't need to store session data (scales horizontally)  
✅ **Self-Contained**: Token includes user_id, eliminating database lookups per request  
✅ **Standard**: Industry standard (RFC 7519), well-supported libraries  
✅ **Cross-Platform**: Works for web, mobile, API integrations  
✅ **Performance**: <5ms to verify signature vs. 20-50ms for database session lookup  
✅ **Flexible**: Can include custom claims (user roles, permissions)  

**JWT Payload Example:**

```json
{
  "sub": "user_abc123",        // Subject (user ID)
  "email": "user@example.com", // User email
  "iat": 1698412331,           // Issued at
  "exp": 1698498731,           // Expiry (24h later)
  "type": "access",            // Token type
  "jti": "token_xyz789"        // JWT ID (for revocation)
}
```

### Why RS256 (Asymmetric Signing)

We chose **RS256** (RSA with SHA-256) over **HS256** (HMAC with SHA-256):

✅ **Public Verification**: Anyone with public key can verify tokens (useful for microservices, future)  
✅ **Private Key Security**: Only auth service holds private key for signing  
✅ **Key Rotation**: Easier to rotate keys without updating all services  
✅ **Industry Best Practice**: Recommended by OWASP for JWT  

**Trade-off:** Slightly slower (10ms vs. 5ms) but negligible at our scale.

### Why Refresh Tokens

Access tokens expire quickly (24h) for security, but re-authenticating daily is poor UX.

**Refresh Token Strategy:**

```
Access Token (JWT):
- Expiry: 24 hours
- Stored: Client-side (HTTP-only cookie or secure storage)
- Purpose: Authorize API requests
- Revocation: Difficult (must wait for expiry or maintain blacklist)

Refresh Token:
- Expiry: 30 days
- Stored: Database + client-side
- Purpose: Obtain new access tokens
- Revocation: Easy (delete from database)
```

**Security Model:**
- If access token stolen: Limited damage (24h window), can't refresh
- If refresh token stolen: Detected on use (database lookup), immediately revoke
- If both stolen: Revoke refresh token, user re-authenticates

### Why bcrypt for Passwords

**bcrypt** is industry standard for password hashing:

✅ **Adaptive**: Configurable work factor (12 rounds = ~300ms, slow enough to prevent brute force)  
✅ **Salt Included**: Automatic per-password salt  
✅ **Battle-Tested**: Used by major platforms for decades  
✅ **Slow by Design**: Prevents rainbow table and GPU attacks  

**Alternative considered:** Argon2 (newer, slightly better)
- **Decision:** bcrypt is sufficient, more mature, easier to deploy

**Configuration:**
```python
import bcrypt

# Hash password
hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt(rounds=12))

# Verify password
is_valid = bcrypt.checkpw(password.encode(), stored_hash)
```

---

## Consequences

### Positive

✅ **Scalability**: Stateless auth enables horizontal scaling  
✅ **Performance**: <10ms auth check, no database lookup per request  
✅ **Security**: Industry-standard approach with well-known security properties  
✅ **User Experience**: Long sessions (30 days), infrequent re-authentication  
✅ **Flexibility**: Easy to add OAuth, SSO, or API keys later  
✅ **Mobile-Friendly**: JWT works great for mobile apps  

### Negative

❌ **Token Revocation**: Hard to revoke access tokens before expiry  
❌ **Token Size**: JWTs are larger than session IDs (200-500 bytes vs. 16 bytes)  
❌ **Clock Skew**: Server time sync important for expiry validation  
❌ **Key Management**: Need to securely store private keys  

### Mitigations

**Token Revocation:**
- Keep access token expiry short (24h)
- For critical actions (password change, account deletion), implement token blacklist
- Refresh tokens in database can be revoked immediately

```python
# Token blacklist (Redis)
redis.setex(f"blacklist:{jti}", ttl=remaining_seconds, "revoked")

# Check on each request
if redis.exists(f"blacklist:{jti}"):
    raise HTTPException(401, "Token revoked")
```

**Token Size:**
- Use HTTP compression (gzip)
- 500 bytes is negligible for modern networks

**Clock Skew:**
- Use NTP to sync server clocks
- Add 60-second leeway in expiry validation

**Key Management:**
- Store private key in environment variable (never in code)
- Use secrets manager in production (AWS Secrets Manager, Vault)
- Rotate keys annually (or after suspected compromise)

---

## Alternatives Considered

### Alternative 1: Session-Based Authentication

**Description:** Traditional server-side sessions with session IDs in cookies.

**Pros:**
- Simple to implement
- Easy to revoke (just delete from database)
- Smaller overhead (16-byte session ID)

**Cons:**
- **Stateful**: Requires session store (Redis, database)
- **Scaling**: Need sticky sessions or shared session store
- **Performance**: Database lookup on every request (20-50ms)
- **Mobile**: Less natural fit than JWT

**Verdict:** ❌ **Rejected** - Doesn't scale as well, performance overhead, not mobile-friendly.

### Alternative 2: OAuth 2.0 with Third-Party Providers

**Description:** Use Google, Facebook, GitHub login instead of username/password.

**Pros:**
- No password management (users use existing accounts)
- Potentially faster onboarding
- Higher security (2FA through provider)

**Cons:**
- **Dependency**: Reliant on third-party services
- **Privacy Concerns**: Users may not want to share Google/FB
- **Complexity**: OAuth flow is more complex to implement
- **MVP Overhead**: Not needed for early users (mostly tech-savvy)

**Verdict:** 🔄 **Defer to Phase 2** - Good for later, but email/password sufficient for MVP. Can add OAuth as additional option.

### Alternative 3: API Keys (No User Accounts)

**Description:** Issue API keys, no user accounts or passwords.

**Pros:**
- Simplest possible implementation
- No password security concerns
- Developer-friendly

**Cons:**
- **Poor UX**: Not suitable for general users
- **No Multi-Device**: Users can't login from different devices naturally
- **No Social Features**: Can't build community features later

**Verdict:** ❌ **Rejected** - Not suitable for consumer product. Good for developer API (future feature).

### Alternative 4: Magic Links (Passwordless)

**Description:** Email users a login link instead of password.

**Pros:**
- No password to forget or leak
- Modern UX (Slack, Medium use this)
- No password storage needed

**Cons:**
- **Email Dependency**: Requires reliable email service
- **Friction**: Extra step (check email) on every login
- **Email Security**: Account security = email security
- **Spam Risk**: Login emails might be flagged

**Verdict:** 🔄 **Consider for Phase 2** - Interesting option, but adds complexity. Could offer as alternative to password.

---

## Implementation Details

### JWT Generation

```python
# config/settings.py
JWT_ALGORITHM = "RS256"
JWT_ACCESS_TOKEN_EXPIRE_HOURS = 24
JWT_REFRESH_TOKEN_EXPIRE_DAYS = 30
JWT_PRIVATE_KEY = env("JWT_PRIVATE_KEY")  # PEM format
JWT_PUBLIC_KEY = env("JWT_PUBLIC_KEY")    # PEM format

# src/api/auth.py
import jwt
from datetime import datetime, timedelta
from uuid import uuid4

def create_access_token(user_id: str, email: str) -> str:
    """Generate JWT access token"""
    now = datetime.utcnow()
    payload = {
        "sub": user_id,
        "email": email,
        "iat": now,
        "exp": now + timedelta(hours=JWT_ACCESS_TOKEN_EXPIRE_HOURS),
        "type": "access",
        "jti": str(uuid4())  # Unique token ID
    }
    
    return jwt.encode(
        payload,
        JWT_PRIVATE_KEY,
        algorithm=JWT_ALGORITHM
    )

def verify_access_token(token: str) -> dict:
    """Verify and decode JWT"""
    try:
        payload = jwt.decode(
            token,
            JWT_PUBLIC_KEY,
            algorithms=[JWT_ALGORITHM],
            options={"verify_exp": True}  # Check expiry
        )
        
        # Check blacklist
        if redis.exists(f"blacklist:{payload['jti']}"):
            raise jwt.InvalidTokenError("Token revoked")
        
        return payload
        
    except jwt.ExpiredSignatureError:
        raise HTTPException(401, "Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Invalid token")
```

### Authentication Middleware

```python
# src/api/middleware/auth.py
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

security = HTTPBearer()

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> dict:
    """Extract and validate user from JWT"""
    
    token = credentials.credentials
    payload = verify_access_token(token)
    
    # Token is valid, return user info
    return {
        "user_id": payload["sub"],
        "email": payload["email"]
    }

# Usage in endpoints
@app.get("/api/v1/conversations")
async def list_conversations(
    user: dict = Depends(get_current_user)
):
    user_id = user["user_id"]
    # ... fetch user's conversations
```

### Login Endpoint

```python
# src/api/routes/auth.py
@app.post("/api/v1/auth/login")
async def login(
    email: str,
    password: str,
    db: Session = Depends(get_db)
):
    # Fetch user
    user = db.query(User).filter(User.email == email).first()
    
    if not user or not bcrypt.checkpw(password.encode(), user.password_hash):
        # Constant-time response to prevent timing attacks
        await asyncio.sleep(0.3)
        raise HTTPException(401, "Invalid credentials")
    
    # Generate tokens
    access_token = create_access_token(str(user.id), user.email)
    refresh_token = create_refresh_token(str(user.id))
    
    # Store refresh token in DB
    db.add(RefreshToken(
        user_id=user.id,
        token=refresh_token,
        expires_at=datetime.utcnow() + timedelta(days=30)
    ))
    db.commit()
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "expires_in": 86400  # 24 hours
    }
```

### Refresh Token Endpoint

```python
@app.post("/api/v1/auth/refresh")
async def refresh_access_token(
    refresh_token: str,
    db: Session = Depends(get_db)
):
    # Verify refresh token exists in database
    token_record = db.query(RefreshToken).filter(
        RefreshToken.token == refresh_token,
        RefreshToken.expires_at > datetime.utcnow(),
        RefreshToken.revoked == False
    ).first()
    
    if not token_record:
        raise HTTPException(401, "Invalid or expired refresh token")
    
    # Generate new access token
    user = token_record.user
    access_token = create_access_token(str(user.id), user.email)
    
    # Optional: Rotate refresh token
    # (delete old, issue new) for additional security
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": 86400
    }
```

### Database Schema

```sql
-- users table (authentication)
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    last_login TIMESTAMP
);

-- refresh_tokens table
CREATE TABLE refresh_tokens (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    token VARCHAR(255) UNIQUE NOT NULL,
    expires_at TIMESTAMP NOT NULL,
    revoked BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Indexes
CREATE INDEX idx_refresh_tokens_user_id ON refresh_tokens(user_id);
CREATE INDEX idx_refresh_tokens_token ON refresh_tokens(token);
```

---

## Security Considerations

### Protection Against Common Attacks

**1. Token Theft (XSS)**

- **Risk**: JavaScript can steal tokens from localStorage
- **Mitigation**: Store tokens in HTTP-only cookies (web) or secure keychain (mobile)

```python
# Set token as HTTP-only cookie
response.set_cookie(
    key="access_token",
    value=access_token,
    httponly=True,      # JavaScript cannot access
    secure=True,        # HTTPS only
    samesite="strict",  # CSRF protection
    max_age=86400       # 24 hours
)
```

**2. CSRF (Cross-Site Request Forgery)**

- **Risk**: Attacker tricks user into making authenticated requests
- **Mitigation**: SameSite cookies + CSRF tokens for state-changing operations

**3. Replay Attacks**

- **Risk**: Attacker intercepts and reuses token
- **Mitigation**: HTTPS only, short token expiry, JTI (token ID) for revocation

**4. Brute Force Login**

- **Risk**: Attacker tries many passwords
- **Mitigation**: Rate limiting (5 attempts per 15 minutes), bcrypt's slowness, account lockout

```python
# Rate limiting with Redis
attempts = redis.incr(f"login_attempts:{ip_address}")
redis.expire(f"login_attempts:{ip_address}", 900)  # 15 minutes

if attempts > 5:
    raise HTTPException(429, "Too many login attempts. Try again in 15 minutes.")
```

**5. Timing Attacks**

- **Risk**: Attacker uses response time to guess valid emails
- **Mitigation**: Constant-time comparison, artificial delay

```python
# Always take ~300ms regardless of valid/invalid
if not user or not verify_password(password, user.password_hash):
    await asyncio.sleep(0.3)  # Constant delay
    raise HTTPException(401, "Invalid credentials")
```

---

## Success Metrics

We will consider this authentication system successful if:

✅ **Security**: Zero auth-related security incidents in 90 days  
✅ **Performance**: P95 auth check <10ms  
✅ **Reliability**: 99.99% successful auth checks (excluding invalid tokens)  
✅ **User Experience**: <5% of users report auth issues  
✅ **Compliance**: Pass security audit before public launch  

**Review Date:** After 30 days in production

---

## Future Enhancements

**Phase 2+:**

1. **OAuth Social Login**: Add Google, GitHub login options
2. **Two-Factor Authentication**: TOTP for high-value accounts
3. **Password Reset**: Email-based password recovery
4. **Account Deletion**: GDPR-compliant user data deletion
5. **API Keys**: For developer integrations
6. **Session Management**: View/revoke active sessions
7. **Audit Logging**: Log all authentication events

---

## References

- [RFC 7519: JSON Web Token (JWT)](https://datatracker.ietf.org/doc/html/rfc7519)
- [OWASP JWT Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/JSON_Web_Token_for_Java_Cheat_Sheet.html)
- [JWT.io - Debugger and Resources](https://jwt.io/)
- [bcrypt Wikipedia](https://en.wikipedia.org/wiki/Bcrypt)
- Internal: `docs/planning/nfrs.md` (Security requirements)

---

**Decision Owner:** Backend Lead  
**Approved By:** Security Lead, Engineering Lead  
**Status:** ✅ **Accepted** and ready for implementation









