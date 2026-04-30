# AutoRPA Studio Backend

Professional RPA Platform with AI Integration - Backend API

## Architecture

This backend follows **Clean Architecture** principles with **Feature-First** organization:

```
backend/
├── src/
│   ├── domain/              # Business entities and rules (framework-independent)
│   ├── application/         # Use cases and business logic
│   ├── infrastructure/      # External adapters (database, cache, APIs)
│   ├── presentation/        # API controllers and middleware
│   └── features/            # Feature modules (auth, workflows, executions)
```

## Technology Stack

- **Python 3.12**
- **FastAPI** - Modern async web framework
- **SQLAlchemy 2.0** - ORM with async support
- **Alembic** - Database migrations
- **PostgreSQL** - Primary database
- **Redis** - Cache and queue
- **Playwright** - Browser automation
- **LangChain/LangGraph** - AI agent orchestration
- **Poetry** - Dependency management

## Setup

### Prerequisites

- Python 3.12+
- Poetry
- PostgreSQL
- Redis

### Installation

1. Install dependencies:
```bash
cd backend
poetry install
```

2. Activate virtual environment:
```bash
poetry shell
```

3. Install Playwright browsers:
```bash
playwright install chromium
```

4. Setup environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

5. Run database migrations:
```bash
alembic upgrade head
```

### Development

Run the development server:
```bash
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

API documentation will be available at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Testing

Run tests with coverage:
```bash
pytest --cov=src --cov-report=html
```

### Code Quality

Format code:
```bash
black src tests
```

Lint code:
```bash
ruff check src tests
```

Type checking:
```bash
mypy src
```

## Project Structure

### Clean Architecture Layers

1. **Domain Layer** (`src/domain/`)
   - Entities: Core business objects
   - Value Objects: Immutable domain concepts
   - Repository Interfaces: Ports for data access
   - Domain Services: Business logic

2. **Application Layer** (`src/application/`)
   - Use Cases: Application-specific business rules
   - DTOs: Data transfer objects
   - Interfaces: External service contracts

3. **Infrastructure Layer** (`src/infrastructure/`)
   - Database: SQLAlchemy models and repositories
   - Cache: Redis adapter
   - External: Third-party API clients
   - Automation: Playwright adapter
   - Messaging: WebSocket implementation

4. **Presentation Layer** (`src/presentation/`)
   - API: FastAPI routers
   - Schemas: Request/response models
   - Middleware: Auth, CORS, logging
   - Dependencies: Dependency injection

### Feature Modules

Each feature is organized as an independent module:

- **auth**: Authentication and authorization (JWT, RBAC)
- **workflows**: Workflow management and validation
- **executions**: Execution engine and monitoring

## Environment Variables

Required environment variables (see `.env.example`):

```
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/autorpa
REDIS_URL=redis://localhost:6379/0
JWT_SECRET=your-secret-key
JWT_ALGORITHM=HS256
FRONTEND_URL=http://localhost:3000
```

## API Endpoints

### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/login` - Login and get JWT token
- `POST /auth/refresh` - Refresh access token
- `GET /auth/me` - Get current user info

### Workflows
- `GET /workflows` - List workflows
- `POST /workflows` - Create workflow
- `GET /workflows/{id}` - Get workflow details
- `PUT /workflows/{id}` - Update workflow
- `DELETE /workflows/{id}` - Delete workflow

### Executions
- `GET /executions` - List executions
- `POST /executions` - Start execution
- `GET /executions/{id}` - Get execution status
- `GET /executions/{id}/logs` - Get execution logs

## Contributing

See [CONTRIBUTING.md](../CONTRIBUTING.md) for development guidelines.

## License

Proprietary - All rights reserved
