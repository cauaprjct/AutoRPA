# Presentation Layer Middleware

This directory contains middleware components for the FastAPI application.

## Available Middleware

### 1. Authentication Middleware (`auth_middleware.py`)

Provides JWT-based authentication and role-based access control (RBAC).

**Features:**
- JWT token validation
- User authentication from Bearer tokens
- Role-based access control (Admin, Developer, Viewer)
- Permission-based access control

**Usage:**
```python
from presentation.middleware import get_current_user, require_role, AdminUser

@router.get("/protected")
async def protected_endpoint(current_user: User = Depends(get_current_user)):
    return {"user_id": current_user.id}

@router.delete("/users/{user_id}")
async def delete_user(user_id: UUID, current_user: AdminUser):
    # Only admins can access
    pass
```

**Requirements:** 1.3, 1.4, 1.5

---

### 2. Tenant Context Middleware (`tenant_middleware.py`)

Extracts tenant_id from JWT tokens and provides tenant-aware database sessions.

**Features:**
- Automatic tenant_id extraction from JWT
- Tenant-aware database session management
- Automatic tenant filtering for queries
- Multi-tenant data isolation

**Usage:**
```python
from presentation.middleware import TenantContextMiddleware, get_tenant_aware_session

# Add to FastAPI app
app.add_middleware(TenantContextMiddleware)

# Use in endpoints
@router.get("/workflows")
async def list_workflows(session: AsyncSession = Depends(get_tenant_aware_session)):
    # Session automatically filters by tenant_id
    result = await session.execute(select(Workflow))
    return result.scalars().all()
```

**Requirements:** 1.6, 1.7

---

### 3. Request/Response Logging Middleware (`logging_middleware.py`)

Logs all HTTP requests and responses with automatic sensitive data sanitization.

**Features:**
- Logs incoming requests with method, path, user_id, tenant_id
- Logs outgoing responses with status code and duration
- Automatic sanitization of sensitive data (passwords, tokens, secrets)
- Unique request_id for tracing
- Metrics recording integration
- Configurable request/response body logging

**Usage:**
```python
from presentation.middleware import RequestResponseLoggingMiddleware

# Add to FastAPI app
app.add_middleware(
    RequestResponseLoggingMiddleware,
    log_request_body=False,  # Don't log request bodies for security
    log_response_body=False,  # Don't log response bodies for performance
    metrics_recorder=metrics,  # Optional metrics recorder
)
```

**Sensitive Data Sanitization:**

The middleware automatically sanitizes the following patterns:
- `password`, `token`, `secret`, `authorization`
- `api_key`, `apikey`, `access_token`, `refresh_token`
- `jwt`, `bearer`, `credential`, `private_key`, `client_secret`
- Bearer tokens in strings (e.g., "Bearer abc123")
- JWT tokens (three base64 segments)
- Long alphanumeric strings (likely API keys)

**Example Log Output:**
```json
{
  "timestamp": "2024-01-15T10:30:45.123Z",
  "level": "INFO",
  "action": "request_received",
  "method": "POST",
  "path": "/auth/login",
  "request_id": "550e8400-e29b-41d4-a716-446655440000",
  "client_host": "127.0.0.1"
}

{
  "timestamp": "2024-01-15T10:30:45.234Z",
  "level": "INFO",
  "action": "request_completed",
  "method": "POST",
  "path": "/auth/login",
  "status_code": 200,
  "duration_ms": 111,
  "request_id": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": "user-123",
  "tenant_id": "tenant-456"
}
```

**Excluded Paths:**

The following paths are excluded from detailed logging:
- `/health` - Health check endpoint
- `/metrics` - Metrics endpoint
- `/docs` - API documentation
- `/redoc` - ReDoc documentation
- `/openapi.json` - OpenAPI schema

**Requirements:** 15.1, 15.2, 15.10

---

## Middleware Order

Middleware is executed in the order it's added to the FastAPI app. The recommended order is:

1. **CORS Middleware** - Handle cross-origin requests first
2. **Request/Response Logging Middleware** - Log all requests before processing
3. **Tenant Context Middleware** - Extract tenant context from JWT
4. **Authentication Middleware** - Applied per-endpoint via dependencies

```python
# main.py
app = FastAPI()

# 1. CORS
app.add_middleware(CORSMiddleware, ...)

# 2. Logging
app.add_middleware(RequestResponseLoggingMiddleware, ...)

# 3. Tenant Context
app.add_middleware(TenantContextMiddleware)

# 4. Auth is applied per-endpoint via Depends(get_current_user)
```

---

## Testing

All middleware components have comprehensive test coverage:

```bash
# Run all middleware tests
pytest tests/test_*_middleware.py -v

# Run specific middleware tests
pytest tests/test_logging_middleware.py -v
pytest tests/test_auth_middleware.py -v
pytest tests/test_tenant_middleware.py -v
```

---

## Security Considerations

1. **Sensitive Data Sanitization**: The logging middleware automatically sanitizes passwords, tokens, and secrets from logs
2. **Request Body Logging**: Disabled by default to prevent logging sensitive data
3. **JWT Validation**: Auth middleware validates JWT signatures and expiration
4. **Tenant Isolation**: Tenant middleware ensures data isolation between tenants
5. **RBAC**: Role-based access control prevents unauthorized access

---

## Performance Considerations

1. **Response Body Logging**: Disabled by default to avoid performance overhead
2. **Excluded Paths**: Health checks and metrics endpoints skip detailed logging
3. **Async Operations**: All middleware uses async/await for non-blocking I/O
4. **Metrics Recording**: Lightweight metrics recording with minimal overhead

---

## Troubleshooting

### Issue: Logs don't contain user_id or tenant_id

**Solution**: Ensure the logging middleware is added BEFORE the tenant middleware in the middleware stack. The tenant middleware extracts tenant_id from JWT and stores it in request.state, which the logging middleware reads.

### Issue: Sensitive data appears in logs

**Solution**: Check that the field name matches one of the SENSITIVE_PATTERNS in the logging middleware. If needed, add custom patterns to the SENSITIVE_PATTERNS set.

### Issue: 401 Unauthorized on protected endpoints

**Solution**: Ensure the JWT token is included in the Authorization header as "Bearer <token>". Check that the token is valid and not expired.

### Issue: User can access data from other tenants

**Solution**: Ensure the tenant middleware is properly configured and that all database queries use the tenant-aware session or include tenant_id filtering.
