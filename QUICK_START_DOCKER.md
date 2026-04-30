# AutoRPA Studio - Docker Quick Start

## 🚀 Quick Start (5 Minutes)

### Prerequisites
- Docker Desktop installed and running
- 4GB+ RAM available
- Ports 3000, 8000, 5432, 6379 available

### Start Everything

```bash
# 1. Create environment file
cp .env.example .env

# 2. Start all services
docker compose up -d --build

# 3. Wait for services to initialize (30-60 seconds)
docker compose ps

# 4. Access the application
# Frontend: http://localhost:3000
# Backend: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### Verify Everything Works

```bash
# Run automated tests
.\test-docker-environment.ps1  # Windows
./test-docker-environment.sh   # Linux/macOS
```

---

## 📋 Manual Verification

### Check Services
```bash
docker compose ps
```

Expected: All services showing "running" status

### Test Frontend
```bash
curl http://localhost:3000/api/health
```

Expected: `{"status":"healthy"}`

### Test Backend
```bash
curl http://localhost:8000/health
```

Expected: `{"status":"healthy","database":"connected","redis":"connected"}`

### Test API Docs
Open in browser: http://localhost:8000/docs

---

## 🛠️ Common Commands

```bash
# View logs
docker compose logs -f

# View specific service logs
docker compose logs -f backend

# Restart a service
docker compose restart backend

# Stop all services
docker compose down

# Stop and remove volumes (clean slate)
docker compose down -v

# Rebuild a service
docker compose up -d --build backend
```

---

## 🔍 Troubleshooting

### Services won't start?
```bash
# Check Docker is running
docker --version

# Check logs
docker compose logs

# Restart Docker Desktop
```

### Port already in use?
```bash
# Find what's using the port (Windows)
netstat -ano | findstr :3000

# Find what's using the port (Linux/macOS)
lsof -i :3000
```

### Database connection failed?
```bash
# Wait longer (PostgreSQL takes 30-60 seconds)
sleep 60

# Check PostgreSQL logs
docker compose logs postgres

# Restart backend
docker compose restart backend
```

---

## 📚 Full Documentation

- **Complete Testing Guide:** [DOCKER_TESTING.md](DOCKER_TESTING.md)
- **Task Checklist:** [TASK_5.5_CHECKLIST.md](TASK_5.5_CHECKLIST.md)
- **Completion Summary:** [TASK_5.5_COMPLETION_SUMMARY.md](TASK_5.5_COMPLETION_SUMMARY.md)

---

## ✅ Success Checklist

- [ ] All services running
- [ ] Frontend accessible (http://localhost:3000)
- [ ] Backend accessible (http://localhost:8000)
- [ ] API docs accessible (http://localhost:8000/docs)
- [ ] Health checks passing
- [ ] No errors in logs

---

## 🎯 Next Steps

1. Run database migrations:
   ```bash
   docker compose exec backend alembic upgrade head
   ```

2. Seed initial data:
   ```bash
   docker compose exec backend python scripts/seed_data.py
   ```

3. Test authentication:
   - Register a user
   - Login and get JWT token
   - Access protected endpoints

4. Continue with Task 6.1 (Frontend setup)

---

**Need Help?** Check [DOCKER_TESTING.md](DOCKER_TESTING.md) for detailed troubleshooting.
