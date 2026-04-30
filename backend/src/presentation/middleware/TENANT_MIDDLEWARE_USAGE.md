# Tenant Context Middleware - Usage Guide

## Overview

The Tenant Context Middleware automatically extracts `tenant_id` from JWT tokens and injects it into the request context, ensuring multi-tenant data isolation throughout the application.

## How It Works

1. **Middleware Registration**: The middleware is registered in `main.py` and runs on every request
2. **Token Extraction**: Extracts JWT token from `Authorization: Bearer <token>` header
3. **Tenant ID Injection**: Decodes token and stores `tenant_id` in `request.state.tenant_id`
4. **Automatic Filtering**: All database queries can now filter by `tenant_id` automatically

## Basic Usage

### 1. Using `get_tenant_id_from_request` (Optional Tenant Context)

For endpoints that work with or without authentication:

```python
from fastapi import APIRouter, Request
from src.presentation.middleware import get_tenant_id_from_request

router = APIRouter()

@router.get("/workflows")
async def list_workflows(request: Request):
    tenant_id = get_tenant_id_from_request(request)
    
    if tenant_id:
        # User is authenticated - filter by tenant
        workflows = await workflow_repo.list_by_tenant(tenant_id)
    else:
        # Public endpoint - return public workflows
        workflows = await workflow_repo.list_public()
    
    return workflows
```

### 2. Using `require_tenant_context` (Required Tenant Context)

For protected endpoints that require authentication:

```python
from fastapi import APIRouter, Depends
from uuid import UUID
from src.presentation.middleware import require_tenant_context

router = APIRouter()

@router.get("/workflows")
async def list_workflows(
    tenant_id: UUID = Depends(require_tenant_context)
):
    # tenant_id is guaranteed to be available here
    workflows = await workflow_repo.list_by_tenant(tenant_id)
    return workflows
```

### 3. Combining with Authentication

Best practice: Use with `get_current_user` for full authentication + tenant context:

```python
from fastapi import APIRouter, Depends
from src.presentation.middleware import get_current_user, CurrentUser

router = APIRouter()

@router.get("/workflows")
async def list_workflows(
    current_user: CurrentUser = Depends(get_current_user)
):
    # current_user.tenant_id is automatically available
    workflows = await workflow_repo.list_by_tenant(current_user.tenant_id)
    return workflows
```

### 4. Using `TenantAwareSession` (Advanced)

For complex queries with automatic tenant filtering:

```python
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from src.infrastructure.database.connection import get_db
from src.presentation.middleware import TenantAwareSession, require_tenant_context

async def get_tenant_session(
    db: AsyncSession = Depends(get_db),
    tenant_id: UUID = Depends(require_tenant_context)
) -> TenantAwareSession:
    return TenantAwareSession(db, tenant_id)

router = APIRouter()

@router.get("/workflows")
async def list_workflows(
    tenant_session: TenantAwareSession = Depends(get_tenant_session)
):
    # All queries through tenant_session have access to tenant_id
    workflows = await workflow_repo.list_by_tenant(tenant_session.tenant_id)
    return workflows
```

### 5. Using `create_tenant_filter` (SQLAlchemy Queries)

For direct SQLAlchemy queries with tenant filtering:

```python
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from src.infrastructure.database.connection import get_db
from src.infrastructure.database.models import Workflow
from src.presentation.middleware import require_tenant_context, create_tenant_filter

router = APIRouter()

@router.get("/workflows")
async def list_workflows(
    db: AsyncSession = Depends(get_db),
    tenant_id: UUID = Depends(require_tenant_context)
):
    # Create tenant filter for the model
    tenant_filter = create_tenant_filter(Workflow, tenant_id)
    
    # Use in SQLAlchemy query
    stmt = select(Workflow).where(tenant_filter).order_by(Workflow.created_at.desc())
    result = await db.execute(stmt)
    workflows = result.scalars().all()
    
    return workflows
```

## Repository Pattern with Tenant Filtering

### Example: Workflow Repository

```python
from typing import List, Optional
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from src.infrastructure.database.models import Workflow

class WorkflowRepository:
    def __init__(self, session: AsyncSession):
        self._session = session
    
    async def list_by_tenant(
        self,
        tenant_id: UUID,
        skip: int = 0,
        limit: int = 100
    ) -> List[Workflow]:
        """
        List workflows for a specific tenant.
        
        CRITICAL: Always filter by tenant_id for data isolation.
        """
        stmt = (
            select(Workflow)
            .where(Workflow.tenant_id == tenant_id)  # CRITICAL: Multi-tenant filter
            .order_by(Workflow.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        
        result = await self._session.execute(stmt)
        return result.scalars().all()
    
    async def get_by_id(
        self,
        workflow_id: UUID,
        tenant_id: UUID
    ) -> Optional[Workflow]:
        """
        Get workflow by ID within a specific tenant.
        
        CRITICAL: Filter by both workflow_id AND tenant_id.
        """
        stmt = select(Workflow).where(
            Workflow.id == workflow_id,
            Workflow.tenant_id == tenant_id  # CRITICAL: Multi-tenant filter
        )
        
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()
```

## Security Best Practices

### ✅ DO

1. **Always filter by tenant_id in repository methods**
   ```python
   async def get_by_id(self, workflow_id: UUID, tenant_id: UUID):
       stmt = select(Workflow).where(
           Workflow.id == workflow_id,
           Workflow.tenant_id == tenant_id  # CRITICAL
       )
   ```

2. **Use `get_current_user` for authentication + tenant context**
   ```python
   @router.get("/workflows")
   async def list_workflows(current_user: CurrentUser = Depends(get_current_user)):
       workflows = await repo.list_by_tenant(current_user.tenant_id)
   ```

3. **Validate tenant_id in create/update operations**
   ```python
   async def create_workflow(workflow: Workflow, user: User):
       # Ensure workflow belongs to user's tenant
       workflow.tenant_id = user.tenant_id
       return await repo.create(workflow)
   ```

### ❌ DON'T

1. **Don't query without tenant_id filtering**
   ```python
   # BAD: No tenant filtering - data leak!
   stmt = select(Workflow).where(Workflow.id == workflow_id)
   ```

2. **Don't trust tenant_id from request body**
   ```python
   # BAD: User could specify another tenant's ID
   @router.post("/workflows")
   async def create_workflow(data: CreateWorkflowRequest):
       workflow.tenant_id = data.tenant_id  # DANGEROUS!
   ```

3. **Don't skip tenant validation in updates**
   ```python
   # BAD: Could update another tenant's workflow
   async def update_workflow(workflow_id: UUID, data: UpdateData):
       workflow = await repo.get_by_id(workflow_id)  # Missing tenant_id check!
   ```

## Testing

### Example Test with Tenant Context

```python
import pytest
from uuid import uuid4
from fastapi.testclient import TestClient

def test_tenant_isolation(client: TestClient, jwt_service):
    # Create two tenants
    tenant_1 = uuid4()
    tenant_2 = uuid4()
    
    # Create tokens for each tenant
    token_1 = jwt_service.create_access_token(
        user_id=uuid4(),
        tenant_id=tenant_1,
        role="developer"
    )
    
    token_2 = jwt_service.create_access_token(
        user_id=uuid4(),
        tenant_id=tenant_2,
        role="developer"
    )
    
    # Create workflow for tenant 1
    response = client.post(
        "/workflows",
        json={"name": "Tenant 1 Workflow"},
        headers={"Authorization": f"Bearer {token_1}"}
    )
    workflow_id = response.json()["id"]
    
    # Verify tenant 2 cannot access tenant 1's workflow
    response = client.get(
        f"/workflows/{workflow_id}",
        headers={"Authorization": f"Bearer {token_2}"}
    )
    assert response.status_code == 404  # Not found (due to tenant filtering)
```

## Troubleshooting

### Issue: `tenant_id` is None in request state

**Cause**: No valid JWT token in Authorization header

**Solution**: Ensure the request includes a valid Bearer token:
```python
headers = {"Authorization": f"Bearer {token}"}
```

### Issue: 401 Unauthorized with "Tenant context not available"

**Cause**: Using `require_tenant_context` without authentication

**Solution**: Either:
1. Use `get_current_user` which includes authentication
2. Or ensure the endpoint has a valid JWT token

### Issue: Data leak between tenants

**Cause**: Missing tenant_id filter in database queries

**Solution**: Always include tenant_id in WHERE clauses:
```python
stmt = select(Model).where(
    Model.id == id,
    Model.tenant_id == tenant_id  # CRITICAL
)
```

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                         Request                              │
│                 Authorization: Bearer <JWT>                  │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│              TenantContextMiddleware                         │
│  1. Extract JWT token from Authorization header             │
│  2. Decode token (unsafe, no verification)                   │
│  3. Extract tenant_id from token payload                     │
│  4. Store in request.state.tenant_id                         │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                   Route Handler                              │
│  - Access tenant_id via get_tenant_id_from_request()         │
│  - Or use require_tenant_context() dependency                │
│  - Or use get_current_user() (includes tenant_id)            │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                  Repository Layer                            │
│  - Filter all queries by tenant_id                           │
│  - Ensure data isolation between tenants                     │
└─────────────────────────────────────────────────────────────┘
```

## Related Files

- **Middleware Implementation**: `src/presentation/middleware/tenant_middleware.py`
- **Auth Middleware**: `src/presentation/middleware/auth_middleware.py`
- **JWT Service**: `src/features/auth/infrastructure/services/jwt_service.py`
- **Tests**: `tests/presentation/middleware/test_tenant_middleware.py`

## Requirements

This middleware implements **Requirement 1.7**: Multi-tenant data isolation

> "WHEN un User faz requisição, THE Backend_API SHALL filtrar dados apenas do Tenant do User"
