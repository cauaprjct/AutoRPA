# Database Infrastructure Architecture

## Overview

The database infrastructure follows Clean Architecture principles with clear separation of concerns and dependency injection.

## Architecture Diagram

```mermaid
graph TB
    subgraph "Presentation Layer"
        API[FastAPI Endpoints]
    end
    
    subgraph "Application Layer"
        UC[Use Cases]
        REPO_INT[Repository Interfaces]
    end
    
    subgraph "Infrastructure Layer - Database"
        DI[Dependency Injection<br/>get_db]
        SESSION[Session Factory<br/>async_session_maker]
        ENGINE[Async Engine<br/>asyncpg]
        BASE[Declarative Base]
        REPO_IMPL[Repository Implementations]
    end
    
    subgraph "Database"
        PG[(PostgreSQL)]
    end
    
    subgraph "Migration Management"
        ALEMBIC[Alembic]
        MIGRATIONS[Migration Files]
    end
    
    API -->|Depends| DI
    DI -->|yields| SESSION
    SESSION -->|creates| ENGINE
    ENGINE -->|connects| PG
    
    UC -->|uses| REPO_INT
    REPO_IMPL -->|implements| REPO_INT
    REPO_IMPL -->|uses| SESSION
    
    BASE -->|defines| REPO_IMPL
    ALEMBIC -->|manages| MIGRATIONS
    MIGRATIONS -->|modifies| PG
    BASE -->|metadata| ALEMBIC
```

## Component Responsibilities

### 1. Declarative Base (`base.py`)

```python
class Base(DeclarativeBase):
    """Base class for all SQLAlchemy models"""
    pass
```

**Responsibilities:**
- Provides base class for all models
- Manages metadata registry
- Enables Alembic autogenerate

### 2. Database Settings (`connection.py`)

```python
class DatabaseSettings(BaseSettings):
    database_url: str
    echo_sql: bool
    pool_size: int
    max_overflow: int
    pool_pre_ping: bool
    pool_recycle: int
```

**Responsibilities:**
- Load configuration from environment
- Validate settings with Pydantic
- Provide type-safe configuration

### 3. Async Engine (`connection.py`)

```python
engine: AsyncEngine = create_async_engine(
    settings.database_url,
    echo=settings.echo_sql,
    pool_size=settings.pool_size,
    max_overflow=settings.max_overflow,
    pool_pre_ping=settings.pool_pre_ping,
    pool_recycle=settings.pool_recycle,
)
```

**Responsibilities:**
- Manage database connections
- Handle connection pooling
- Execute SQL statements
- Support async operations

### 4. Session Factory (`connection.py`)

```python
async_session_maker = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)
```

**Responsibilities:**
- Create database sessions
- Configure session behavior
- Support async context managers

### 5. Dependency Injection (`connection.py`)

```python
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
```

**Responsibilities:**
- Provide sessions to FastAPI endpoints
- Automatic commit on success
- Automatic rollback on error
- Ensure session cleanup

## Data Flow

### Request Flow

```mermaid
sequenceDiagram
    participant Client
    participant FastAPI
    participant get_db
    participant Session
    participant Engine
    participant PostgreSQL
    
    Client->>FastAPI: HTTP Request
    FastAPI->>get_db: Request session
    get_db->>Session: Create session
    Session->>Engine: Get connection
    Engine->>PostgreSQL: Connect
    PostgreSQL-->>Engine: Connection
    Engine-->>Session: Connection ready
    Session-->>get_db: Session ready
    get_db-->>FastAPI: Yield session
    
    FastAPI->>Session: Execute query
    Session->>PostgreSQL: SQL query
    PostgreSQL-->>Session: Results
    Session-->>FastAPI: Results
    
    FastAPI->>get_db: Request complete
    get_db->>Session: Commit
    Session->>PostgreSQL: COMMIT
    get_db->>Session: Close
    Session->>Engine: Return connection
    get_db-->>FastAPI: Done
    FastAPI-->>Client: HTTP Response
```

### Error Flow

```mermaid
sequenceDiagram
    participant FastAPI
    participant get_db
    participant Session
    participant PostgreSQL
    
    FastAPI->>get_db: Request session
    get_db->>Session: Create session
    get_db-->>FastAPI: Yield session
    
    FastAPI->>Session: Execute query
    Session->>PostgreSQL: SQL query
    Note over Session: Error occurs
    Session-->>FastAPI: Exception
    
    FastAPI->>get_db: Exception raised
    get_db->>Session: Rollback
    Session->>PostgreSQL: ROLLBACK
    get_db->>Session: Close
    get_db-->>FastAPI: Re-raise exception
    FastAPI-->>Client: Error response
```

## Connection Pool Architecture

```mermaid
graph LR
    subgraph "Application"
        R1[Request 1]
        R2[Request 2]
        R3[Request 3]
        R4[Request N]
    end
    
    subgraph "Connection Pool"
        C1[Connection 1]
        C2[Connection 2]
        C3[Connection 3]
        C4[Connection 4]
        C5[Connection 5]
        O1[Overflow 1]
        O2[Overflow N]
    end
    
    subgraph "PostgreSQL"
        DB[(Database)]
    end
    
    R1 -.->|checkout| C1
    R2 -.->|checkout| C2
    R3 -.->|checkout| C3
    R4 -.->|checkout| O1
    
    C1 -->|connected| DB
    C2 -->|connected| DB
    C3 -->|connected| DB
    C4 -->|idle| DB
    C5 -->|idle| DB
    O1 -->|connected| DB
    O2 -->|available| DB
    
    style C1 fill:#90EE90
    style C2 fill:#90EE90
    style C3 fill:#90EE90
    style C4 fill:#FFD700
    style C5 fill:#FFD700
    style O1 fill:#FFA500
    style O2 fill:#FFA500
```

**Pool Configuration:**
- **Pool Size**: 5 permanent connections
- **Max Overflow**: 10 additional connections
- **Pre-Ping**: Test connections before use
- **Recycle**: Recycle connections after 1 hour

## Alembic Migration Flow

```mermaid
graph TB
    subgraph "Development"
        MODEL[Define/Modify Models]
        AUTO[alembic revision<br/>--autogenerate]
        REVIEW[Review Migration]
        TEST[Test Migration]
    end
    
    subgraph "Migration File"
        UP[upgrade function]
        DOWN[downgrade function]
    end
    
    subgraph "Database"
        APPLY[alembic upgrade head]
        SCHEMA[Database Schema]
        VERSION[alembic_version table]
    end
    
    MODEL --> AUTO
    AUTO --> UP
    AUTO --> DOWN
    UP --> REVIEW
    DOWN --> REVIEW
    REVIEW --> TEST
    TEST --> APPLY
    APPLY --> SCHEMA
    APPLY --> VERSION
    
    VERSION -.->|tracks| UP
```

## Multi-Tenancy Architecture

```mermaid
graph TB
    subgraph "Request Context"
        JWT[JWT Token]
        USER[Current User]
        TENANT[Tenant ID]
    end
    
    subgraph "Repository Layer"
        REPO[Repository]
        FILTER[Tenant Filter]
    end
    
    subgraph "Database"
        QUERY[SQL Query]
        DATA[(Tenant Data)]
    end
    
    JWT --> USER
    USER --> TENANT
    TENANT --> REPO
    REPO --> FILTER
    FILTER --> QUERY
    QUERY --> DATA
    
    style FILTER fill:#FF6B6B
    style TENANT fill:#4ECDC4
```

**Tenant Isolation:**
```python
# Every query must filter by tenant_id
result = await db.execute(
    select(Workflow)
    .where(Workflow.tenant_id == current_user.tenant_id)
)
```

## Session Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created: async_session_maker()
    Created --> Active: yield session
    Active --> Executing: execute query
    Executing --> Active: query complete
    Active --> Committing: success
    Active --> RollingBack: error
    Committing --> Closed: commit complete
    RollingBack --> Closed: rollback complete
    Closed --> [*]: session.close()
```

## Best Practices

### ✅ DO

```python
# Use dependency injection
@router.get("/users")
async def get_users(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User))
    return result.scalars().all()

# Filter by tenant
result = await db.execute(
    select(Workflow).where(Workflow.tenant_id == tenant_id)
)

# Use async/await
async with async_session_maker() as session:
    result = await session.execute(select(User))
```

### ❌ DON'T

```python
# Don't create sessions manually
session = AsyncSession(engine)  # Bad!

# Don't forget tenant filtering
result = await db.execute(select(Workflow))  # Security risk!

# Don't use sync operations
result = session.execute(select(User))  # Missing await!

# Don't commit/rollback manually in endpoints
await db.commit()  # Let get_db handle this!
```

## Performance Considerations

### Connection Pool Sizing

```
Optimal Pool Size = (Core Count × 2) + Effective Spindle Count

For typical web server:
- 4 CPU cores
- SSD storage (spindle = 0)
- Pool Size = (4 × 2) + 0 = 8

Recommended: 5-10 connections per instance
```

### Query Optimization

```python
# Good - Eager loading
result = await db.execute(
    select(User)
    .options(selectinload(User.workflows))
    .where(User.tenant_id == tenant_id)
)

# Bad - N+1 queries
users = await db.execute(select(User))
for user in users:
    workflows = await db.execute(
        select(Workflow).where(Workflow.user_id == user.id)
    )
```

## Security Considerations

### SQL Injection Prevention

```python
# Good - Parameterized queries
result = await db.execute(
    select(User).where(User.email == email)
)

# Bad - String concatenation
query = f"SELECT * FROM users WHERE email = '{email}'"  # Vulnerable!
```

### Tenant Isolation

```python
# Good - Always filter by tenant
result = await db.execute(
    select(Workflow)
    .where(Workflow.tenant_id == current_user.tenant_id)
)

# Bad - No tenant filtering
result = await db.execute(select(Workflow))  # Data leak!
```

## Monitoring and Debugging

### Enable SQL Logging

```env
ECHO_SQL=true
```

### Connection Pool Stats

```python
# Check pool status
print(f"Pool size: {engine.pool.size()}")
print(f"Checked out: {engine.pool.checkedout()}")
print(f"Overflow: {engine.pool.overflow()}")
```

### Query Performance

```python
import time

start = time.time()
result = await db.execute(select(User))
duration = time.time() - start
print(f"Query took {duration:.3f}s")
```

## References

- [SQLAlchemy 2.0 Architecture](https://docs.sqlalchemy.org/en/20/core/engines.html)
- [Connection Pooling](https://docs.sqlalchemy.org/en/20/core/pooling.html)
- [Async Sessions](https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html)
- [Alembic Operations](https://alembic.sqlalchemy.org/en/latest/ops.html)
