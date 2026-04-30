# Docker Environment Testing Guide

## Task 5.5: Test Complete Docker Environment

This document provides comprehensive instructions for testing the AutoRPA Studio Docker environment.

**Requirements Covered:** 16.3, 16.4, 16.5, 16.10

---

## Prerequisites

1. **Docker Desktop** installed and running
   - Download from: https://www.docker.com/products/docker-desktop
   - Minimum version: Docker 20.10+ with Docker Compose V2

2. **Environment Configuration**
   - `.env` file created from `.env.example`
   - All required environment variables configured

3. **System Resources**
   - Minimum 4GB RAM available for Docker
   - Minimum 10GB disk space for images and volumes

---

## Quick Start

### Windows (PowerShell)
```powershell
.\test-docker-environment.ps1
```

### Linux/macOS (Bash)
```bash
chmod +x test-docker-environment.sh
./test-docker-environment.sh
```

---

## Manual Testing Steps

### Step 1: Verify Docker Installation

```bash
docker --version
docker compose version
```

Expected output:
- Docker version 20.10 or higher
- Docker Compose version 2.0 or higher

### Step 2: Create Environment File

```bash
# Copy example environment file
cp .env.example .env

# Review and update variables if needed
# Especially: JWT_SECRET, POSTGRES_PASSWORD, REDIS_PASSWORD
```

### Step 3: Build and Start Services

```bash
# Build images and start all services
docker compose up -d --build

# Expected services:
# - autorpa-postgres (PostgreSQL 16)
# - autorpa-redis (Redis 7)
# - autorpa-backend (FastAPI)
# - autorpa-frontend (Next.js 15)
```

### Step 4: Wait for Services to Initialize

```bash
# Wait 30-60 seconds for all services to be healthy
sleep 30

# Check service status
docker compose ps
```

Expected output:
```
NAME                 SERVICE    STATUS      PORTS
autorpa-backend      backend    running     0.0.0.0:8000->8000/tcp
autorpa-frontend     frontend   running     0.0.0.0:3000->3000/tcp
autorpa-postgres     postgres   running     0.0.0.0:5432->5432/tcp
autorpa-redis        redis      running     0.0.0.0:6379->6379/tcp
```

### Step 5: Test Frontend Accessibility

#### Test 1: Frontend Root Endpoint
```bash
curl http://localhost:3000
```

**Expected Result:**
- HTTP 200 OK
- Next.js application HTML response

#### Test 2: Frontend Health Endpoint
```bash
curl http://localhost:3000/api/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00.000Z",
  "service": "autorpa-frontend"
}
```

### Step 6: Test Backend Accessibility

#### Test 1: Backend Root Endpoint
```bash
curl http://localhost:8000
```

**Expected Response:**
```json
{
  "message": "AutoRPA Studio API",
  "version": "0.1.0",
  "status": "running"
}
```

#### Test 2: Backend Health Endpoint
```bash
curl http://localhost:8000/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "database": "connected",
  "redis": "connected",
  "timestamp": "2024-01-15T10:30:00.000000"
}
```

**Validation:**
- `status` should be "healthy"
- `database` should be "connected"
- `redis` should be "connected"

#### Test 3: Backend API Documentation
```bash
curl http://localhost:8000/docs
```

**Expected Result:**
- HTTP 200 OK
- Swagger UI HTML response
- Interactive API documentation

### Step 7: Test Database Connection

```bash
# Connect to PostgreSQL container
docker compose exec postgres psql -U autorpa -d autorpa_db

# Run test query
SELECT version();

# List tables
\dt

# Exit
\q
```

**Expected Result:**
- Successful connection to database
- PostgreSQL version displayed
- Tables: `tenants`, `users` (from migrations)

### Step 8: Test Redis Connection

```bash
# Connect to Redis container
docker compose exec redis redis-cli

# Test ping
PING

# Set and get a test value
SET test_key "test_value"
GET test_key

# Exit
exit
```

**Expected Result:**
- PONG response from PING
- Successful SET and GET operations

---

## Verification Checklist

Use this checklist to verify all requirements:

### Requirement 16.3: Frontend Accessibility
- [ ] Frontend accessible at http://localhost:3000
- [ ] Frontend returns HTTP 200 status
- [ ] Frontend health endpoint responds correctly
- [ ] Frontend UI loads in browser

### Requirement 16.4: Backend Accessibility
- [ ] Backend accessible at http://localhost:8000
- [ ] Backend returns HTTP 200 status
- [ ] Backend health endpoint responds correctly
- [ ] Backend root endpoint returns correct JSON

### Requirement 16.5: API Documentation
- [ ] API docs accessible at http://localhost:8000/docs
- [ ] Swagger UI loads correctly
- [ ] All endpoints documented
- [ ] Interactive API testing works

### Requirement 16.10: Service Health Checks
- [ ] PostgreSQL health check passes
- [ ] Redis health check passes
- [ ] Backend health check passes
- [ ] Frontend health check passes
- [ ] Database connection verified
- [ ] Redis connection verified

---

## Troubleshooting

### Issue: Services Not Starting

**Symptoms:**
- `docker compose up` fails
- Services show "unhealthy" status

**Solutions:**
1. Check Docker Desktop is running
2. Verify `.env` file exists and is valid
3. Check port availability (3000, 8000, 5432, 6379)
4. Review logs: `docker compose logs [service-name]`

### Issue: Database Connection Failed

**Symptoms:**
- Backend health check shows `database: "error: ..."`
- Backend logs show connection errors

**Solutions:**
1. Wait longer for PostgreSQL to initialize (up to 60 seconds)
2. Check PostgreSQL logs: `docker compose logs postgres`
3. Verify DATABASE_URL in .env matches docker-compose.yml
4. Restart services: `docker compose restart backend`

### Issue: Redis Connection Failed

**Symptoms:**
- Backend health check shows `redis: "error: ..."`
- Backend logs show Redis connection errors

**Solutions:**
1. Check Redis logs: `docker compose logs redis`
2. Verify REDIS_URL in .env matches docker-compose.yml
3. Ensure Redis password matches (if set)
4. Restart services: `docker compose restart backend`

### Issue: Frontend Not Accessible

**Symptoms:**
- Cannot access http://localhost:3000
- Connection refused or timeout

**Solutions:**
1. Check frontend logs: `docker compose logs frontend`
2. Verify frontend container is running: `docker compose ps`
3. Check if port 3000 is already in use
4. Rebuild frontend: `docker compose up -d --build frontend`

### Issue: Backend Not Accessible

**Symptoms:**
- Cannot access http://localhost:8000
- Connection refused or timeout

**Solutions:**
1. Check backend logs: `docker compose logs backend`
2. Verify backend container is running: `docker compose ps`
3. Check if port 8000 is already in use
4. Rebuild backend: `docker compose up -d --build backend`

---

## Viewing Logs

### All Services
```bash
docker compose logs -f
```

### Specific Service
```bash
docker compose logs -f backend
docker compose logs -f frontend
docker compose logs -f postgres
docker compose logs -f redis
```

### Last N Lines
```bash
docker compose logs --tail=50 backend
```

---

## Stopping Services

### Stop All Services
```bash
docker compose down
```

### Stop and Remove Volumes (Clean Slate)
```bash
docker compose down -v
```

### Stop Specific Service
```bash
docker compose stop backend
```

---

## Performance Validation

### Response Time Tests

```bash
# Test backend response time
time curl http://localhost:8000/health

# Test frontend response time
time curl http://localhost:3000/api/health
```

**Expected:**
- Backend health check: < 500ms
- Frontend health check: < 200ms

### Resource Usage

```bash
# Check container resource usage
docker stats --no-stream
```

**Expected:**
- Backend: < 500MB RAM
- Frontend: < 300MB RAM
- PostgreSQL: < 200MB RAM
- Redis: < 50MB RAM

---

## Success Criteria

Task 5.5 is considered complete when:

1. ✅ All four services start successfully with `docker compose up`
2. ✅ Frontend is accessible at http://localhost:3000
3. ✅ Backend is accessible at http://localhost:8000
4. ✅ Backend API docs accessible at http://localhost:8000/docs
5. ✅ Backend health check shows database: "connected"
6. ✅ Backend health check shows redis: "connected"
7. ✅ All health checks pass
8. ✅ No errors in service logs

---

## Next Steps

After successful Docker environment testing:

1. **Run Database Migrations**
   ```bash
   docker compose exec backend alembic upgrade head
   ```

2. **Seed Initial Data**
   ```bash
   docker compose exec backend python scripts/seed_data.py
   ```

3. **Test Authentication Endpoints**
   - Register a new user
   - Login and receive JWT token
   - Access protected endpoints

4. **Proceed to Task 6.1**
   - Setup shadcn/ui components library
   - Continue with frontend development

---

## Additional Resources

- **Docker Compose Documentation:** https://docs.docker.com/compose/
- **FastAPI Documentation:** https://fastapi.tiangolo.com/
- **Next.js Documentation:** https://nextjs.org/docs
- **PostgreSQL Documentation:** https://www.postgresql.org/docs/
- **Redis Documentation:** https://redis.io/documentation

---

## Test Results Template

Use this template to document your test results:

```
Date: _______________
Tester: _______________
Environment: _______________

Service Status:
- [ ] PostgreSQL: Running / Stopped / Error
- [ ] Redis: Running / Stopped / Error
- [ ] Backend: Running / Stopped / Error
- [ ] Frontend: Running / Stopped / Error

Endpoint Tests:
- [ ] Frontend (http://localhost:3000): Pass / Fail
- [ ] Frontend Health: Pass / Fail
- [ ] Backend (http://localhost:8000): Pass / Fail
- [ ] Backend Health: Pass / Fail
- [ ] API Docs (http://localhost:8000/docs): Pass / Fail

Connection Tests:
- [ ] Database Connection: Pass / Fail
- [ ] Redis Connection: Pass / Fail

Issues Encountered:
_______________________________________________
_______________________________________________

Resolution:
_______________________________________________
_______________________________________________

Overall Result: Pass / Fail
```

---

**Document Version:** 1.0  
**Last Updated:** 2024-01-15  
**Task:** 5.5 - Test Complete Docker Environment  
**Requirements:** 16.3, 16.4, 16.5, 16.10
