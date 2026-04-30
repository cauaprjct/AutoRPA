# Environment Variables Documentation

This document describes all environment variables used in the AutoRPA Studio application.

## Table of Contents

- [Backend Environment Variables](#backend-environment-variables)
- [Frontend Environment Variables](#frontend-environment-variables)
- [Setup Instructions](#setup-instructions)
- [Security Best Practices](#security-best-practices)

---

## Backend Environment Variables

### Database Configuration

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `DATABASE_URL` | ✅ Yes | - | PostgreSQL connection URL with asyncpg driver. Format: `postgresql+asyncpg://user:password@host:port/database` |

**Example:**
```bash
DATABASE_URL=postgresql+asyncpg://autorpa:autorpa_password@localhost:5432/autorpa_db
```

### Redis Configuration

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `REDIS_URL` | ✅ Yes | - | Redis connection URL. Format: `redis://host:port/db` |

**Example:**
```bash
REDIS_URL=redis://localhost:6379/0
```

### JWT Configuration

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `JWT_SECRET` | ✅ Yes | - | Secret key for JWT token signing. **Must be at least 32 characters long.** |
| `JWT_ALGORITHM` | No | `HS256` | Algorithm for JWT token signing (HS256, HS384, HS512) |
| `JWT_ACCESS_TOKEN_EXPIRE_MINUTES` | No | `15` | Access token expiration time in minutes (1-1440) |
| `JWT_REFRESH_TOKEN_EXPIRE_DAYS` | No | `7` | Refresh token expiration time in days (1-30) |

**Example:**
```bash
JWT_SECRET=your-secret-key-change-this-in-production-min-32-chars
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=15
JWT_REFRESH_TOKEN_EXPIRE_DAYS=7
```

⚠️ **Security Warning:** Never commit `JWT_SECRET` to version control. Generate a strong random secret for production:
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### Application URLs

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `FRONTEND_URL` | ✅ Yes | - | Frontend application URL (used for CORS and redirects) |
| `BACKEND_URL` | ✅ Yes | - | Backend API URL (used for internal references) |
| `CORS_ORIGINS` | No | `http://localhost:3000` | Comma-separated list of allowed CORS origins |

**Example:**
```bash
FRONTEND_URL=http://localhost:3000
BACKEND_URL=http://localhost:8000
CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
```

### Environment

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `ENVIRONMENT` | No | `development` | Application environment (`development`, `staging`, `production`) |
| `LOG_LEVEL` | No | `INFO` | Logging level (`DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`) |

**Example:**
```bash
ENVIRONMENT=development
LOG_LEVEL=DEBUG
```

### Password Hashing

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `BCRYPT_SALT_ROUNDS` | No | `12` | Number of bcrypt salt rounds for password hashing (10-15) |

**Example:**
```bash
BCRYPT_SALT_ROUNDS=12
```

### File Upload

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `MAX_UPLOAD_SIZE_MB` | No | `10` | Maximum file upload size in megabytes (1-100) |
| `UPLOAD_DIR` | No | `./uploads` | Directory for uploaded files |

**Example:**
```bash
MAX_UPLOAD_SIZE_MB=10
UPLOAD_DIR=./uploads
```

### Execution Engine

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `MAX_CONCURRENT_EXECUTIONS` | No | `10` | Maximum number of concurrent workflow executions per tenant (1-100) |
| `EXECUTION_TIMEOUT_SECONDS` | No | `300` | Maximum execution time for a workflow in seconds (30-3600) |

**Example:**
```bash
MAX_CONCURRENT_EXECUTIONS=10
EXECUTION_TIMEOUT_SECONDS=300
```

### LLM Configuration (Optional)

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `LLM_PROVIDER` | No | - | LLM provider (`openai`, `anthropic`, `google`) |
| `LLM_API_KEY` | No | - | API key for LLM provider |
| `LLM_MODEL` | No | `gpt-4-vision-preview` | LLM model to use |
| `LLM_TIMEOUT_SECONDS` | No | `30` | Timeout for LLM API calls in seconds (5-120) |

**Example:**
```bash
LLM_PROVIDER=openai
LLM_API_KEY=sk-...
LLM_MODEL=gpt-4-vision-preview
LLM_TIMEOUT_SECONDS=30
```

### WhatsApp Configuration (Optional)

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `WHATSAPP_API_URL` | No | - | WhatsApp Business API URL |
| `WHATSAPP_API_TOKEN` | No | - | WhatsApp Business API token |

**Example:**
```bash
WHATSAPP_API_URL=https://api.whatsapp.com/v1
WHATSAPP_API_TOKEN=your-token-here
```

### Playwright Configuration

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `PLAYWRIGHT_HEADLESS` | No | `true` | Run Playwright in headless mode (`true`, `false`) |
| `PLAYWRIGHT_TIMEOUT_MS` | No | `30000` | Playwright default timeout in milliseconds (5000-120000) |

**Example:**
```bash
PLAYWRIGHT_HEADLESS=true
PLAYWRIGHT_TIMEOUT_MS=30000
```

---

## Frontend Environment Variables

All frontend environment variables must be prefixed with `NEXT_PUBLIC_` to be exposed to the browser.

### Backend API Configuration

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `NEXT_PUBLIC_BACKEND_URL` | ✅ Yes | - | Backend API base URL |
| `NEXT_PUBLIC_WS_URL` | ✅ Yes | - | WebSocket server URL (must start with `ws://` or `wss://`) |

**Example:**
```bash
NEXT_PUBLIC_BACKEND_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000
```

### Frontend URL

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `NEXT_PUBLIC_FRONTEND_URL` | ✅ Yes | - | Frontend application URL |

**Example:**
```bash
NEXT_PUBLIC_FRONTEND_URL=http://localhost:3000
```

### Environment

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `NEXT_PUBLIC_ENVIRONMENT` | No | `development` | Application environment (`development`, `staging`, `production`) |

**Example:**
```bash
NEXT_PUBLIC_ENVIRONMENT=development
```

### Feature Flags

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `NEXT_PUBLIC_ENABLE_AI_AGENT` | No | `true` | Enable AI agent features |
| `NEXT_PUBLIC_ENABLE_RECORDING_MODE` | No | `true` | Enable recording mode |
| `NEXT_PUBLIC_ENABLE_DOCUMENT_INTELLIGENCE` | No | `true` | Enable document intelligence features |

**Example:**
```bash
NEXT_PUBLIC_ENABLE_AI_AGENT=true
NEXT_PUBLIC_ENABLE_RECORDING_MODE=true
NEXT_PUBLIC_ENABLE_DOCUMENT_INTELLIGENCE=true
```

### Upload Configuration

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `NEXT_PUBLIC_MAX_FILE_SIZE_MB` | No | `10` | Maximum file upload size in MB (1-100) |

**Example:**
```bash
NEXT_PUBLIC_MAX_FILE_SIZE_MB=10
```

### WebSocket Configuration

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `NEXT_PUBLIC_WS_RECONNECT_INTERVAL_MS` | No | `3000` | WebSocket reconnection interval in milliseconds (1000-60000) |
| `NEXT_PUBLIC_WS_MAX_RECONNECT_ATTEMPTS` | No | `5` | Maximum WebSocket reconnection attempts (1-20) |

**Example:**
```bash
NEXT_PUBLIC_WS_RECONNECT_INTERVAL_MS=3000
NEXT_PUBLIC_WS_MAX_RECONNECT_ATTEMPTS=5
```

### Analytics (Optional)

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `NEXT_PUBLIC_ANALYTICS_ID` | No | - | Analytics tracking ID (e.g., Google Analytics) |

**Example:**
```bash
NEXT_PUBLIC_ANALYTICS_ID=G-XXXXXXXXXX
```

### Sentry (Optional)

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `NEXT_PUBLIC_SENTRY_DSN` | No | - | Sentry DSN for error tracking |

**Example:**
```bash
NEXT_PUBLIC_SENTRY_DSN=https://xxx@xxx.ingest.sentry.io/xxx
```

---

## Setup Instructions

### Local Development

1. **Backend Setup:**
   ```bash
   cd backend
   cp .env.example .env
   # Edit .env with your local configuration
   ```

2. **Frontend Setup:**
   ```bash
   cd frontend
   cp .env.example .env.local
   # Edit .env.local with your local configuration
   ```

3. **Verify Configuration:**
   
   Backend validation happens automatically when the application starts. If any required variables are missing or invalid, you'll see a detailed error message.
   
   Frontend validation happens at build time. Run:
   ```bash
   cd frontend
   npm run build
   ```

### Docker Setup

When using Docker Compose, environment variables are automatically loaded from `.env` files. Ensure both `backend/.env` and `frontend/.env.local` are configured before running:

```bash
docker-compose up
```

### Production Deployment

1. **Never commit `.env` files to version control**
2. **Use secure secret management** (AWS Secrets Manager, HashiCorp Vault, etc.)
3. **Generate strong random secrets** for `JWT_SECRET`
4. **Use HTTPS** in production (`https://` for URLs, `wss://` for WebSocket)
5. **Set `ENVIRONMENT=production`**
6. **Set `LOG_LEVEL=INFO` or `WARNING`**
7. **Disable debug features** (set `PLAYWRIGHT_HEADLESS=true`)

---

## Security Best Practices

### 🔒 Secrets Management

- **Never commit secrets to Git:** All `.env` files are gitignored
- **Use strong random secrets:** Generate `JWT_SECRET` with at least 32 characters
- **Rotate secrets regularly:** Change `JWT_SECRET` periodically in production
- **Use environment-specific secrets:** Different secrets for dev/staging/production

### 🛡️ Production Checklist

- [ ] `JWT_SECRET` is a strong random string (32+ characters)
- [ ] `ENVIRONMENT=production`
- [ ] `LOG_LEVEL=INFO` or `WARNING`
- [ ] All URLs use HTTPS/WSS
- [ ] `CORS_ORIGINS` is restricted to your frontend domain
- [ ] Database credentials are secure and not default values
- [ ] LLM API keys are valid and have appropriate rate limits
- [ ] File upload directory has proper permissions
- [ ] Secrets are stored in a secure secret management system

### 🔍 Validation

Both backend and frontend have automatic environment variable validation:

- **Backend:** Uses Pydantic Settings to validate all variables at startup
- **Frontend:** Uses Zod to validate all variables at build time

If validation fails, you'll see detailed error messages indicating which variables are missing or invalid.

---

## Troubleshooting

### Backend won't start

**Error:** `ValidationError: JWT_SECRET must be at least 32 characters`

**Solution:** Ensure `JWT_SECRET` in `backend/.env` is at least 32 characters long.

---

### Frontend build fails

**Error:** `Invalid environment variables: NEXT_PUBLIC_BACKEND_URL must be a valid URL`

**Solution:** Ensure `NEXT_PUBLIC_BACKEND_URL` in `frontend/.env.local` is a valid URL (e.g., `http://localhost:8000`).

---

### CORS errors in browser

**Error:** `Access to XMLHttpRequest blocked by CORS policy`

**Solution:** Ensure `CORS_ORIGINS` in `backend/.env` includes your frontend URL (e.g., `http://localhost:3000`).

---

### WebSocket connection fails

**Error:** `WebSocket connection failed`

**Solution:** 
1. Ensure `NEXT_PUBLIC_WS_URL` starts with `ws://` (or `wss://` for production)
2. Ensure backend WebSocket server is running
3. Check firewall/network settings

---

## References

- [Pydantic Settings Documentation](https://docs.pydantic.dev/latest/concepts/pydantic_settings/)
- [Zod Documentation](https://zod.dev/)
- [Next.js Environment Variables](https://nextjs.org/docs/app/building-your-application/configuring/environment-variables)
- [FastAPI Configuration](https://fastapi.tiangolo.com/advanced/settings/)
