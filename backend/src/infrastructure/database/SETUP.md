# Database Setup Guide

This guide walks you through setting up PostgreSQL with SQLAlchemy and Alembic for the AutoRPA Studio backend.

## Prerequisites

1. **Python 3.12** installed
2. **Poetry** package manager installed
3. **PostgreSQL 14+** installed and running
4. **Redis** installed and running (for queue management)

## Installation Steps

### 1. Install Poetry (if not already installed)

**Windows (PowerShell):**
```powershell
(Invoke-WebRequest -Uri https://install.python-poetry.org -UseBasicParsing).Content | python -
```

**Linux/macOS:**
```bash
curl -sSL https://install.python-poetry.org | python3 -
```

Add Poetry to PATH:
- Windows: `%APPDATA%\Python\Scripts`
- Linux/macOS: `$HOME/.local/bin`

### 2. Install Dependencies

```bash
cd backend
poetry install
```

This will install:
- SQLAlchemy 2.0.36
- Alembic 1.14.0
- asyncpg 0.30.0
- All other project dependencies

### 3. Setup PostgreSQL Database

**Create Database:**
```sql
-- Connect to PostgreSQL
psql -U postgres

-- Create database
CREATE DATABASE autorpa_studio;

-- Create user (optional)
CREATE USER autorpa WITH PASSWORD 'autorpa_password';
GRANT ALL PRIVILEGES ON DATABASE autorpa_studio TO autorpa;
```

**Or using command line:**
```bash
createdb -U postgres autorpa_studio
```

### 4. Configure Environment Variables

Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```

Edit `.env` and update the database URL:
```env
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/autorpa_studio
```

**Format:** `postgresql+asyncpg://user:password@host:port/database`

### 5. Verify Database Connection

Test the database connection:
```bash
poetry run python -c "from src.infrastructure.database import engine; import asyncio; asyncio.run(engine.connect())"
```

If successful, you should see no errors.

### 6. Initialize Alembic (First Time Only)

The Alembic configuration is already set up. To verify:
```bash
poetry run alembic current
```

You should see: `(head)` (no migrations yet)

### 7. Create Initial Migration

Once you have models defined, create the initial migration:
```bash
poetry run alembic revision --autogenerate -m "initial migration"
```

### 8. Apply Migrations

```bash
poetry run alembic upgrade head
```

## Verification

### Test Database Connection

Run the database tests:
```bash
poetry run pytest tests/infrastructure/test_database.py -v
```

### Check Alembic Status

```bash
# View current migration version
poetry run alembic current

# View migration history
poetry run alembic history

# View pending migrations
poetry run alembic history --verbose
```

## Common Issues

### Issue: "ModuleNotFoundError: No module named 'asyncpg'"

**Solution:** Install dependencies with Poetry:
```bash
poetry install
```

### Issue: "could not connect to server"

**Solution:** Ensure PostgreSQL is running:
```bash
# Windows
pg_ctl status

# Linux/macOS
sudo systemctl status postgresql
# or
pg_isready
```

### Issue: "database does not exist"

**Solution:** Create the database:
```bash
createdb -U postgres autorpa_studio
```

### Issue: "password authentication failed"

**Solution:** Check your DATABASE_URL credentials in `.env`

### Issue: Alembic can't find models for autogenerate

**Solution:** Import all models in `alembic/env.py`:
```python
# Add these imports after the Base import
from features.auth.infrastructure.models import User, Tenant
from features.workflows.infrastructure.models import Workflow
# ... etc
```

## Next Steps

After completing the database setup:

1. **Define Models**: Create SQLAlchemy models in feature modules
2. **Create Migrations**: Use `alembic revision --autogenerate`
3. **Apply Migrations**: Use `alembic upgrade head`
4. **Implement Repositories**: Create repository implementations
5. **Test**: Write and run tests for database operations

## Database Architecture

```
backend/
├── alembic/                    # Alembic migrations
│   ├── versions/               # Migration files
│   ├── env.py                  # Alembic environment config
│   └── script.py.mako          # Migration template
├── alembic.ini                 # Alembic configuration
└── src/
    └── infrastructure/
        └── database/
            ├── __init__.py     # Public API
            ├── base.py         # SQLAlchemy Base
            ├── connection.py   # Engine & session factory
            └── README.md       # Documentation
```

## Migration Workflow

1. **Modify Models**: Update SQLAlchemy models
2. **Generate Migration**: `alembic revision --autogenerate -m "description"`
3. **Review Migration**: Check the generated file in `alembic/versions/`
4. **Test Migration**: Apply in development first
5. **Apply Migration**: `alembic upgrade head`
6. **Commit**: Add migration file to version control

## Best Practices

✅ **DO:**
- Use Alembic for all schema changes
- Review auto-generated migrations before applying
- Test migrations in development first
- Backup database before production migrations
- Use async/await for all database operations
- Filter by tenant_id for multi-tenancy

❌ **DON'T:**
- Modify applied migrations
- Skip migration review
- Use `init_db()` in production
- Forget to import models in `alembic/env.py`
- Commit `.env` file to version control

## Resources

- [SQLAlchemy 2.0 Documentation](https://docs.sqlalchemy.org/en/20/)
- [Alembic Tutorial](https://alembic.sqlalchemy.org/en/latest/tutorial.html)
- [asyncpg Documentation](https://magicstack.github.io/asyncpg/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
