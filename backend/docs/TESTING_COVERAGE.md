# Test Coverage Configuration

## Overview

AutoRPA Studio enforces a minimum test coverage threshold of **80%** for both backend and frontend code to ensure high code quality and reliability.

## Backend Coverage (pytest-cov)

### Configuration Files

The backend uses `pytest-cov` for coverage reporting. Configuration is defined in:

1. **pytest.ini** - Main pytest configuration
2. **pyproject.toml** - Poetry project configuration
3. **.coveragerc** - Detailed coverage settings

### Running Tests with Coverage

```bash
# Run all tests with coverage
cd backend
python -m pytest

# Run tests without coverage (for debugging)
python -m pytest --no-cov

# Run specific test file with coverage
python -m pytest tests/test_fixtures.py

# Run tests with verbose coverage report
python -m pytest --cov-report=term-missing:skip-covered
```

### Coverage Reports

Coverage reports are generated in multiple formats:

- **Terminal**: Shows coverage summary with missing lines
- **HTML**: Interactive report in `backend/htmlcov/index.html`
- **XML**: Machine-readable report in `backend/coverage.xml`

To view the HTML report:

```bash
cd backend/htmlcov
python -m http.server 8080
# Open http://localhost:8080 in browser
```

### Coverage Threshold

The minimum coverage threshold is set to **80%** for:
- Line coverage
- Branch coverage

Tests will **fail** if coverage falls below 80%.

### Excluded from Coverage

The following are excluded from coverage calculations:

- Test files (`*/tests/*`, `*/test_*.py`)
- Migration files (`*/migrations/*`, `*/alembic/*`)
- `__init__.py` files
- `__pycache__` directories
- Virtual environments
- Abstract methods and type checking blocks

### Configuration Details

**pytest.ini:**
```ini
[pytest]
addopts =
    --cov=src
    --cov-report=html
    --cov-report=term-missing
    --cov-report=xml
    --cov-branch
    --cov-fail-under=80
```

**.coveragerc:**
```ini
[run]
source = src
branch = True

[report]
precision = 2
show_missing = True
skip_covered = False
```

## Frontend Coverage (Vitest)

### Configuration Files

The frontend uses Vitest with the v8 coverage provider. Configuration is in:

1. **vitest.config.ts** - Main Vitest configuration
2. **package.json** - NPM scripts

### Running Tests with Coverage

```bash
# Run all tests with coverage
cd frontend
npm run test:coverage

# Run tests in watch mode (no coverage)
npm run test

# Run tests with UI
npm run test:ui

# Run tests once without watch mode
npm run test:run
```

### Coverage Reports

Coverage reports are generated in multiple formats:

- **Terminal**: Shows coverage summary
- **HTML**: Interactive report in `frontend/coverage/index.html`
- **JSON**: Machine-readable report in `frontend/coverage/coverage-final.json`
- **Text Summary**: Brief summary in terminal

To view the HTML report:

```bash
cd frontend/coverage
python -m http.server 8080
# Open http://localhost:8080 in browser
```

### Coverage Threshold

The minimum coverage threshold is set to **80%** for:
- Lines
- Functions
- Branches
- Statements

Tests will **fail** if any metric falls below 80%.

### Excluded from Coverage

The following are excluded from coverage calculations:

- `node_modules/`
- Test files (`src/test/`)
- Type definition files (`**/*.d.ts`)
- Configuration files (`**/*.config.*`)
- Mock data (`**/mockData`)
- Type files (`**/*.type.ts`)

### Configuration Details

**vitest.config.ts:**
```typescript
export default defineConfig({
  test: {
    coverage: {
      provider: 'v8',
      reporter: ['text', 'json', 'html', 'text-summary'],
      thresholds: {
        lines: 80,
        functions: 80,
        branches: 80,
        statements: 80,
      },
    },
  },
});
```

## CI/CD Integration

### GitHub Actions Example

```yaml
name: Test Coverage

on: [push, pull_request]

jobs:
  backend-coverage:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.12'
      - name: Install dependencies
        run: |
          cd backend
          pip install poetry
          poetry install
      - name: Run tests with coverage
        run: |
          cd backend
          poetry run pytest
      - name: Upload coverage reports
        uses: codecov/codecov-action@v3
        with:
          files: ./backend/coverage.xml

  frontend-coverage:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Set up Node.js
        uses: actions/setup-node@v3
        with:
          node-version: '20'
      - name: Install dependencies
        run: |
          cd frontend
          npm ci
      - name: Run tests with coverage
        run: |
          cd frontend
          npm run test:coverage
      - name: Upload coverage reports
        uses: codecov/codecov-action@v3
        with:
          files: ./frontend/coverage/coverage-final.json
```

## Best Practices

### Writing Testable Code

1. **Keep functions small and focused** - Easier to test and achieve high coverage
2. **Use dependency injection** - Makes mocking easier
3. **Separate business logic from infrastructure** - Domain layer should be pure and highly testable
4. **Write tests first (TDD)** - Ensures code is testable from the start

### Improving Coverage

1. **Identify uncovered code**:
   ```bash
   # Backend
   python -m pytest --cov-report=term-missing:skip-covered
   
   # Frontend
   npm run test:coverage
   ```

2. **Focus on critical paths** - Prioritize testing business logic and error handling

3. **Test edge cases** - Boundary conditions, null values, empty arrays, etc.

4. **Test error scenarios** - Exception handling, validation failures, etc.

### Coverage vs Quality

**Important**: 80% coverage is a minimum threshold, not a goal. High coverage doesn't guarantee bug-free code.

Focus on:
- **Meaningful tests** - Test behavior, not implementation
- **Edge cases** - Test boundary conditions
- **Integration tests** - Test how components work together
- **Property-based tests** - Test invariants across many inputs

## Troubleshooting

### Backend Issues

**Issue**: Coverage report shows 0% for all files
```bash
# Solution: Ensure you're running pytest from the backend directory
cd backend
python -m pytest
```

**Issue**: Tests pass but coverage fails
```bash
# Solution: This is expected - write more tests to reach 80% coverage
# Check which files need more coverage:
python -m pytest --cov-report=term-missing
```

### Frontend Issues

**Issue**: `@vitest/coverage-v8` not found
```bash
# Solution: Install the coverage provider
cd frontend
npm install --save-dev @vitest/coverage-v8
```

**Issue**: Coverage threshold errors
```bash
# Solution: Write more tests or adjust thresholds in vitest.config.ts
# (Note: Adjusting thresholds below 80% requires approval)
```

## Related Requirements

- **Requirement 18.1**: Backend API SHALL have unit tests for domain layer with minimum 80% coverage
- **Requirement 18.10**: AutoRPA Studio SHALL generate test coverage reports

## References

- [pytest-cov Documentation](https://pytest-cov.readthedocs.io/)
- [Vitest Coverage Documentation](https://vitest.dev/guide/coverage.html)
- [Coverage.py Documentation](https://coverage.readthedocs.io/)
