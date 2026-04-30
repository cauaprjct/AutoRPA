# Testing Guide - AutoRPA Studio

## Quick Start

### Backend Tests

```bash
cd backend

# Run all tests with coverage
python -m pytest

# Run specific test file
python -m pytest tests/test_fixtures.py

# Run tests without coverage (faster for development)
python -m pytest --no-cov

# Run tests with verbose output
python -m pytest -v

# Run only unit tests
python -m pytest -m unit

# Run only integration tests
python -m pytest -m integration
```

### Frontend Tests

```bash
cd frontend

# Run all tests with coverage
npm run test:coverage

# Run tests in watch mode (development)
npm run test

# Run tests with UI
npm run test:ui

# Run tests once
npm run test:run
```

## Coverage Requirements

Both backend and frontend enforce a **minimum 80% code coverage** threshold:

- **Backend**: Uses pytest-cov
- **Frontend**: Uses Vitest with v8 coverage provider

Tests will **fail** if coverage falls below 80%.

## Coverage Reports

### Backend

After running tests, view the HTML coverage report:

```bash
cd backend/htmlcov
python -m http.server 8080
# Open http://localhost:8080
```

Reports are generated in:
- `backend/htmlcov/` - HTML report
- `backend/coverage.xml` - XML report
- Terminal output - Summary with missing lines

### Frontend

After running tests, view the HTML coverage report:

```bash
cd frontend/coverage
python -m http.server 8080
# Open http://localhost:8080
```

Reports are generated in:
- `frontend/coverage/` - HTML report
- `frontend/coverage/coverage-final.json` - JSON report
- Terminal output - Summary

## Test Organization

### Backend Structure

```
backend/tests/
├── conftest.py                    # Shared fixtures
├── test_fixtures.py               # Fixture tests
├── test_database_setup.py         # Database setup tests
├── features/
│   └── auth/
│       ├── test_auth_middleware.py
│       ├── test_tenant_repository.py
│       └── test_user_repository.py
├── infrastructure/
│   ├── database/
│   │   └── test_base_repository.py
│   └── logging/
│       └── test_logging_config.py
└── presentation/
    └── middleware/
        └── test_tenant_middleware.py
```

### Frontend Structure

```
frontend/src/
├── test/
│   └── setup.ts                   # Test setup
├── components/
│   └── auth/
│       └── __tests__/
│           └── ProtectedRoute.test.tsx
└── features/
    └── auth/
        └── __tests__/
            └── useAuth.test.ts
```

## Test Markers (Backend)

Use markers to categorize and run specific test types:

```bash
# Run only unit tests (fast, isolated)
python -m pytest -m unit

# Run only integration tests (database, external services)
python -m pytest -m integration

# Run only auth tests
python -m pytest -m auth

# Run only workflow tests
python -m pytest -m workflows

# Skip slow tests
python -m pytest -m "not slow"
```

Available markers:
- `unit` - Unit tests (fast, isolated)
- `integration` - Integration tests (database, external services)
- `e2e` - End-to-end tests (full workflow)
- `slow` - Slow running tests
- `auth` - Authentication and authorization tests
- `workflows` - Workflow-related tests
- `executions` - Execution engine tests
- `documents` - Document intelligence tests
- `ai` - AI agent tests

## Writing Tests

### Backend Example (pytest)

```python
import pytest
from src.features.auth.domain.entities.user import User, UserRole

@pytest.mark.unit
def test_user_has_permission():
    """Test that admin user has all permissions"""
    user = User(
        id=uuid4(),
        tenant_id=uuid4(),
        email="admin@example.com",
        hashed_password="hashed",
        full_name="Admin User",
        role=UserRole.ADMIN,
        is_active=True,
        created_at=datetime.utcnow(),
        last_login=None
    )
    
    assert user.has_permission('read')
    assert user.has_permission('write')
    assert user.has_permission('delete')
```

### Frontend Example (Vitest + React Testing Library)

```typescript
import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import { ProtectedRoute } from '@/components/auth/ProtectedRoute';

describe('ProtectedRoute', () => {
  it('renders children when user is authenticated', () => {
    render(
      <ProtectedRoute>
        <div>Protected Content</div>
      </ProtectedRoute>
    );
    
    expect(screen.getByText('Protected Content')).toBeInTheDocument();
  });
});
```

## Continuous Integration

Tests run automatically on:
- Every push to any branch
- Every pull request
- Before merging to main

CI will fail if:
- Any test fails
- Coverage drops below 80%
- Linting errors are present

## Troubleshooting

### Backend

**Tests fail with database errors:**
```bash
# Ensure test database is running
docker-compose up -d postgres

# Check database connection
python backend/scripts/test_db.py
```

**Coverage too low:**
```bash
# See which files need more coverage
python -m pytest --cov-report=term-missing:skip-covered
```

### Frontend

**Module not found errors:**
```bash
# Reinstall dependencies
cd frontend
rm -rf node_modules
npm install
```

**Coverage provider not found:**
```bash
# Install coverage provider
npm install --save-dev @vitest/coverage-v8
```

## Best Practices

1. **Write tests first (TDD)** - Ensures code is testable
2. **Test behavior, not implementation** - Tests should survive refactoring
3. **Keep tests simple and focused** - One assertion per test when possible
4. **Use descriptive test names** - Should explain what is being tested
5. **Mock external dependencies** - Tests should be fast and isolated
6. **Test edge cases** - Null values, empty arrays, boundary conditions
7. **Test error scenarios** - Exception handling, validation failures

## Documentation

For detailed coverage configuration and advanced usage:
- [Backend Testing Coverage Documentation](backend/docs/TESTING_COVERAGE.md)

## Related Requirements

- **Requirement 18.1**: Backend API SHALL have unit tests for domain layer with minimum 80% coverage
- **Requirement 18.3**: Backend API SHALL use pytest as testing framework
- **Requirement 18.4**: Frontend SHALL use React Testing Library for component tests
- **Requirement 18.10**: AutoRPA Studio SHALL generate test coverage reports
