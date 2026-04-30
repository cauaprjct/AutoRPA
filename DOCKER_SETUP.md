# Docker Setup Guide - AutoRPA Studio

This guide provides detailed information about the Docker Compose setup for AutoRPA Studio.

## 📋 Table of Contents

- [Architecture Overview](#architecture-overview)
- [Services Configuration](#services-configuration)
- [Environment Variables](#environment-variables)
- [Health Checks](#health-checks)
- [Volumes and Persistence](#volumes-and-persistence)
- [Networking](#networking)
- [Service Dependencies](#service-dependencies)
- [Troubleshooting](#troubleshooting)

## 🏗️ Architecture Overview

AutoRPA Studio uses a microservices architecture with the following components:

```
┌─────────────────────────────────────────────────────────────┐
│                     Docker Network                          │
│                    (autorpa-network)                        │
│                                                             │
│  ┌──────────┐    ┌──────────┐    ┌──────────┐            │
│  │          │    │          │    │          │            │
│  │ Frontend │───▶│ Backend  │───▶│PostgreSQL│            │
│  │  :3000   │    │  :8000   │    │  :5432   │            │
│  │          │    │          │    │          │            │
│  └──────────┘    └────┬─────┘    └──────────┘            │
│                       │                                    │
│                       │          ┌──────────┐            │
│                       └─────────▶│  Redis   │            │
│                                  │  :6379   │            │
│                                  │          │            │
│                                  └──────────┘            │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

## 🔧 Services Configuration

### PostgreSQL Database

**Image:** `postgres:16-alpine`  
**Port:** 5432  
**Purpose:** Primary relational database for storing tenants, users, workflows, executions, and all application data.

**Configuration:**
- Uses Alpine Linux for minimal image size
- Persistent volume for data storage
- Health check using `pg_isready`
- Custom PGDATA location for better volume management

**Environment Variables:**
- `POSTGRES_USER`: Database username (default: autorpa)
- `POSTGRES_PASSWORD`: Database password (default: autorpa_password)
- `POSTGRES_DB`: Database name (default: autorpa_db)

### Redis Cache & Queue

**Image:** `redis:7-alpine`  
**Port:** 6379  
**Purpose:** Caching layer and message queue for background jobs.

**Configuration:**
- AOF (Append Only File) persistence enabled
- Optional password protection
- Persistent volume for data storage
- Health check using `redis-cli ping`

**Environment Variables:**
- `REDIS_PASSWORD`: Optional password for Redis authentication

### Backend API

**Build:** `./backend/Dockerfile`  
**Port:** 8000  
**Purpose:** FastAPI application providing REST API endpoints.

**Configuration:**
- Built from local Dockerfile
- Waits for PostgreSQL and Redis to be healthy before starting
- Includes Playwright for browser automation
- Health check on `/health` endpoint
- Volume mount for development hot-reload
- Separate volume for file uploads

**Key Features:**
- Python 3.12 with Poetry dependency management
- Async SQLAlchemy for database operations
- Alembic for database migrations
- JWT authentication
- Multi-tenant architecture

### Frontend Application

**Build:** `./frontend/Dockerfile`  
**Port:** 3000  
**Purpose:** Next.js 15 application providing the user interface.

**Configuration:**
- Multi-stage build for optimized production image
- Waits for Backend to be healthy before starting
- Health check on `/api/health` endpoint
- Standalone output mode for minimal runtime

**Key Features:**
- Next.js 15 with App Router
- TypeScript for type safety
- Tailwind CSS for styling
- React Flow for workflow visualization

## 🌍 Environment Variables

### Required Variables

These variables **must** be configured before running in production:

```bash
# Security - CRITICAL
JWT_SECRET=<generate-a-strong-secret-minimum-32-characters>
POSTGRES_PASSWORD=<secure-database-password>

# Optional but recommended
REDIS_PASSWORD=<secure-redis-password>
```

### Optional Variables

These have sensible defaults but can be customized:

```bash
# Database
POSTGRES_USER=autorpa
POSTGRES_DB=autorpa_db
POSTGRES_PORT=5432

# Redis
REDIS_PORT=6379

# Application URLs
FRONTEND_URL=http://localhost:3000
BACKEND_URL=http://localhost:8000
NEXT_PUBLIC_API_URL=http://localhost:8000

# JWT Configuration
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=15
JWT_REFRESH_TOKEN_EXPIRE_DAYS=7

# Environment
ENVIRONMENT=development
NODE_ENV=production
LOG_LEVEL=INFO

# LLM (for AI features)
LLM_PROVIDER=openai
LLM_API_KEY=<your-api-key>
LLM_MODEL=gpt-4-vision-preview
```

### Generating Secure Secrets

**JWT Secret (Linux/Mac):**
```bash
openssl rand -base64 32
```

**JWT Secret (PowerShell):**
```powershell
[Convert]::ToBase64String((1..32 | ForEach-Object { Get-Random -Minimum 0 -Maximum 256 }))
```

## 🏥 Health Checks

All services implement health checks to ensure proper startup order and reliability.

### PostgreSQL Health Check

```yaml
healthcheck:
  test: ["CMD-SHELL", "pg_isready -U autorpa -d autorpa_db"]
  interval: 10s
  timeout: 5s
  retries: 5
  start_period: 10s
```

**What it checks:** Database is accepting connections

### Redis Health Check

```yaml
healthcheck:
  test: ["CMD", "redis-cli", "ping"]
  interval: 10s
  timeout: 5s
  retries: 5
  start_period: 10s
```

**What it checks:** Redis server is responding to commands

### Backend Health Check

```yaml
healthcheck:
  test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
  interval: 30s
  timeout: 10s
  retries: 3
  start_period: 40s
```

**What it checks:** FastAPI application is running and responding

### Frontend Health Check

```yaml
healthcheck:
  test: ["CMD-SHELL", "node -e \"require('http').get('http://localhost:3000/api/health', ...)\""]
  interval: 30s
  timeout: 10s
  retries: 3
  start_period: 40s
```

**What it checks:** Next.js application is running and responding

## 💾 Volumes and Persistence

### Named Volumes

Three named volumes ensure data persistence across container restarts:

1. **postgres_data**
   - Stores all PostgreSQL data
   - Location: `/var/lib/postgresql/data`
   - Survives container recreation

2. **redis_data**
   - Stores Redis AOF and RDB files
   - Location: `/data`
   - Survives container recreation

3. **backend_uploads**
   - Stores user-uploaded files
   - Location: `/app/uploads`
   - Survives container recreation

### Bind Mounts

Development mode uses bind mounts for hot-reload:

```yaml
volumes:
  - ./backend:/app  # Backend source code
```

**Note:** In production, remove bind mounts and rely only on named volumes.

### Volume Management

```bash
# List volumes
docker volume ls

# Inspect a volume
docker volume inspect autorpa-postgres-data

# Backup a volume
docker run --rm -v autorpa-postgres-data:/data -v $(pwd):/backup alpine tar czf /backup/postgres-backup.tar.gz /data

# Restore a volume
docker run --rm -v autorpa-postgres-data:/data -v $(pwd):/backup alpine tar xzf /backup/postgres-backup.tar.gz -C /

# Remove all volumes (CAUTION: deletes all data)
docker compose down -v
```

## 🌐 Networking

### Network Configuration

All services communicate through a custom bridge network:

```yaml
networks:
  autorpa-network:
    driver: bridge
    name: autorpa-network
```

**Benefits:**
- Service discovery by container name
- Isolated from other Docker networks
- Automatic DNS resolution

### Service Communication

Services communicate using container names:

- Frontend → Backend: `http://backend:8000`
- Backend → PostgreSQL: `postgres:5432`
- Backend → Redis: `redis:6379`

### Port Mapping

Only necessary ports are exposed to the host:

| Service    | Internal Port | External Port | Purpose           |
|------------|---------------|---------------|-------------------|
| Frontend   | 3000          | 3000          | Web UI            |
| Backend    | 8000          | 8000          | REST API          |
| PostgreSQL | 5432          | 5432          | Database (dev)    |
| Redis      | 6379          | 6379          | Cache/Queue (dev) |

**Production Note:** In production, only expose frontend (3000) and backend (8000) ports. Keep database and Redis internal.

## 🔗 Service Dependencies

Services start in the correct order using `depends_on` with health conditions:

```
PostgreSQL ─┐
            ├─▶ Backend ─▶ Frontend
Redis ──────┘
```

**Startup Sequence:**

1. **PostgreSQL** and **Redis** start simultaneously
2. Both must pass health checks
3. **Backend** starts after PostgreSQL and Redis are healthy
4. Backend must pass health check
5. **Frontend** starts after Backend is healthy

**Why this matters:**
- Prevents connection errors during startup
- Ensures database migrations can run
- Guarantees API is available before UI loads

## 🔍 Troubleshooting

### Service Won't Start

**Check logs:**
```bash
docker compose logs <service-name>
```

**Check health status:**
```bash
docker compose ps
```

**Restart specific service:**
```bash
docker compose restart <service-name>
```

### Database Connection Errors

**Symptoms:**
- Backend logs show "connection refused"
- Backend health check fails

**Solutions:**

1. Verify PostgreSQL is healthy:
   ```bash
   docker compose ps postgres
   ```

2. Check PostgreSQL logs:
   ```bash
   docker compose logs postgres
   ```

3. Test connection manually:
   ```bash
   docker compose exec postgres psql -U autorpa -d autorpa_db -c "SELECT 1;"
   ```

4. Verify environment variables:
   ```bash
   docker compose config
   ```

### Redis Connection Errors

**Symptoms:**
- Backend logs show Redis connection errors
- Caching doesn't work

**Solutions:**

1. Check Redis is running:
   ```bash
   docker compose ps redis
   ```

2. Test Redis connection:
   ```bash
   docker compose exec redis redis-cli ping
   ```

3. If password is set, test with auth:
   ```bash
   docker compose exec redis redis-cli -a <password> ping
   ```

### Port Already in Use

**Symptoms:**
- Error: "port is already allocated"

**Solutions:**

1. Find process using the port:
   ```bash
   # Linux/Mac
   lsof -i :3000
   
   # Windows
   netstat -ano | findstr :3000
   ```

2. Change port in `.env`:
   ```bash
   FRONTEND_PORT=3001
   BACKEND_PORT=8001
   ```

3. Restart services:
   ```bash
   docker compose down
   docker compose up -d
   ```

### Out of Disk Space

**Symptoms:**
- Build fails with "no space left on device"
- Services crash unexpectedly

**Solutions:**

1. Clean up unused Docker resources:
   ```bash
   docker system prune -a --volumes
   ```

2. Remove old images:
   ```bash
   docker image prune -a
   ```

3. Check disk usage:
   ```bash
   docker system df
   ```

### Slow Performance

**Symptoms:**
- Services take long to start
- API responses are slow

**Solutions:**

1. Check resource usage:
   ```bash
   docker stats
   ```

2. Increase Docker resources (Docker Desktop):
   - Settings → Resources → Advanced
   - Increase CPU and Memory allocation

3. Optimize volumes (Windows/Mac):
   - Use named volumes instead of bind mounts
   - Enable VirtioFS (Mac) or WSL2 (Windows)

### Migration Errors

**Symptoms:**
- Backend fails to start
- Database schema errors

**Solutions:**

1. Check migration status:
   ```bash
   docker compose exec backend alembic current
   ```

2. Run migrations manually:
   ```bash
   docker compose exec backend alembic upgrade head
   ```

3. Reset database (CAUTION: deletes all data):
   ```bash
   docker compose down -v
   docker compose up -d
   ```

### Frontend Build Errors

**Symptoms:**
- Frontend container exits immediately
- Build fails during `docker compose up`

**Solutions:**

1. Check build logs:
   ```bash
   docker compose logs frontend
   ```

2. Rebuild without cache:
   ```bash
   docker compose build --no-cache frontend
   ```

3. Verify Node.js version compatibility:
   - Check `frontend/package.json` for required Node version
   - Ensure Dockerfile uses compatible Node image

## 📊 Monitoring

### View Real-time Logs

```bash
# All services
docker compose logs -f

# Specific service
docker compose logs -f backend

# Last 100 lines
docker compose logs --tail=100 backend
```

### Check Resource Usage

```bash
# Real-time stats
docker stats

# Specific container
docker stats autorpa-backend
```

### Inspect Service Configuration

```bash
# View resolved configuration
docker compose config

# View specific service
docker compose config backend
```

## 🚀 Production Deployment

### Security Checklist

- [ ] Change all default passwords
- [ ] Generate strong JWT secret (min 32 chars)
- [ ] Set `ENVIRONMENT=production`
- [ ] Configure CORS with specific origins
- [ ] Remove PostgreSQL and Redis port mappings
- [ ] Enable Redis password authentication
- [ ] Use HTTPS with reverse proxy
- [ ] Set up automated backups
- [ ] Configure log aggregation
- [ ] Enable monitoring and alerting

### Production docker-compose.override.yml

Create `docker-compose.prod.yml`:

```yaml
version: '3.9'

services:
  postgres:
    ports: []  # Don't expose to host
    
  redis:
    ports: []  # Don't expose to host
    
  backend:
    volumes:
      - backend_uploads:/app/uploads  # Remove bind mount
    
  frontend:
    environment:
      NODE_ENV: production
```

Run with:
```bash
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

## 📚 Additional Resources

- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [PostgreSQL Docker Hub](https://hub.docker.com/_/postgres)
- [Redis Docker Hub](https://hub.docker.com/_/redis)
- [Next.js Docker Deployment](https://nextjs.org/docs/deployment#docker-image)
- [FastAPI Docker Deployment](https://fastapi.tiangolo.com/deployment/docker/)

## 🆘 Getting Help

If you encounter issues not covered in this guide:

1. Check the main [README.md](README.md)
2. Review service-specific documentation:
   - [Backend README](backend/README.md)
   - [Frontend README](frontend/README.md)
3. Check Docker Compose logs for error messages
4. Search existing issues in the project repository
5. Create a new issue with:
   - Output of `docker compose ps`
   - Relevant logs from `docker compose logs`
   - Your `.env` configuration (redact secrets)
   - System information (OS, Docker version)
