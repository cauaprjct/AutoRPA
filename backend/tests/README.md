# AutoRPA Studio - Test Suite Documentation

## Overview

This directory contains the automated test suite for AutoRPA Studio backend. The tests follow pytest conventions and are organized by feature modules with comprehensive fixtures for database, authentication, and API testing.

## Test Database Setup

### Architecture

The test suite uses a **separate PostgreSQL database** to ensure complete isolation from development and production data. The test database is configured to:

- Run on a different port (5433) to avoid conflicts
- Use tmpfs (in-memory filesystem) for faster execution
- Automatically reset between test runs
- Optimize for speed over durability (acceptable for tests)

### Quick Start

1. **Start the test database:**
   ```bash
   docker-compose -f docker-compose.test.yml up -d
   ```

2. **Wait for database to be ready:**
   ```bash
   docker-compose -f docker-compose.test.yml ps
   # Wait until postgres-test shows "healthy"
   ```

3. **Run tests:**
   ```bash
   cd backend
   pytest
   ```

4. **Stop and cleanup test database:**
   ```bash
   docker-compose -f docker-compose.test.yml down -v
   ```

### Environment Configuration

The test database connection is configured via environment variables. Add these to your `.env` file:

```bash
# Test Database Configuration
TEST_POSTGRES_USER=autorpa
TEST_POSTGRES_PASSWORD=autorpa_test_password
TEST_POSTGRES_DB=autorpa_test
TEST_POSTGRES_PORT=5433
TEST_DATABASE_URL=postgresql+asyncpg://autorpa:autorpa_test_password@localhost:5433/autorpa_test
```

### Test Database Features

#### 1. Automatic Reset Between Test Runs

Each test function gets a fresh database session with automatic cleanup:

```python
@pytest.fixture(scope="function")
async def db_session(test_engine: AsyncEngine):
    # Creates all tables before test
    # Provides session for test
    # Rolls back changes after test
    # Drops all tables after test
```

This ensures:
- **Test isolation**: Each test starts with a clean database
- **No side effects**: Changes in one test don't affect others
- **Predictable state**: Tests can be run in any order

#### 2. In-Memory Storage (tmpfs)

The test database uses tmpfs for storage, which provides:
- **Faster execution**: All I/O operations happen in RAM
- **Automatic cleanup**: Data is cleared when container stops
- **No disk persistence**: Perfect for ephemeral test data

#### 3. Performance Optimizations

The test database is configured with settings that prioritize speed:

```yaml
command: >
  postgres
  -c fsync=off                    # Disable fsync (faster writes)
  -c synchronous_commit=off       # Async commits
  -c full_page_writes=off         # Disable full page writes
  -c shared_buffers=256MB         # Larger buffer cache
```

⚠️ **Warning**: These settings are **NOT safe for production** but are acceptable for tests where data durability is not required.

## Test Organization

### Directory Structure

```
tests/
├── conftest.py              # Shared fixtures and configuration
├── README.md                # This file
├── unit/                    # Unit tests (fast, isolated)
│   ├── test_password_service.py
│   ├── test_jwt_service.py
│   └── test_workflow_parser.py
├── integration/             # Integration tests (database, external services)
│   ├── test_auth_endpoints.py
│   ├── test_workflow_endpoints.py
│   └── test_multi_tenancy.py
└── e2e/                     # End-to-end tests (full workflow)
    └── test_execution_flow.py
```

### Test Markers

Tests are organized using pytest markers:

```python
@pytest.mark.unit           # Fast, isolated unit tests
@pytest.mark.integration    # Tests with database/external services
@pytest.mark.e2e            # End-to-end workflow tests
@pytest.mark.slow           # Slow running tests
@pytest.mark.auth           # Authentication tests
@pytest.mark.workflows      # Workflow-related tests
@pytest.mark.executions     # Execution engine tests
```

Run specific test categories:

```bash
# Run only unit tests (fast)
pytest -m unit

# Run only integration tests
pytest -m integration

# Run all tests except slow ones
pytest -m "not slow"

# Run auth-related tests
pytest -m auth
```

## Available Fixtures

### Database Fixtures

- `test_database_url`: Test database connection string
- `test_engine`: SQLAlchemy async engine for test database
- `db_session`: Fresh database session for each test (auto-cleanup)

### Authentication Fixtures

- `test_tenant_id`: Consistent test tenant UUID
- `test_user_id`: Consistent test user UUID
- `test_user`: Test user data dictionary
- `test_access_token`: Valid JWT access token
- `test_refresh_token`: Valid JWT refresh token

### API Client Fixtures

- `async_client`: Async HTTP client for API testing
- `authenticated_client`: HTTP client with JWT authentication

### Database-Persisted Fixtures

- `test_tenant`: Tenant record in database
- `test_tenant_2`: Second tenant for multi-tenancy tests
- `test_user_db`: User record in database (admin role)
- `test_developer_user`: User with developer role
- `test_viewer_user`: User with viewer role

### Sample Data Fixtures

- `sample_user_data`: Sample user data for registration tests
- `sample_tenant_data`: Sample tenant data
- `sample_workflow_data`: Sample workflow structure
- `sample_execution_data`: Sample execution data
- `sample_document_data`: Sample document metadata

## Writing Tests

### Example: Unit Test

```python
import pytest
from src.features.auth.infrastructure.services.password_service import PasswordService

@pytest.mark.unit
def test_password_hashing():
    """Test password hashing and verification."""
    service = PasswordService()
    password = "SecurePassword123!"
    
    # Hash password
    hashed = service.hash_password(password)
    
    # Verify correct password
    assert service.verify_password(password, hashed)
    
    # Verify incorrect password
    assert not service.verify_password("WrongPassword", hashed)
```

### Example: Integration Test with Database

```python
import pytest
from uuid import uuid4

@pytest.mark.integration
@pytest.mark.auth
async def test_create_user(db_session, test_tenant):
    """Test user creation in database."""
    from src.infrastructure.database.models import User
    
    user = User(
        id=uuid4(),
        tenant_id=test_tenant["id"],
        email="newuser@example.com",
        hashed_password="hashed_password_here",
        full_name="New User",
        role="developer",
        is_active=True
    )
    
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    
    assert user.id is not None
    assert user.email == "newuser@example.com"
```

### Example: API Integration Test

```python
import pytest

@pytest.mark.integration
@pytest.mark.auth
async def test_login_endpoint(async_client, test_user_db):
    """Test login endpoint returns JWT tokens."""
    response = await async_client.post(
        "/auth/login",
        json={
            "email": test_user_db["email"],
            "password": test_user_db["password"]
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"
```

### Example: Multi-Tenancy Test

```python
import pytest

@pytest.mark.integration
async def test_tenant_isolation(db_session, test_tenant, test_tenant_2):
    """Test that users from different tenants cannot access each other's data."""
    from src.infrastructure.database.models import User, Workflow
    
    # Create user in tenant 1
    user1 = User(
        id=uuid4(),
        tenant_id=test_tenant["id"],
        email="user1@tenant1.com",
        hashed_password="hash",
        full_name="User 1",
        role="developer",
        is_active=True
    )
    
    # Create workflow for tenant 1
    workflow1 = Workflow(
        id=uuid4(),
        tenant_id=test_tenant["id"],
        name="Tenant 1 Workflow",
        nodes=[],
        edges=[],
        created_by=user1.id,
        status="active"
    )
    
    db_session.add_all([user1, workflow1])
    await db_session.commit()
    
    # Query workflows for tenant 2 - should not see tenant 1's workflow
    from sqlalchemy import select
    result = await db_session.execute(
        select(Workflow).where(Workflow.tenant_id == test_tenant_2["id"])
    )
    workflows = result.scalars().all()
    
    assert len(workflows) == 0  # Tenant 2 should not see tenant 1's workflows
```

## Running Tests

### Run All Tests

```bash
cd backend
pytest
```

### Run with Coverage Report

```bash
pytest --cov=src --cov-report=html --cov-report=term-missing
```

View HTML coverage report:
```bash
# Windows
start htmlcov/index.html

# Linux/Mac
open htmlcov/index.html
```

### Run Specific Test File

```bash
pytest tests/integration/test_auth_endpoints.py
```

### Run Specific Test Function

```bash
pytest tests/integration/test_auth_endpoints.py::test_login_endpoint
```

### Run Tests in Parallel (faster)

```bash
pip install pytest-xdist
pytest -n auto  # Use all CPU cores
```

### Run Tests with Verbose Output

```bash
pytest -v  # Verbose
pytest -vv # Extra verbose
```

### Run Tests and Stop on First Failure

```bash
pytest -x
```

### Run Only Failed Tests from Last Run

```bash
pytest --lf  # Last failed
pytest --ff  # Failed first, then others
```

## Continuous Integration

### GitHub Actions Example

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
      - uses: actions/checkout@v3
      
      - name: Start test database
        run: docker-compose -f docker-compose.test.yml up -d
      
      - name: Wait for database
        run: |
          timeout 30 bash -c 'until docker-compose -f docker-compose.test.yml ps | grep healthy; do sleep 1; done'
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.12'
      
      - name: Install dependencies
        run: |
          cd backend
          pip install poetry
          poetry install
      
      - name: Run tests
        run: |
          cd backend
          poetry run pytest --cov=src --cov-report=xml
      
      - name: Upload coverage
        uses: codecov/codecov-action@v3
        with:
          file: ./backend/coverage.xml
      
      - name: Cleanup
        if: always()
        run: docker-compose -f docker-compose.test.yml down -v
```

## Troubleshooting

### Test Database Connection Issues

**Problem**: Tests fail with "connection refused" error

**Solution**:
1. Ensure test database is running:
   ```bash
   docker-compose -f docker-compose.test.yml ps
   ```

2. Check database health:
   ```bash
   docker-compose -f docker-compose.test.yml logs postgres-test
   ```

3. Verify port is not in use:
   ```bash
   # Windows
   netstat -ano | findstr :5433
   
   # Linux/Mac
   lsof -i :5433
   ```

### Tests Failing Due to Database State

**Problem**: Tests pass individually but fail when run together

**Solution**: This indicates test isolation issues. Check that:
1. Each test uses the `db_session` fixture
2. Tests don't rely on data from previous tests
3. Fixtures properly clean up after themselves

### Slow Test Execution

**Problem**: Tests take too long to run

**Solutions**:
1. Run only unit tests during development:
   ```bash
   pytest -m unit
   ```

2. Use parallel execution:
   ```bash
   pytest -n auto
   ```

3. Check if test database is using tmpfs (should be fast)

4. Profile slow tests:
   ```bash
   pytest --durations=10  # Show 10 slowest tests
   ```

### Port Conflicts

**Problem**: Test database fails to start due to port conflict

**Solution**: Change test database port in `.env`:
```bash
TEST_POSTGRES_PORT=5434  # Use different port
TEST_DATABASE_URL=postgresql+asyncpg://autorpa:autorpa_test_password@localhost:5434/autorpa_test
```

## Best Practices

1. **Test Isolation**: Each test should be independent and not rely on other tests
2. **Use Fixtures**: Leverage pytest fixtures for common setup/teardown
3. **Mark Tests**: Use pytest markers to categorize tests
4. **Fast Unit Tests**: Keep unit tests fast by avoiding database/network calls
5. **Descriptive Names**: Use clear, descriptive test function names
6. **Test One Thing**: Each test should verify one specific behavior
7. **Arrange-Act-Assert**: Structure tests with clear setup, execution, and verification
8. **Clean Up**: Always clean up resources (fixtures handle this automatically)
9. **Mock External Services**: Use mocks for external APIs (LLM, WhatsApp, etc.)
10. **Coverage Goals**: Aim for >80% code coverage, but focus on meaningful tests

## Requirements Coverage

This test infrastructure satisfies:

- **Requirement 18.3**: Test database setup with automatic reset between runs
- **Requirement 18.1**: Unit tests with >80% coverage target
- **Requirement 18.2**: Integration tests for API endpoints
- **Requirement 18.7**: Security tests for authentication and RBAC

## Additional Resources

- [pytest Documentation](https://docs.pytest.org/)
- [pytest-asyncio Documentation](https://pytest-asyncio.readthedocs.io/)
- [SQLAlchemy Async Documentation](https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html)
- [FastAPI Testing Documentation](https://fastapi.tiangolo.com/tutorial/testing/)

