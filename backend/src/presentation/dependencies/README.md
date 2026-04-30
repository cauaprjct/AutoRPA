# Dependency Injection Container

This module provides a centralized dependency injection container for the AutoRPA Studio backend, following Clean Architecture principles and FastAPI best practices.

## Overview

The dependency injection container manages the creation and lifecycle of:
- **Settings**: Application configuration
- **Services**: Stateless business logic (PasswordService, JWTService)
- **Repositories**: Data access layer (UserRepository, TenantRepository)
- **Use Cases**: Application business logic (Register, Login, RefreshToken)

## Architecture

### Dependency Injection Patterns

#### 1. Singleton Pattern (Services)
Services are stateless and expensive to create, so they're cached using `@lru_cache()`:

```python
@lru_cache()
def get_password_service(settings: Settings = Depends(get_settings)) -> PasswordService:
    return PasswordService(salt_rounds=settings.bcrypt_salt_rounds)
```

**Benefits:**
- Created once and reused across all requests
- Improves performance by avoiding repeated initialization
- Thread-safe with FastAPI's async model

**Services using singleton pattern:**
- `PasswordService`: Bcrypt password hashing
- `JWTService`: JWT token generation and validation
- `Settings`: Application configuration

#### 2. Per-Request Pattern (Repositories & Use Cases)
Repositories and use cases are created fresh for each request:

```python
def get_user_repository(db: AsyncSession = Depends(get_db)) -> UserRepository:
    return UserRepositoryImpl(session=db)
```

**Benefits:**
- Each request gets a fresh database session
- Proper transaction isolation
- No shared state between requests
- Automatic cleanup after request completes

**Components using per-request pattern:**
- `UserRepository`: User data access
- `TenantRepository`: Tenant data access
- `RegisterUserUseCase`: User registration logic
- `LoginUserUseCase`: User authentication logic
- `RefreshTokenUseCase`: Token refresh logic

## Usage in FastAPI Endpoints

### Basic Usage

```python
from fastapi import APIRouter, Depends
from presentation.dependencies import get_login_user_use_case
from features.auth.application.use_cases.login import LoginUserUseCase

router = APIRouter()

@router.post("/login")
async def login(
    request: LoginRequest,
    use_case: LoginUserUseCase = Depends(get_login_user_use_case)
):
    result = await use_case.execute(dto)
    return result
```

### Dependency Chain

FastAPI automatically resolves the entire dependency chain:

```
get_login_user_use_case
├── get_user_repository
│   └── get_db (database session)
├── get_password_service
│   └── get_settings
└── get_jwt_service
    └── get_settings
```

## Available Factory Functions

### Settings
- `get_settings()` → `Settings`

### Services (Singleton)
- `get_password_service()` → `PasswordService`
- `get_jwt_service()` → `JWTService`

### Repositories (Per-Request)
- `get_user_repository()` → `UserRepository`
- `get_tenant_repository()` → `TenantRepository`

### Use Cases (Per-Request)
- `get_register_user_use_case()` → `RegisterUserUseCase`
- `get_login_user_use_case()` → `LoginUserUseCase`
- `get_refresh_token_use_case()` → `RefreshTokenUseCase`

## Testing with Dependency Injection

### Mocking Dependencies

```python
from fastapi.testclient import TestClient
from unittest.mock import Mock

# Create mock use case
mock_use_case = Mock(spec=LoginUserUseCase)
mock_use_case.execute.return_value = LoginResponseDTO(...)

# Override dependency
app.dependency_overrides[get_login_user_use_case] = lambda: mock_use_case

# Test endpoint
client = TestClient(app)
response = client.post("/auth/login", json={...})
```

### Integration Testing

```python
import pytest
from sqlalchemy.ext.asyncio import AsyncSession

@pytest.fixture
async def db_session():
    async with async_session_maker() as session:
        yield session
        await session.rollback()

async def test_user_repository(db_session: AsyncSession):
    repo = get_user_repository(db=db_session)
    user = await repo.create(...)
    assert user.id is not None
```

## Clean Architecture Compliance

The dependency injection container enforces Clean Architecture principles:

1. **Dependency Inversion**: High-level modules (use cases) depend on abstractions (repository interfaces), not implementations
2. **Single Responsibility**: Each factory function has one job - create and configure a specific dependency
3. **Open/Closed**: Easy to extend with new dependencies without modifying existing code
4. **Interface Segregation**: Repositories implement specific interfaces, not monolithic classes

## Adding New Dependencies

### 1. Add Service (Singleton)

```python
@lru_cache()
def get_email_service(
    settings: Settings = Depends(get_settings)
) -> EmailService:
    return EmailService(
        smtp_host=settings.smtp_host,
        smtp_port=settings.smtp_port,
    )
```

### 2. Add Repository (Per-Request)

```python
def get_workflow_repository(
    db: AsyncSession = Depends(get_db)
) -> WorkflowRepository:
    return WorkflowRepositoryImpl(session=db)
```

### 3. Add Use Case (Per-Request)

```python
def get_create_workflow_use_case(
    workflow_repository: WorkflowRepository = Depends(get_workflow_repository),
    user_repository: UserRepository = Depends(get_user_repository),
) -> CreateWorkflowUseCase:
    return CreateWorkflowUseCase(
        workflow_repository=workflow_repository,
        user_repository=user_repository,
    )
```

### 4. Export in `__init__.py`

```python
from .container import (
    get_email_service,
    get_workflow_repository,
    get_create_workflow_use_case,
)

__all__ = [
    # ... existing exports
    "get_email_service",
    "get_workflow_repository",
    "get_create_workflow_use_case",
]
```

## Best Practices

### DO ✅
- Use `@lru_cache()` for stateless services
- Create new instances for repositories and use cases
- Inject dependencies through constructor
- Use type hints for all factory functions
- Document each factory function
- Export all factories in `__init__.py`

### DON'T ❌
- Don't cache repositories (they need fresh DB sessions)
- Don't cache use cases (they may have request-specific state)
- Don't create global instances outside factory functions
- Don't mix business logic with dependency creation
- Don't use mutable default arguments

## Performance Considerations

### Singleton Services
- **Creation**: Once per application lifecycle
- **Memory**: Single instance shared across all requests
- **Thread Safety**: Stateless services are inherently thread-safe

### Per-Request Components
- **Creation**: Once per HTTP request
- **Memory**: Garbage collected after request completes
- **Isolation**: Each request has independent instances

## Troubleshooting

### Issue: "Depends object has no attribute X"
**Cause**: Trying to call factory function directly instead of letting FastAPI inject it

**Solution**: Use factory functions only in FastAPI dependency injection:
```python
# ❌ Wrong
service = get_password_service()

# ✅ Correct
@router.post("/endpoint")
async def endpoint(service: PasswordService = Depends(get_password_service)):
    ...
```

### Issue: "Database session closed"
**Cause**: Repository instance outliving its database session

**Solution**: Always use per-request pattern for repositories:
```python
# ❌ Wrong - caching repository
@lru_cache()
def get_user_repository(...):
    ...

# ✅ Correct - per-request
def get_user_repository(...):
    ...
```

## Related Documentation

- [Clean Architecture](../../infrastructure/database/ARCHITECTURE.md)
- [Repository Pattern](../../infrastructure/database/BASE_REPOSITORY.md)
- [FastAPI Dependency Injection](https://fastapi.tiangolo.com/tutorial/dependencies/)

## Requirements

This module satisfies:
- **Requirement 17.8**: Dependency injection for inversion of control
- **Clean Architecture**: Separation of concerns and dependency inversion
- **SOLID Principles**: Single responsibility, dependency inversion, interface segregation
