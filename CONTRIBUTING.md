# Contributing to AutoRPA Studio

Thank you for your interest in contributing to AutoRPA Studio! This document provides guidelines and instructions for contributing to the project.

## Table of Contents

1. [Code of Conduct](#code-of-conduct)
2. [Getting Started](#getting-started)
3. [Development Workflow](#development-workflow)
4. [Code Style Guidelines](#code-style-guidelines)
5. [Commit Message Conventions](#commit-message-conventions)
6. [Pull Request Process](#pull-request-process)
7. [Testing Guidelines](#testing-guidelines)
8. [Architecture Guidelines](#architecture-guidelines)
9. [Documentation](#documentation)
10. [Getting Help](#getting-help)

---

## Code of Conduct

### Our Pledge

We are committed to providing a welcoming and inclusive environment for all contributors. We expect all participants to:

- Be respectful and considerate in communication
- Accept constructive criticism gracefully
- Focus on what is best for the community
- Show empathy towards other community members

### Unacceptable Behavior

- Harassment, discrimination, or offensive comments
- Trolling, insulting, or derogatory remarks
- Publishing others' private information without permission
- Any conduct that could reasonably be considered inappropriate in a professional setting

---

## Getting Started

### Prerequisites

Before contributing, ensure you have:

- **Docker Desktop** (recommended) or:
  - Python 3.12+
  - Node.js 20 LTS
  - PostgreSQL 16
  - Redis 7
- **Git** for version control
- **pnpm** for frontend package management
- A **GitHub account**

### Fork and Clone

1. **Fork the repository** on GitHub
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/YOUR_USERNAME/autorpa-studio.git
   cd autorpa-studio
   ```
3. **Add upstream remote**:
   ```bash
   git remote add upstream https://github.com/ORIGINAL_OWNER/autorpa-studio.git
   ```

### Setup Development Environment

#### Using Docker (Recommended)

```bash
# Copy environment files
cp .env.example .env
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env

# Start all services
docker-compose up
```

#### Local Setup

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head
uvicorn src.main:app --reload
```

**Frontend:**
```bash
cd frontend
pnpm install
pnpm dev
```

### Verify Setup

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

---

## Development Workflow

### 1. Create a Feature Branch

Always create a new branch for your work:

```bash
git checkout -b feature/your-feature-name
# or
git checkout -b fix/bug-description
# or
git checkout -b docs/documentation-update
```

**Branch Naming Conventions:**
- `feature/` - New features
- `fix/` - Bug fixes
- `docs/` - Documentation updates
- `refactor/` - Code refactoring
- `test/` - Test additions or updates
- `chore/` - Maintenance tasks

### 2. Make Your Changes

- Write clean, maintainable code following our style guidelines
- Add tests for new functionality
- Update documentation as needed
- Keep commits focused and atomic

### 3. Test Your Changes

```bash
# Backend tests
cd backend
pytest
pytest --cov=src --cov-report=html

# Frontend tests
cd frontend
pnpm test
pnpm test:coverage
```

### 4. Commit Your Changes

Follow our [commit message conventions](#commit-message-conventions):

```bash
git add .
git commit -m "feat(workflows): add AI decision node support"
```

### 5. Keep Your Branch Updated

```bash
git fetch upstream
git rebase upstream/main
```

### 6. Push and Create Pull Request

```bash
git push origin feature/your-feature-name
```

Then create a Pull Request on GitHub.

---

## Code Style Guidelines

**For detailed code formatting and linting instructions, see [CODE_STYLE.md](./CODE_STYLE.md).**

### Quick Reference

We use automated tools to ensure consistent code style:

- **Backend (Python)**: Black (formatter) + Ruff (linter)
- **Frontend (TypeScript)**: Prettier (formatter) + ESLint (linter)
- **Pre-commit hooks**: Husky + lint-staged (automatic formatting)

### Python (Backend)

We use **Black**, **Ruff**, and **mypy** for Python code quality.

#### Formatting with Black

```bash
cd backend

# Format all files
black src/ tests/

# Check formatting without changes
black --check src/ tests/
```

**Black Configuration** (in `pyproject.toml`):
```toml
[tool.black]
line-length = 100
target-version = ['py312']
include = '\.pyi?$'
```

#### Linting with Ruff

```bash
cd backend

# Run linter
ruff check src/ tests/

# Auto-fix issues
ruff check --fix src/ tests/
```

**Ruff Configuration** (in `pyproject.toml`):
```toml
[tool.ruff]
line-length = 100
target-version = "py312"
select = [
    "E",   # pycodestyle errors
    "W",   # pycodestyle warnings
    "F",   # pyflakes
    "I",   # isort
    "B",   # flake8-bugbear
    "C4",  # flake8-comprehensions
    "UP",  # pyupgrade
]
ignore = [
    "E501",  # line too long (handled by Black)
]
```

#### Type Checking with mypy

```bash
cd backend

# Run type checker
mypy src/
```

**mypy Configuration** (in `pyproject.toml`):
```toml
[tool.mypy]
python_version = "3.12"
strict = true
warn_return_any = true
warn_unused_configs = true
disallow_untyped_defs = true
```

#### Python Style Rules

1. **Type Hints**: Always use type hints for function parameters and return values
   ```python
   def create_workflow(name: str, tenant_id: UUID) -> Workflow:
       pass
   ```

2. **Docstrings**: Use Google-style docstrings for public functions and classes
   ```python
   def validate_workflow(workflow: Workflow) -> List[str]:
       """Validates workflow structure and business rules.
       
       Args:
           workflow: The workflow entity to validate
           
       Returns:
           List of validation error messages (empty if valid)
           
       Raises:
           ValidationError: If workflow structure is invalid
       """
       pass
   ```

3. **Imports**: Group imports in order: standard library, third-party, local
   ```python
   import os
   from typing import List, Optional
   from uuid import UUID
   
   from fastapi import APIRouter, Depends
   from sqlalchemy import select
   
   from src.domain.entities.workflow import Workflow
   from src.application.use_cases.create_workflow import CreateWorkflowUseCase
   ```

4. **Naming Conventions**:
   - Classes: `PascalCase` (e.g., `WorkflowRepository`)
   - Functions/Variables: `snake_case` (e.g., `create_workflow`)
   - Constants: `UPPER_SNAKE_CASE` (e.g., `MAX_RETRIES`)
   - Private members: `_leading_underscore` (e.g., `_internal_method`)

5. **Line Length**: Maximum 100 characters (enforced by Black)

6. **Clean Architecture**: Follow layer separation
   - Domain layer: No framework dependencies
   - Application layer: Orchestrates domain logic
   - Infrastructure layer: Implements interfaces
   - Presentation layer: Handles HTTP concerns

### TypeScript (Frontend)

We use **Prettier** and **ESLint** for TypeScript code quality.

#### Formatting with Prettier

```bash
cd frontend

# Format all files
pnpm format

# Check formatting
pnpm format:check
```

**Prettier Configuration** (`.prettierrc.json`):
```json
{
  "semi": true,
  "trailingComma": "es5",
  "singleQuote": true,
  "printWidth": 100,
  "tabWidth": 2,
  "useTabs": false,
  "arrowParens": "always"
}
```

#### Linting with ESLint

```bash
cd frontend

# Run linter
pnpm lint

# Auto-fix issues
pnpm lint:fix
```

**ESLint Configuration** (`.eslintrc.json`):
```json
{
  "extends": [
    "next/core-web-vitals",
    "plugin:@typescript-eslint/recommended",
    "prettier"
  ],
  "rules": {
    "@typescript-eslint/no-unused-vars": "error",
    "@typescript-eslint/no-explicit-any": "warn",
    "react-hooks/rules-of-hooks": "error",
    "react-hooks/exhaustive-deps": "warn"
  }
}
```

#### TypeScript Style Rules

1. **Type Safety**: Avoid `any`, use proper types
   ```typescript
   // Bad
   function processData(data: any) { }
   
   // Good
   function processData(data: WorkflowData) { }
   ```

2. **Interfaces vs Types**: Use interfaces for object shapes, types for unions/intersections
   ```typescript
   // Interfaces for objects
   interface Workflow {
     id: string;
     name: string;
   }
   
   // Types for unions
   type NodeType = 'click' | 'type' | 'extract';
   ```

3. **React Components**: Use functional components with TypeScript
   ```typescript
   interface WorkflowBuilderProps {
     workflowId: string;
     onSave: (workflow: Workflow) => void;
   }
   
   export function WorkflowBuilder({ workflowId, onSave }: WorkflowBuilderProps) {
     // Component logic
   }
   ```

4. **Naming Conventions**:
   - Components: `PascalCase` (e.g., `WorkflowBuilder`)
   - Functions/Variables: `camelCase` (e.g., `createWorkflow`)
   - Constants: `UPPER_SNAKE_CASE` (e.g., `MAX_NODES`)
   - Types/Interfaces: `PascalCase` (e.g., `WorkflowData`)

5. **File Organization**:
   - Components: `ComponentName.tsx`
   - Hooks: `useHookName.ts`
   - Types: `types.ts` or `ComponentName.types.ts`
   - Utils: `utils.ts` or `utilName.ts`

6. **Feature-First Structure**: Organize by feature, not by type
   ```
   features/
   └── workflows/
       ├── components/
       ├── hooks/
       ├── services/
       └── types/
   ```

---

## Commit Message Conventions

We follow the **Conventional Commits** specification for clear and structured commit history.

### Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Type

Must be one of:

- **feat**: A new feature
- **fix**: A bug fix
- **docs**: Documentation only changes
- **style**: Changes that don't affect code meaning (formatting, whitespace)
- **refactor**: Code change that neither fixes a bug nor adds a feature
- **perf**: Performance improvement
- **test**: Adding or updating tests
- **chore**: Changes to build process or auxiliary tools
- **ci**: Changes to CI configuration files and scripts

### Scope

The scope should specify the feature or module affected:

- `auth` - Authentication/authorization
- `workflows` - Workflow management
- `executions` - Execution engine
- `documents` - Document intelligence
- `ai-agent` - AI agent services
- `ui` - UI components
- `api` - API endpoints
- `db` - Database changes
- `docker` - Docker configuration

### Subject

- Use imperative, present tense: "add" not "added" or "adds"
- Don't capitalize first letter
- No period at the end
- Maximum 72 characters

### Body (Optional)

- Explain **what** and **why**, not **how**
- Wrap at 72 characters
- Separate from subject with blank line

### Footer (Optional)

- Reference issues: `Closes #123` or `Fixes #456`
- Breaking changes: `BREAKING CHANGE: description`

### Examples

**Simple feature:**
```
feat(workflows): add AI decision node support

Implement AI decision node that uses multimodal LLM to make
intelligent decisions based on screenshots during execution.
```

**Bug fix:**
```
fix(auth): prevent token refresh race condition

Add mutex lock to prevent multiple simultaneous token refresh
requests from causing authentication errors.

Fixes #234
```

**Breaking change:**
```
feat(api): change workflow schema to support nested nodes

BREAKING CHANGE: Workflow API now expects nested node structure
instead of flat array. Clients must update to new schema.

Migration guide: docs/migrations/workflow-schema-v2.md
```

**Documentation:**
```
docs(contributing): add commit message conventions

Add detailed guidelines for conventional commits to improve
commit history readability and enable automated changelog.
```

**Multiple changes:**
```
feat(executions): add retry mechanism with exponential backoff

- Implement retry logic for failed executions
- Add exponential backoff with max 3 retries
- Update execution status to track retry count
- Add tests for retry scenarios

Closes #156
```

---

## Pull Request Process

### Before Creating a PR

1. **Ensure all tests pass**:
   ```bash
   # Backend
   cd backend && pytest
   
   # Frontend
   cd frontend && pnpm test
   ```

2. **Run linters and formatters**:
   ```bash
   # Backend
   cd backend
   black src/ tests/
   ruff check src/ tests/
   mypy src/
   
   # Frontend
   cd frontend
   pnpm format
   pnpm lint
   ```

3. **Update documentation** if needed

4. **Rebase on latest main**:
   ```bash
   git fetch upstream
   git rebase upstream/main
   ```

### Creating the Pull Request

1. **Push your branch** to your fork:
   ```bash
   git push origin feature/your-feature-name
   ```

2. **Create PR** on GitHub with a clear title and description

3. **Use the PR template** (see below)

### Pull Request Template

```markdown
## Description

Brief description of what this PR does.

## Type of Change

- [ ] Bug fix (non-breaking change which fixes an issue)
- [ ] New feature (non-breaking change which adds functionality)
- [ ] Breaking change (fix or feature that would cause existing functionality to not work as expected)
- [ ] Documentation update
- [ ] Refactoring (no functional changes)
- [ ] Performance improvement
- [ ] Test addition or update

## Related Issues

Closes #(issue number)

## Changes Made

- Change 1
- Change 2
- Change 3

## Testing

Describe the tests you ran and how to reproduce them:

- [ ] Unit tests added/updated
- [ ] Integration tests added/updated
- [ ] Manual testing performed
- [ ] All tests passing

**Test Coverage:**
- Backend: X%
- Frontend: Y%

## Screenshots (if applicable)

Add screenshots or GIFs demonstrating the changes.

## Checklist

- [ ] My code follows the project's code style guidelines
- [ ] I have performed a self-review of my code
- [ ] I have commented my code, particularly in hard-to-understand areas
- [ ] I have made corresponding changes to the documentation
- [ ] My changes generate no new warnings
- [ ] I have added tests that prove my fix is effective or that my feature works
- [ ] New and existing unit tests pass locally with my changes
- [ ] Any dependent changes have been merged and published

## Additional Notes

Any additional information that reviewers should know.
```

### Review Process

1. **Automated Checks**: CI/CD pipeline runs tests and linters
2. **Code Review**: At least one maintainer reviews the code
3. **Address Feedback**: Make requested changes and push updates
4. **Approval**: Once approved, a maintainer will merge the PR

### After Merge

1. **Delete your branch**:
   ```bash
   git branch -d feature/your-feature-name
   git push origin --delete feature/your-feature-name
   ```

2. **Update your local main**:
   ```bash
   git checkout main
   git pull upstream main
   ```

---

## Testing Guidelines

### Test Coverage Requirements

| Layer | Minimum Coverage | Test Types |
|-------|-----------------|------------|
| Domain | 80% | Unit + Property-based |
| Application | 70% | Unit + Integration |
| Infrastructure | 60% | Integration |
| Presentation | 70% | Integration + E2E |
| Frontend | 70% | Component + E2E |

### Backend Testing

#### Unit Tests

Test domain entities and business logic in isolation:

```python
# tests/unit/domain/test_workflow.py
import pytest
from uuid import uuid4
from src.domain.entities.workflow import Workflow, Node, NodeType

def test_workflow_validation_requires_start_node():
    """Workflow must have exactly one start node"""
    workflow = Workflow(
        id=uuid4(),
        tenant_id=uuid4(),
        name="Test Workflow",
        nodes=[],  # No start node
        edges=[]
    )
    
    errors = workflow.validate()
    assert "must have exactly one start node" in errors[0]

def test_workflow_detects_cycles():
    """Workflow validation detects circular dependencies"""
    # Create workflow with cycle
    workflow = create_workflow_with_cycle()
    
    errors = workflow.validate()
    assert any("cycle" in error.lower() for error in errors)
```

#### Integration Tests

Test use cases with real database:

```python
# tests/integration/test_create_workflow.py
import pytest
from src.application.use_cases.create_workflow import CreateWorkflowUseCase
from src.application.dtos.workflow_dto import CreateWorkflowDTO

@pytest.mark.asyncio
async def test_create_workflow_success(db_session, test_tenant, test_user):
    """Successfully create workflow with valid data"""
    repository = WorkflowRepositoryImpl(db_session)
    use_case = CreateWorkflowUseCase(repository)
    
    dto = CreateWorkflowDTO(
        name="Test Workflow",
        nodes=[...],
        edges=[...]
    )
    
    workflow = await use_case.execute(dto, test_user.id, test_tenant.id)
    
    assert workflow.id is not None
    assert workflow.name == "Test Workflow"
    assert workflow.tenant_id == test_tenant.id
```

#### Property-Based Tests

Test universal properties with Hypothesis:

```python
# tests/property/test_workflow_parser.py
from hypothesis import given, strategies as st
from src.domain.services.workflow_parser import WorkflowParser
from src.domain.services.workflow_pretty_printer import WorkflowPrettyPrinter

@given(st.builds(Workflow))
def test_workflow_round_trip_preserves_structure(workflow: Workflow):
    """Parsing → pretty-printing → parsing preserves workflow structure"""
    parser = WorkflowParser()
    printer = WorkflowPrettyPrinter()
    
    # Serialize
    json_str = parser.to_json(workflow)
    
    # Format
    formatted = printer.format(json_str)
    
    # Parse again
    parsed = parser.from_json(formatted)
    
    # Verify equivalence
    assert parsed.nodes == workflow.nodes
    assert parsed.edges == workflow.edges
```

#### Running Backend Tests

```bash
cd backend

# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html --cov-report=term

# Run specific test file
pytest tests/unit/domain/test_workflow.py -v

# Run tests matching pattern
pytest -k "test_workflow" -v

# Run property-based tests with statistics
pytest tests/property/ -v --hypothesis-show-statistics

# Run with specific markers
pytest -m "integration" -v
```

### Frontend Testing

#### Component Tests

Test React components with React Testing Library:

```typescript
// features/workflows/components/__tests__/WorkflowBuilder.test.tsx
import { render, screen, fireEvent } from '@testing-library/react';
import { WorkflowBuilder } from '../WorkflowBuilder';

describe('WorkflowBuilder', () => {
  it('renders workflow canvas', () => {
    render(<WorkflowBuilder workflowId="test-id" />);
    
    expect(screen.getByRole('region', { name: /workflow canvas/i })).toBeInTheDocument();
  });
  
  it('adds node when dragged from palette', async () => {
    const { container } = render(<WorkflowBuilder workflowId="test-id" />);
    
    const clickNode = screen.getByText('Click');
    const canvas = container.querySelector('.react-flow');
    
    // Simulate drag and drop
    fireEvent.dragStart(clickNode);
    fireEvent.drop(canvas!);
    
    expect(screen.getByText(/click node/i)).toBeInTheDocument();
  });
});
```

#### E2E Tests

Test complete user flows with Playwright:

```typescript
// e2e/workflows.spec.ts
import { test, expect } from '@playwright/test';

test.describe('Workflow Creation', () => {
  test('user can create and save workflow', async ({ page }) => {
    // Login
    await page.goto('/login');
    await page.fill('[name="email"]', 'test@example.com');
    await page.fill('[name="password"]', 'password123');
    await page.click('button[type="submit"]');
    
    // Navigate to workflows
    await page.goto('/workflows/new');
    
    // Create workflow
    await page.fill('[name="name"]', 'Test Workflow');
    await page.click('text=Click Node');
    await page.click('.workflow-canvas');
    
    // Save
    await page.click('text=Save');
    
    // Verify success
    await expect(page.locator('text=Workflow saved')).toBeVisible();
  });
});
```

#### Running Frontend Tests

```bash
cd frontend

# Run unit tests
pnpm test

# Run with coverage
pnpm test:coverage

# Run E2E tests
pnpm test:e2e

# Run E2E in headed mode
pnpm test:e2e --headed

# Run specific test file
pnpm test WorkflowBuilder.test.tsx
```

### Test Fixtures

Use pytest fixtures for backend tests:

```python
# tests/conftest.py
import pytest
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from src.infrastructure.database.session import get_session

@pytest.fixture
async def db_session():
    """Provide test database session"""
    engine = create_async_engine("postgresql+asyncpg://test:test@localhost/test_db")
    async with AsyncSession(engine) as session:
        yield session
        await session.rollback()

@pytest.fixture
def test_tenant(db_session):
    """Create test tenant"""
    tenant = Tenant(id=uuid4(), name="Test Tenant", slug="test-tenant")
    db_session.add(tenant)
    await db_session.commit()
    return tenant
```

---

## Architecture Guidelines

### Clean Architecture Principles

1. **Dependency Rule**: Dependencies point inward
   - Domain layer has no external dependencies
   - Application layer depends only on domain
   - Infrastructure implements domain interfaces
   - Presentation depends on application

2. **Layer Responsibilities**:
   - **Domain**: Business entities and rules
   - **Application**: Use cases and orchestration
   - **Infrastructure**: External integrations
   - **Presentation**: HTTP/API concerns

3. **Interface Segregation**: Define small, focused interfaces

4. **Dependency Inversion**: Depend on abstractions, not concretions

### Feature Organization

Organize code by feature, not by technical layer:

```
features/
└── workflows/
    ├── domain/
    ├── application/
    ├── infrastructure/
    └── presentation/
```

### Multi-Tenancy

Always consider multi-tenancy:

1. **Database**: Include `tenant_id` in all tables
2. **Repositories**: Filter by `tenant_id` automatically
3. **API**: Extract `tenant_id` from JWT
4. **Execution**: Isolate browser contexts per tenant

### Adding New Features

1. Create feature directory under `src/features/`
2. Implement domain entities and business rules
3. Define repository interfaces
4. Create use cases in application layer
5. Implement repositories in infrastructure
6. Add API endpoints in presentation
7. Write tests for all layers

---

## Documentation

### Code Documentation

1. **Python Docstrings**: Use Google-style docstrings
2. **TypeScript JSDoc**: Document complex functions and components
3. **README Files**: Add README.md in feature directories
4. **Architecture Docs**: Update ARCHITECTURE.md for significant changes

### API Documentation

- FastAPI automatically generates OpenAPI docs
- Add docstrings to all endpoints
- Include request/response examples
- Document error responses

### Updating Documentation

When making changes, update:

- `README.md` - If adding major features
- `ARCHITECTURE.md` - If changing architecture
- `CONTRIBUTING.md` - If changing development process
- Feature-specific docs in `docs/` directory

---

## Getting Help

### Resources

- **Documentation**: [README.md](./README.md), [ARCHITECTURE.md](./ARCHITECTURE.md)
- **API Docs**: http://localhost:8000/docs (when running locally)
- **Issues**: [GitHub Issues](https://github.com/yourusername/autorpa-studio/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/autorpa-studio/discussions)

### Asking Questions

1. **Check existing documentation** first
2. **Search existing issues** for similar questions
3. **Create a new discussion** for general questions
4. **Create an issue** for bugs or feature requests

### Reporting Bugs

When reporting bugs, include:

- Clear description of the issue
- Steps to reproduce
- Expected vs actual behavior
- Environment details (OS, Python/Node version, Docker version)
- Relevant logs or error messages
- Screenshots if applicable

### Suggesting Features

When suggesting features:

- Describe the problem you're trying to solve
- Explain your proposed solution
- Consider alternative approaches
- Discuss potential impact on existing features

---

## License

By contributing to AutoRPA Studio, you agree that your contributions will be licensed under the MIT License.

---

## Thank You!

Thank you for contributing to AutoRPA Studio! Your efforts help make this project better for everyone.

**Happy coding! 🚀**
