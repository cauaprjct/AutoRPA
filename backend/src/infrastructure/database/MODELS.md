# Database Models Documentation

## Overview

This document describes the database models for the AutoRPA Studio multi-tenant architecture. The models are implemented using SQLAlchemy 2.0 with async support and follow Clean Architecture principles.

## Models

### Tenant Model

The `Tenant` model represents an organization using the platform. All data in the system is isolated by `tenant_id` to ensure data security and privacy.

**Table Name:** `tenants`

**Columns:**
- `id` (UUID, Primary Key): Unique identifier for the tenant
- `name` (String(255), Not Null): Display name of the organization
- `slug` (String(100), Unique, Not Null): URL-friendly identifier
- `is_active` (Boolean, Default: True): Whether the tenant is active
- `settings` (JSONB, Default: {}): Tenant-specific configuration settings
- `max_concurrent_executions` (Integer, Default: 10): Maximum number of concurrent workflow executions allowed
- `created_at` (DateTime with timezone, Default: now()): Timestamp when tenant was created
- `updated_at` (DateTime with timezone, Default: now()): Timestamp when tenant was last updated

**Relationships:**
- `users`: One-to-many relationship with User model (cascade delete)

**Indexes:**
- Unique index on `slug` for fast lookups

**Example:**
```python
from infrastructure.database.models import Tenant

tenant = Tenant(
    name="Acme Corporation",
    slug="acme-corp",
    is_active=True,
    settings={"theme": "dark", "language": "en"},
    max_concurrent_executions=20
)
```

### User Model

The `User` model represents individual users within a tenant. Each user has a specific role that determines their permissions (RBAC).

**Table Name:** `users`

**Columns:**
- `id` (UUID, Primary Key): Unique identifier for the user
- `tenant_id` (UUID, Foreign Key, Not Null): Reference to the tenant this user belongs to
- `email` (String(255), Unique, Not Null): User's email address (used for login)
- `hashed_password` (String(255), Not Null): Bcrypt-hashed password
- `full_name` (String(255), Not Null): User's full name
- `role` (String(50), Not Null, Default: 'viewer'): User's role (admin, developer, viewer)
- `is_active` (Boolean, Default: True): Whether the user account is active
- `created_at` (DateTime with timezone, Default: now()): Timestamp when user was created
- `last_login` (DateTime with timezone, Nullable): Timestamp of last successful login

**Relationships:**
- `tenant`: Many-to-one relationship with Tenant model

**Indexes:**
- Index on `tenant_id` for efficient tenant-based queries
- Unique index on `email` for fast login lookups

**Constraints:**
- Foreign key constraint on `tenant_id` with CASCADE delete
- Check constraint on `role` to ensure valid values: 'admin', 'developer', 'viewer'

**Roles:**
- **admin**: Full access including user management, tenant settings, and all workflow operations
- **developer**: Can create, edit, execute, and delete workflows; cannot manage users or tenant settings
- **viewer**: Read-only access to workflows and execution history; cannot create or execute workflows

**Example:**
```python
from infrastructure.database.models import User

user = User(
    tenant_id=tenant.id,
    email="john.doe@acme.com",
    hashed_password="$2b$12$...",  # Bcrypt hash
    full_name="John Doe",
    role="developer",
    is_active=True
)
```

## Multi-Tenant Data Isolation

### Critical Security Requirements

1. **All queries MUST filter by tenant_id**: Every database query that retrieves data must include a filter on `tenant_id` to ensure users can only access data from their own organization.

2. **Tenant context in authentication**: The JWT token contains the `tenant_id`, which is used to automatically filter all queries.

3. **Foreign key constraints**: All tables that reference tenant-specific data must have a `tenant_id` column with a foreign key constraint.

### Example Query Patterns

**Correct - Filtered by tenant:**
```python
from sqlalchemy import select
from infrastructure.database.models import User

# Get users for a specific tenant
async def get_tenant_users(db: AsyncSession, tenant_id: UUID):
    result = await db.execute(
        select(User).where(User.tenant_id == tenant_id)
    )
    return result.scalars().all()
```

**Incorrect - Missing tenant filter (SECURITY RISK):**
```python
# ❌ NEVER DO THIS - exposes data from all tenants
async def get_all_users(db: AsyncSession):
    result = await db.execute(select(User))
    return result.scalars().all()
```

## Database Migration

The Alembic migration for these models is located at:
```
backend/alembic/versions/001_create_tenants_and_users_tables.py
```

### Running the Migration

To apply the migration and create the tables:

```bash
# Using Poetry (recommended)
cd backend
poetry run alembic upgrade head

# Or using Python directly
cd backend
python -m alembic upgrade head
```

### Migration Details

The migration creates:
1. `tenants` table with all columns and constraints
2. `users` table with all columns and constraints
3. Foreign key relationship from `users.tenant_id` to `tenants.id` with CASCADE delete
4. Indexes on `tenants.slug`, `users.tenant_id`, and `users.email`
5. Check constraint on `users.role` to enforce valid role values

### Rollback

To rollback the migration:

```bash
cd backend
poetry run alembic downgrade -1
```

## Usage Examples

### Creating a Tenant and User

```python
from sqlalchemy.ext.asyncio import AsyncSession
from infrastructure.database.models import Tenant, User
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

async def create_tenant_with_admin(db: AsyncSession, tenant_name: str, admin_email: str, admin_password: str):
    # Create tenant
    tenant = Tenant(
        name=tenant_name,
        slug=tenant_name.lower().replace(" ", "-"),
        is_active=True,
        max_concurrent_executions=10
    )
    db.add(tenant)
    await db.flush()  # Get tenant.id
    
    # Create admin user
    admin = User(
        tenant_id=tenant.id,
        email=admin_email,
        hashed_password=pwd_context.hash(admin_password),
        full_name="Admin User",
        role="admin",
        is_active=True
    )
    db.add(admin)
    
    await db.commit()
    await db.refresh(tenant)
    await db.refresh(admin)
    
    return tenant, admin
```

### Querying Users by Tenant

```python
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from infrastructure.database.models import User

async def get_active_users_by_tenant(db: AsyncSession, tenant_id: UUID):
    result = await db.execute(
        select(User)
        .where(User.tenant_id == tenant_id)
        .where(User.is_active == True)
        .order_by(User.created_at.desc())
    )
    return result.scalars().all()
```

### Updating User Last Login

```python
from datetime import datetime
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from infrastructure.database.models import User

async def update_last_login(db: AsyncSession, user_id: UUID):
    await db.execute(
        update(User)
        .where(User.id == user_id)
        .values(last_login=datetime.utcnow())
    )
    await db.commit()
```

## Testing

### Unit Tests

Unit tests for the models should verify:
- Model creation with valid data
- Validation of required fields
- Relationship integrity
- Constraint enforcement (e.g., role check constraint)

### Integration Tests

Integration tests should verify:
- Database table creation via migration
- CRUD operations
- Foreign key cascade behavior
- Multi-tenant data isolation
- Index performance

## Related Files

- **Models Definition**: `backend/src/infrastructure/database/models.py`
- **Database Base**: `backend/src/infrastructure/database/base.py`
- **Database Connection**: `backend/src/infrastructure/database/connection.py`
- **Alembic Migration**: `backend/alembic/versions/001_create_tenants_and_users_tables.py`
- **Alembic Environment**: `backend/alembic/env.py`

## Requirements Mapping

This implementation satisfies the following requirements from the spec:

- **Requirement 1.6**: Multi-tenant data isolation - All data is isolated by `tenant_id`
- **Requirement 1.7**: Tenant filtering - Foreign key constraints and indexes ensure efficient tenant-based queries
- **Requirement 17.2**: Clean Architecture structure - Models are in the infrastructure layer, following Clean Architecture principles

## Next Steps

After creating these models, the next steps are:

1. Create domain entities in `backend/src/domain/entities/` (User, Tenant)
2. Create repository interfaces in `backend/src/domain/repositories/`
3. Implement repository adapters in `backend/src/infrastructure/repositories/`
4. Create authentication use cases in `backend/src/application/use_cases/`
5. Implement JWT authentication service
6. Create API endpoints for user registration and login
