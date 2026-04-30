# Base Repository Pattern for Tenant Isolation

## Overview

The `TenantIsolatedRepository` base class provides automatic tenant isolation for all database queries, ensuring multi-tenant data security by design.

## Purpose

**Requirements Addressed:**
- **Req 1.6**: Database SHALL store Tenant data isolated logically by tenant_id
- **Req 1.7**: Backend_API SHALL filter data only for the User's Tenant

## Architecture

### Base Class: `TenantIsolatedRepository[ModelType]`

Located at: `backend/src/infrastructure/database/base_repository.py`

This generic base class provides:

1. **Automatic Tenant Filtering**: All queries automatically filter by `tenant_id`
2. **Tenant Validation**: Validates `tenant_id` is provided in create/update operations
3. **Ownership Verification**: Ensures entities belong to the correct tenant before updates
4. **Common CRUD Operations**: Reusable methods for get, list, and delete with tenant isolation

### Key Methods

#### Protected Helper Methods (for subclasses)

```python
async def _get_by_id_with_tenant(entity_id: UUID, tenant_id: UUID) -> Optional[ModelType]
```
- Gets entity by ID with automatic tenant filtering
- Returns None if entity not found or belongs to different tenant

```python
async def _list_by_tenant(tenant_id: UUID, skip: int, limit: int, order_by) -> list[ModelType]
```
- Lists all entities for a specific tenant
- Supports pagination and custom ordering

```python
async def _delete_by_id_with_tenant(entity_id: UUID, tenant_id: UUID) -> bool
```
- Deletes entity with automatic tenant filtering
- Returns False if entity not found or belongs to different tenant

```python
def _validate_tenant_id(tenant_id: UUID, operation: str) -> None
```
- Validates tenant_id is not None
- Raises ValueError with descriptive message if invalid

```python
async def _verify_tenant_ownership(entity_id: UUID, tenant_id: UUID, entity_name: str) -> ModelType
```
- Verifies entity exists and belongs to specified tenant
- Raises ValueError if not found or tenant mismatch
- Used before update operations

## Usage Example

### 1. Extend the Base Repository

```python
from sqlalchemy.ext.asyncio import AsyncSession
from infrastructure.database.base_repository import TenantIsolatedRepository
from infrastructure.database.models import User as UserModel

class UserRepositoryImpl(UserRepository, TenantIsolatedRepository[UserModel]):
    def __init__(self, session: AsyncSession):
        TenantIsolatedRepository.__init__(self, session, UserModel)
        self._session = session
```

### 2. Use Base Class Methods

```python
async def get_by_id(self, user_id: UUID, tenant_id: UUID) -> Optional[UserEntity]:
    # Use base class method for automatic tenant filtering
    user_model = await self._get_by_id_with_tenant(user_id, tenant_id)
    
    if user_model is None:
        return None
    
    return self._to_entity(user_model)
```

### 3. Validate Tenant ID in Create/Update

```python
async def create(self, user: UserEntity) -> UserEntity:
    # Validate tenant_id is provided (Req 1.6, 1.7)
    self._validate_tenant_id(user.tenant_id, "user creation")
    
    # ... rest of create logic
```

### 4. Verify Ownership Before Updates

```python
async def update(self, user: UserEntity) -> UserEntity:
    # Validate tenant_id
    self._validate_tenant_id(user.tenant_id, "user update")
    
    # Verify user exists and belongs to tenant
    user_model = await self._verify_tenant_ownership(
        user.id,
        user.tenant_id,
        "User"
    )
    
    # ... rest of update logic
```

## Benefits

### 1. **Security by Design**
- Tenant isolation is enforced at the repository layer
- Impossible to accidentally query cross-tenant data
- All queries automatically include tenant_id filter

### 2. **Code Reusability**
- Common CRUD operations implemented once
- Reduces boilerplate code in feature repositories
- Consistent tenant filtering across all repositories

### 3. **Maintainability**
- Centralized tenant isolation logic
- Easy to audit and verify security
- Changes to tenant filtering logic apply everywhere

### 4. **Type Safety**
- Generic type parameter ensures type safety
- IDE autocomplete works correctly
- Compile-time type checking

## Implementation Checklist

When creating a new repository that needs tenant isolation:

- [ ] Extend `TenantIsolatedRepository[YourModel]`
- [ ] Call `TenantIsolatedRepository.__init__(session, YourModel)` in constructor
- [ ] Use `_validate_tenant_id()` in create/update methods
- [ ] Use `_get_by_id_with_tenant()` for get operations
- [ ] Use `_list_by_tenant()` for list operations
- [ ] Use `_delete_by_id_with_tenant()` for delete operations
- [ ] Use `_verify_tenant_ownership()` before updates
- [ ] Add unit tests for tenant isolation

## Repositories Using Base Class

### Current Implementations

1. **UserRepositoryImpl** (`backend/src/features/auth/infrastructure/repositories/user_repository_impl.py`)
   - Extends `TenantIsolatedRepository[UserModel]`
   - Uses base class methods for get, list, delete, and validation
   - Maintains custom logic for email-based queries

### Repositories NOT Using Base Class

1. **TenantRepositoryImpl** (`backend/src/features/auth/infrastructure/repositories/tenant_repository_impl.py`)
   - Does NOT extend base class (correct behavior)
   - Manages tenants themselves, so no tenant filtering needed
   - Tenants are the top-level isolation boundary

## Testing

### Unit Tests

Located at: `backend/tests/infrastructure/database/test_base_repository.py`

Tests cover:
- ✅ Tenant ID validation (valid and invalid cases)
- ✅ Ownership verification (found and not found cases)
- ✅ Error messages include operation/entity names

### Integration Tests

Existing integration tests at `backend/tests/features/auth/test_user_repository.py` verify:
- ✅ Multi-tenant isolation in all operations
- ✅ Cross-tenant access prevention
- ✅ Pagination with tenant filtering
- ✅ Update/delete with wrong tenant fails

## Future Enhancements

When implementing new features (workflows, executions, documents), extend this base class for automatic tenant isolation:

```python
class WorkflowRepositoryImpl(WorkflowRepository, TenantIsolatedRepository[WorkflowModel]):
    def __init__(self, session: AsyncSession):
        TenantIsolatedRepository.__init__(self, session, WorkflowModel)
        self._session = session
    
    # Implement feature-specific methods using base class utilities
```

## Security Considerations

### ✅ What This Protects Against

- Cross-tenant data access
- Accidental queries without tenant filtering
- Missing tenant_id in create/update operations
- Updates to entities belonging to different tenants

### ⚠️ What This Does NOT Protect Against

- SQL injection (use parameterized queries)
- Authentication bypass (handled by auth middleware)
- Authorization within a tenant (handled by RBAC)
- Tenant ID spoofing in JWT (handled by JWT validation)

## Related Documentation

- [Database Architecture](./ARCHITECTURE.md)
- [Database Models](./MODELS.md)
- [Database Setup](./SETUP.md)
- [Requirements Document](../../../.kiro/specs/autorpa-studio/requirements.md)
