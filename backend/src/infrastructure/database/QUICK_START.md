# Database Quick Start

## 🚀 Quick Setup (5 minutes)

### 1. Install Dependencies
```bash
cd backend
poetry install
```

### 2. Configure Database
```bash
# Copy environment file
cp .env.example .env

# Edit .env and set:
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/autorpa_studio
```

### 3. Create Database
```bash
createdb -U postgres autorpa_studio
```

### 4. Verify Connection
```bash
poetry run python -c "from src.infrastructure.database import engine; print('✓ Database connected')"
```

## 📝 Common Commands

### Alembic Migrations

```bash
# Create migration
poetry run alembic revision --autogenerate -m "add users table"

# Apply migrations
poetry run alembic upgrade head

# Rollback one migration
poetry run alembic downgrade -1

# Check current version
poetry run alembic current

# View history
poetry run alembic history
```

### Testing

```bash
# Run database tests
poetry run pytest tests/infrastructure/test_database.py -v

# With coverage
poetry run pytest tests/infrastructure/test_database.py --cov
```

## 💡 Usage Examples

### In FastAPI Endpoint

```python
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from infrastructure.database import get_db

router = APIRouter()

@router.get("/users")
async def get_users(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User))
    return result.scalars().all()
```

### Creating a Model

```python
from infrastructure.database.base import Base
from sqlalchemy import Column, String
from sqlalchemy.dialects.postgresql import UUID
import uuid

class User(Base):
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False)
```

### Repository Pattern

```python
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

class UserRepository:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_by_id(self, user_id: UUID) -> User | None:
        result = await self.db.execute(
            select(User).where(User.id == user_id)
        )
        return result.scalar_one_or_none()
    
    async def create(self, user: User) -> User:
        self.db.add(user)
        await self.db.flush()
        await self.db.refresh(user)
        return user
```

## 🔧 Troubleshooting

| Issue | Solution |
|-------|----------|
| `ModuleNotFoundError: asyncpg` | Run `poetry install` |
| `could not connect to server` | Start PostgreSQL: `pg_ctl start` |
| `database does not exist` | Create it: `createdb autorpa_studio` |
| `password authentication failed` | Check DATABASE_URL in `.env` |
| Alembic can't find models | Import models in `alembic/env.py` |

## 📚 More Information

- Full documentation: `README.md`
- Setup guide: `SETUP.md`
- Alembic guide: `../../alembic/README`
