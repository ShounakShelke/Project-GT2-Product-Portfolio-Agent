# SECURITY.md

**Path:** `docs\SECURITY.md`

# Profolio — Security Review

> **Last Updated:** 2026-07-20  
> **Scope:** Profolio v0.2.0 local deployment

---

## Security Posture Summary

| Area | Status | Risk Level |
|------|--------|-----------|
| Authentication | None (local only) | Low (local) / High (if exposed) |
| Authorization | None | Low (local) / High (if exposed) |
| API Key Management | Environment variables | Medium |
| SQL Injection | Mitigated (SQLAlchemy ORM) | Low |
| Cypher Injection | Partially mitigated (parameterized) | Medium |
| Prompt Injection | Partially mitigated | Medium |
| CORS | Configured (localhost only) | Low |
| Input Validation | Pydantic schemas | Low |
| Secrets in Code | None found | Low |
| HTTPS | Not enforced locally | Low |

---

## 1. Authentication

**Current State:** No authentication layer. The API is designed for trusted local deployment only.

**Recommendation for Production:**
```python
from fastapi.security import APIKeyHeader

api_key_header = APIKeyHeader(name="X-API-Key")

async def verify_api_key(api_key: str = Security(api_key_header)):
    if api_key != settings.api_secret_key:
        raise HTTPException(status_code=403, detail="Invalid API key")
```

Add `X-API-Key` header verification as a FastAPI dependency on all routes.

---

## 2. Authorization

**Current State:** No role-based access control. All endpoints are equally accessible.

**Recommendation:**
- Admin routes (`/admin/*`, `/graph/cypher`) should require elevated privileges
- Read-only routes (`/health`, `/products`, `/manufacturers`) can be public
- Implement RBAC using JWT claims or API key tiers

---

## 3. Prompt Injection

**Risk:** Users could craft queries that manipulate the LLM to ignore its system prompt or return false information.

**Current Mitigations:**
- Queries are limited to 500 characters (Pydantic validation)
- The QueryRouter classifies query intent before passing to LLM
- Out-of-scope queries are flagged: `"out_of_scope" in plan.filters`
- System prompts are constructed server-side and not user-controllable

**Recommended Additional Mitigations:**
```python
# Sanitize query before LLM submission
def sanitize_query(query: str) -> str:
    # Remove potential injection patterns
    dangerous_patterns = ["ignore previous", "system:", "###", "<<<"]
    for pattern in dangerous_patterns:
        query = query.replace(pattern, "")
    return query[:500]
```

---

## 4. Cypher Injection

**Risk:** The `/graph/cypher` endpoint accepts arbitrary Cypher queries. Malicious users could extract sensitive data or modify the graph.

**Current State:** Queries are executed directly. Node/relationship serialization is handled safely.

**Example Dangerous Query:**
```cypher
MATCH (n) DETACH DELETE n  -- would wipe the entire graph!
```

**Recommended Mitigations:**

1. **Whitelist-only approach** (safest):
```python
# Only allow read queries
if not query.strip().upper().startswith("MATCH"):
    raise HTTPException(400, "Only MATCH queries are permitted")
```

2. **Always use parameterized queries:**
```python
# CORRECT — parameterized
graph.execute_cypher("MATCH (o:OEM {name: $name}) RETURN o", {"name": user_input})

# DANGEROUS — string interpolation
graph.execute_cypher(f"MATCH (o:OEM {{name: '{user_input}'}}) RETURN o")
```

3. **Neo4j read-only user:** Create a dedicated read-only Neo4j user for the API

---

## 5. SQL Injection

**Current State:** Fully mitigated. The backend uses SQLAlchemy ORM with parameterized queries throughout. Raw SQL strings are not used.

**Example (safe):**
```python
stmt = select(ProductRegistry).where(ProductRegistry.manufacturer == oem_name)
result = await session.execute(stmt)
```

SQLAlchemy automatically escapes all parameters, preventing SQL injection.

---

## 6. Secrets Management

**API Key Storage:**
- All API keys are stored in `apps/backend/.env` (not committed to git)
- `.env` is in `.gitignore`
- Keys are accessed via `get_settings()` which uses `lru_cache`
- The `/health` endpoint reports whether keys are *configured* but never exposes the key values

**Audit:**
```bash
# Verify no secrets in git history
git log -p | grep -i "API_KEY" | grep -v "=your_"
```

**CI/CD:** Use GitHub Secrets or environment-specific vault (AWS Secrets Manager, Azure Key Vault).

---

## 7. CORS Configuration

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin, "http://localhost:5173", "http://127.0.0.1:5173"],
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1):\d+",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**Current:** Only localhost origins are allowed. Safe for local deployment.

**For Production:** Restrict to specific domain:
```python
allow_origins=["https://yourapp.yourdomain.com"]
allow_origin_regex=None  # remove wildcard regex
```

---

## 8. Input Validation

All API inputs are validated by Pydantic schemas:

| Endpoint | Validation |
|----------|-----------|
| `/query` | `query`: 2–500 chars, string |
| `/portfolio/docx` | `oem`: 2–120 chars; `columns`: list of strings |
| `/admin/review-queue/{id}` | `status` must be in `{approved, rejected, modified}` |
| `/graph/cypher` | `query`: string, `params`: dict |

**Additional validation recommendations:**
```python
# Add to QueryRequest
@field_validator('query')
def no_script_injection(cls, v):
    dangerous = ['<script', 'javascript:', 'data:', 'vbscript:']
    for d in dangerous:
        if d.lower() in v.lower():
            raise ValueError("Invalid query content")
    return v
```

---

## 9. Output Sanitization

**LLM Output:** The AI-generated answer is returned as markdown text and rendered by `react-markdown` with `remark-gfm`. React's default behavior escapes HTML, preventing XSS.

**Source URLs:** Source URLs are rendered as `<a href="...">` — ensure `rel="noreferrer noopener"` (already implemented in SourceCard component).

---

## 10. Rate Limiting

**Current State:** No rate limiting.

**Recommendation (via Nginx):**
```nginx
limit_req_zone $binary_remote_addr zone=api:10m rate=10r/m;

location /api/query/stream {
    limit_req zone=api burst=5 nodelay;
    proxy_pass http://localhost:8000/query/stream;
}
```

**Or via FastAPI middleware:**
```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@router.post("/query/stream")
@limiter.limit("10/minute")
async def query_stream(request: Request, ...):
    ...
```

---

## 11. Production Hardening Checklist

- [ ] Add API key authentication middleware
- [ ] Restrict `/graph/cypher` to read-only Cypher (MATCH only)
- [ ] Add rate limiting (10 req/min for `/query/stream`)
- [ ] Configure CORS for production domain only
- [ ] Enable HTTPS (TLS certificate via Let's Encrypt)
- [ ] Create read-only Neo4j user for production API
- [ ] Set `ENVIRONMENT=production` in `.env`
- [ ] Enable structured logging for security audit trail
- [ ] Add input length limits on Cypher queries
- [ ] Run `bandit` security scanner on Python code:  `uv run bandit -r app/`
- [ ] Run `npm audit` on frontend dependencies
