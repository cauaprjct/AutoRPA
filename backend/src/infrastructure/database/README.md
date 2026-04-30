# Database Infrastructure Module

This module provides database connectivity and configuration for the AutoRPA Studio backend using SQLAlchemy 2.0 with async support.

## Components

### `base.py`
- Contains the SQLAlchemy `DeclarativeBase` class
- All database models should inherit from `Base`

### `connection.py`
- Database connection configuration
- Async engine creation with asyncpg driver
- Session factory for dependency injection
- Database initialization and cleanup utilities

## Configuration

Database configuration is managed through environment variables:

```env
DATABASE_URL=postgresql+asyncpg://user:password@host:port/database
ECHO_SQL=false
POOL_SIZE=5
MAX_OVERFLOW=10
POOL_PRE_PING=true
POOL_RECYCLE=3600
```

## Usage

### In FastAPI Endpoints

```python
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from infrastructure.database import get_db

router = APIRouter()

@router.get("/users")
async def get_users(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User))
    return result.scalars().all()
```

### Creating Models

```python
from infrastructure.database.base import Base
from sqlalchemy import Column, String, Integer
from sqlalchemy.dialects.postgresql import UUID
import uuid

class User(Base):
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False)
    full_name = Column(String(255), nullable=False)
```

### Database Initialization

For development and testing:

```python
from infrastructure.database import init_db, close_db

# Initialize database (creates all tables)
await init_db()

# Close database connections
await close_db()
```

**Note:** In production, use Alembic migrations instead of `init_db()`.

## Alembic Migrations

### Create Migration

```bash
# Auto-generate from model changes
cd backend
alembic revision --autogenerate -m "add users table"

# Create empty migration
alembic revision -m "custom migration"
```

### Apply Migrations

```bash
# Upgrade to latest
alembic upgrade head

# Downgrade one version
alembic downgrade -1
```

### View Status

```bash
# Current version
alembic current

# Migration history
alembic history
```

## Connection Pool

The async engine is configured with:
- **Pool Size**: 5 connections (configurable)
- **Max Overflow**: 10 additional connections (configurable)
- **Pool Pre-Ping**: Enabled (tests connections before use)
- **Pool Recycle**: 3600 seconds (1 hour)
- **NullPool**: Used for test databases to avoid connection issues

## Best Practices

1. **Always use async/await** with database operations
2. **Use dependency injection** (`Depends(get_db)`) in FastAPI endpoints
3. **Let the session manager handle commits/rollbacks** - don't call them manually
4. **Use Alembic migrations** for schema changes in production
5. **Import all models in `alembic/env.py`** for autogenerate to work
6. **Test migrations** in development before applying to production
7. **Backup database** before running migrations in production

## Multi-Tenancy

All queries should filter by `tenant_id` to ensure data isolation:

```python
# Good - filters by tenant
result = await db.execute(
    select(Workflow).where(Workflow.tenant_id == current_user.tenant_id)
)

# Bad - no tenant filtering (security risk!)
result = await db.execute(select(Workflow))
```

Consider creating a base repository class that automatically applies tenant filtering.

## Testing

The module includes tests in `tests/infrastructure/test_database.py`:

```bash
# Run database tests
pytest tests/infrastructure/test_database.py -v

# Run with coverage
pytest tests/infrastructure/test_database.py --cov=src/infrastructure/database
```

## Troubleshooting

### Connection Issues

1. Verify PostgreSQL is running: `pg_isready`
2. Check DATABASE_URL format: `postgresql+asyncpg://user:pass@host:port/db`
3. Ensure asyncpg is installed: `poetry show asyncpg`
4. Check firewall/network connectivity

### Migration Issues

1. Ensure all models are imported in `alembic/env.py`
2. Check Alembic can connect: `alembic current`
3. Review migration file before applying
4. Use `alembic history` to see migration chain

### Pool Exhaustion

If you see "pool exhausted" errors:
1. Increase `POOL_SIZE` and `MAX_OVERFLOW`
2. Check for connection leaks (unclosed sessions)
3. Verify `get_db()` is used correctly with dependency injection
4. Consider using `NullPool` for testing

## References

- [SQLAlchemy 2.0 Documentation](https://docs.sqlalchemy.org/en/20/)
- [Alembic Documentation](https://alembic.sqlalchemy.org/)
- [asyncpg Documentation](https://magicstack.github.io/asyncpg/)
- [FastAPI with Databases](https://fastapi.tiangolo.com/tutorial/sql-databases/)
