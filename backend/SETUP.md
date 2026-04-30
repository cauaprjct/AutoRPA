# Backend Setup Guide

## Prerequisites

### 1. Install Python 3.12

Download and install Python 3.12 from [python.org](https://www.python.org/downloads/)

Verify installation:
```bash
python --version
# Should output: Python 3.12.x
```

### 2. Install Poetry

Poetry is the dependency management tool for this project.

**Windows (PowerShell):**
```powershell
(Invoke-WebRequest -Uri https://install.python-poetry.org -UseBasicParsing).Content | python -
```

**Linux/macOS:**
```bash
curl -sSL https://install.python-poetry.org | python3 -
```

**Add Poetry to PATH:**

Windows: Add `%APPDATA%\Python\Scripts` to your PATH environment variable

Linux/macOS: Add `$HOME/.local/bin` to your PATH

Verify installation:
```bash
poetry --version
```

### 3. Install PostgreSQL

Download and install PostgreSQL from [postgresql.org](https://www.postgresql.org/download/)

Create database:
```sql
CREATE DATABASE autorpa_db;
CREATE USER autorpa WITH PASSWORD 'autorpa';
GRANT ALL PRIVILEGES ON DATABASE autorpa_db TO autorpa;
```

### 4. Install Redis

**Windows:** Download from [redis.io](https://redis.io/download) or use WSL

**Linux:**
```bash
sudo apt-get install redis-server
```

**macOS:**
```bash
brew install redis
```

## Installation Steps

### 1. Navigate to backend directory
```bash
cd backend
```

### 2. Install dependencies with Poetry
```bash
poetry install
```

This will:
- Create a virtual environment
- Install all dependencies from pyproject.toml
- Setup development tools (pytest, black, ruff)

### 3. Activate virtual environment
```bash
poetry shell
```

### 4. Install Playwright browsers
```bash
playwright install chromium
```

### 5. Setup environment variables
```bash
cp .env.example .env
```

Edit `.env` file with your configuration:
- Update `DATABASE_URL` with your PostgreSQL credentials
- Update `REDIS_URL` with your Redis connection
- Set a secure `JWT_SECRET`
- Add your `ANTHROPIC_API_KEY` for AI features

### 6. Initialize database (after Alembic setup in next tasks)
```bash
# Option 1: Using Makefile (recommended)
make db-init

# Option 2: Using PowerShell script (Windows)
.\scripts\init_db.ps1

# Option 3: Using Python script
poetry run python scripts/init_db.py

# Option 4: Manual steps
poetry run alembic upgrade head
poetry run python scripts/seed_data.py
```

This will:
- Run all database migrations to create tables
- Seed the database with a default tenant and admin user
- Display the default credentials

**Default credentials:**
- Email: `admin@autorpa.local`
- Password: `admin123`
- Tenant: `Default Organization`

⚠️ **IMPORTANT**: Change the default password after first login!

## Running the Application

### Development Server
```bash
poetry run uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

Or with Poetry shell activated:
```bash
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- API: http://localhost:8000
- Swagger Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Development Commands

### Run tests
```bash
poetry run pytest
```

### Run tests with coverage
```bash
poetry run pytest --cov=src --cov-report=html
```

### Format code
```bash
poetry run black src tests
```

### Lint code
```bash
poetry run ruff check src tests
```

### Type checking
```bash
poetry run mypy src
```

## Troubleshooting

### Poetry not found
Make sure Poetry is in your PATH. Restart your terminal after installation.

### Python version mismatch
Ensure Python 3.12 is installed and set as default:
```bash
poetry env use python3.12
```

### Database connection error
- Verify PostgreSQL is running
- Check DATABASE_URL in .env file
- Ensure database and user exist

### Redis connection error
- Verify Redis is running
- Check REDIS_URL in .env file

## Next Steps

After completing this setup:
1. Continue with task 1.3 (Frontend setup)
2. Then proceed to task 2.1 (Database setup with Alembic)
3. Follow the implementation plan in tasks.md
