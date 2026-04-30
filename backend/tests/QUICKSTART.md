# Test Database Quick Start Guide

## 🚀 Get Started in 3 Steps

### 1. Start Test Database

**Linux/Mac:**
```bash
./backend/scripts/test_db.sh start
```

**Windows (PowerShell):**
```powershell
.\backend\scripts\test_db.ps1 start
```

**Or manually with Docker Compose:**
```bash
docker-compose -f docker-compose.test.yml up -d
```

### 2. Run Tests

```bash
cd backend
pytest
```

### 3. Stop Test Database

**Linux/Mac:**
```bash
./backend/scripts/test_db.sh down
```

**Windows (PowerShell):**
```powershell
.\backend\scripts\test_db.ps1 down
```

---

## 📋 Common Commands

### Run All Tests
```bash
cd backend
pytest
```

### Run Tests with Coverage
```bash
cd backend
pytest --cov=src --cov-report=html
```

### Run Only Unit Tests (Fast)
```bash
cd backend
pytest -m unit
```

### Run Only Integration Tests
```bash
cd backend
pytest -m integration
```

### Run Specific Test File
```bash
cd backend
pytest tests/integration/test_auth_endpoints.py
```

### Run Tests in Parallel (Faster)
```bash
cd backend
pip install pytest-xdist
pytest -n auto
```

---

## 🔧 Helper Scripts

### Using test_db.sh (Linux/Mac)

```bash
# Start test database
./backend/scripts/test_db.sh start

# Run tests (auto-starts database if needed)
./backend/scripts/test_db.sh test

# Run specific tests
./backend/scripts/test_db.sh test -m unit

# Check database status
./backend/scripts/test_db.sh status

# View logs
./backend/scripts/test_db.sh logs

# Connect to database
./backend/scripts/test_db.sh connect

# Reset database (clean slate)
./backend/scripts/test_db.sh reset

# Stop and cleanup
./backend/scripts/test_db.sh down
```

### Using test_db.ps1 (Windows PowerShell)

```powershell
# Start test database
.\backend\scripts\test_db.ps1 start

# Run tests (auto-starts database if needed)
.\backend\scripts\test_db.ps1 test

# Run specific tests
.\backend\scripts\test_db.ps1 test -m unit

# Check database status
.\backend\scripts\test_db.ps1 status

# View logs
.\backend\scripts\test_db.ps1 logs

# Connect to database
.\backend\scripts\test_db.ps1 connect

# Reset database (clean slate)
.\backend\scripts\test_db.ps1 reset

# Stop and cleanup
.\backend\scripts\test_db.ps1 down
```

---

## 🐛 Troubleshooting

### Port Already in Use

If port 5433 is already in use, change it in `.env`:

```bash
TEST_POSTGRES_PORT=5434
TEST_DATABASE_URL=postgresql+asyncpg://autorpa:autorpa_test_password@localhost:5434/autorpa_test
```

Then restart the test database.

### Database Not Ready

Wait for the database to be healthy:

```bash
docker-compose -f docker-compose.test.yml ps
```

Look for `(healthy)` status next to `postgres-test`.

### Tests Failing with Connection Error

1. Check if test database is running:
   ```bash
   docker-compose -f docker-compose.test.yml ps
   ```

2. Check logs for errors:
   ```bash
   docker-compose -f docker-compose.test.yml logs postgres-test
   ```

3. Reset the database:
   ```bash
   docker-compose -f docker-compose.test.yml down -v
   docker-compose -f docker-compose.test.yml up -d
   ```

### Clean Slate

To completely reset everything:

```bash
# Stop and remove all test containers and volumes
docker-compose -f docker-compose.test.yml down -v

# Remove any orphaned containers
docker-compose -f docker-compose.test.yml down --remove-orphans

# Start fresh
docker-compose -f docker-compose.test.yml up -d
```

---

## 📊 Viewing Coverage Reports

After running tests with coverage:

```bash
pytest --cov=src --cov-report=html
```

Open the HTML report:

**Windows:**
```bash
start htmlcov/index.html
```

**Linux:**
```bash
xdg-open htmlcov/index.html
```

**Mac:**
```bash
open htmlcov/index.html
```

---

## ✅ Verify Setup

Run this command to verify everything is working:

```bash
# Start database
docker-compose -f docker-compose.test.yml up -d

# Wait a few seconds
sleep 5

# Check status (should show "healthy")
docker-compose -f docker-compose.test.yml ps

# Run a simple test
cd backend
pytest tests/ -v --tb=short

# Cleanup
cd ..
docker-compose -f docker-compose.test.yml down -v
```

If all steps complete without errors, your test setup is working correctly! 🎉

---

## 📚 More Information

For detailed documentation, see [README.md](./README.md)

