# AutoRPA Studio

**AutoRPA Studio** is a professional Robotic Process Automation (RPA) platform with integrated artificial intelligence. The system enables users to create, execute, and monitor automation robots through a modern visual low-code interface, combined with AI agents that make intelligent decisions during execution.

## 🚀 Key Features

- **Visual Workflow Builder**: Drag-and-drop interface using React Flow for creating complex automations without code
- **Recording Mode**: Automatic capture of user actions to generate workflows
- **AI Agent**: Create workflows via natural language using LangGraph/CrewAI
- **Document Intelligence**: Smart data extraction from PDFs, Excel, and images using multimodal LLM
- **Browser Automation**: Reliable browser automation using Playwright
- **Multi-Tenant Architecture**: Complete data isolation between organizations with JWT authentication and RBAC
- **Real-Time Monitoring**: Dashboard with metrics, logs, and execution screenshots
- **Integrations**: WhatsApp Business API, Excel operations, legacy web systems

## 🛠️ Technology Stack

### Frontend
- **Next.js 15** - React framework with App Router
- **TypeScript** - Type-safe development
- **Tailwind CSS** - Utility-first styling with custom glassmorphism utilities
- **shadcn/ui** - High-quality component library
- **Framer Motion** - Smooth animations and transitions
- **React Flow** - Visual workflow builder
- **React Hook Form + Zod** - Form validation

### Backend
- **Python 3.12** - Modern Python with type hints
- **FastAPI** - High-performance async web framework
- **SQLAlchemy 2.0** - ORM with async support
- **Alembic** - Database migrations
- **Pydantic** - Data validation
- **pytest** - Testing framework
- **bcrypt** - Password hashing
- **python-jose** - JWT tokens

### Automation & AI
- **Playwright** - Browser automation
- **LangGraph/CrewAI** - AI agent orchestration
- **Claude/Gemini** - Multimodal LLM for vision and decisions

### Infrastructure
- **PostgreSQL** - Primary database
- **Redis** - Cache and job queue
- **Docker + Docker Compose** - Containerization
- **pnpm** - Fast, disk space efficient package manager

## 📋 Prerequisites

Before you begin, ensure you have the following installed:

- **Node.js** >= 20.0.0
- **pnpm** >= 8.0.0
- **Python** >= 3.12
- **Poetry** (Python package manager)
- **Docker** and **Docker Compose**
- **Git**

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone <repository-url>
cd autorpa-studio
```

### 2. Install Dependencies

```bash
# Install root dependencies
pnpm install

# Install frontend dependencies
cd frontend
pnpm install

# Install backend dependencies
cd ../backend
poetry install
```

### 3. Setup Environment Variables

```bash
# Copy example environment files
cp .env.example .env
cp frontend/.env.example frontend/.env.local
cp backend/.env.example backend/.env
```

Edit the `.env` files with your configuration:

**Backend `.env`:**
```env
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/autorpa
REDIS_URL=redis://localhost:6379/0
JWT_SECRET=your-secret-key-change-in-production
JWT_ALGORITHM=HS256
FRONTEND_URL=http://localhost:3000
```

**Frontend `.env.local`:**
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000/ws
```

### 4. Start with Docker Compose (Recommended)

```bash
# Start all services (frontend, backend, postgres, redis)
docker-compose up -d

# View logs
docker-compose logs -f

# Stop all services
docker-compose down
```

The application will be available at:
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

### 5. Manual Development Setup (Alternative)

If you prefer to run services individually:

```bash
# Terminal 1: Start PostgreSQL and Redis
docker-compose up postgres redis

# Terminal 2: Start backend
cd backend
poetry run uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

# Terminal 3: Start frontend
cd frontend
pnpm dev
```

## 📁 Project Structure

```
autorpa-studio/
├── frontend/                 # Next.js 15 frontend application
│   ├── src/
│   │   ├── app/             # Next.js App Router
│   │   ├── features/        # Feature modules (auth, workflows, executions)
│   │   ├── components/      # Shared components
│   │   └── lib/             # Utilities and API client
│   └── package.json
│
├── backend/                  # FastAPI backend application
│   ├── src/
│   │   ├── domain/          # Domain entities and business logic
│   │   ├── application/     # Use cases and DTOs
│   │   ├── infrastructure/  # Database, external services
│   │   ├── presentation/    # API routes and middleware
│   │   └── features/        # Feature modules (auth, workflows, executions)
│   ├── tests/               # Test suite
│   ├── alembic/             # Database migrations
│   └── pyproject.toml
│
├── docker-compose.yml        # Docker services configuration
├── pnpm-workspace.yaml       # pnpm workspace configuration
├── package.json              # Root package.json
└── README.md                 # This file
```

## 🧪 Running Tests

### Backend Tests

```bash
cd backend

# Run all tests
poetry run pytest

# Run with coverage
poetry run pytest --cov=src --cov-report=html

# Run specific test file
poetry run pytest tests/test_auth.py
```

### Frontend Tests

```bash
cd frontend

# Run unit tests
pnpm test

# Run E2E tests
pnpm test:e2e

# Run with coverage
pnpm test:coverage
```

## 🔧 Development Commands

```bash
# Root level commands
pnpm dev              # Start all services in development mode
pnpm build            # Build all packages
pnpm test             # Run all tests
pnpm lint             # Lint all packages
pnpm format           # Format code with Prettier
pnpm clean            # Clean all build artifacts and node_modules

# Docker commands
pnpm docker:up        # Start Docker services
pnpm docker:down      # Stop Docker services
pnpm docker:logs      # View Docker logs
```

## 🏗️ Architecture

AutoRPA Studio follows **Clean Architecture** principles with clear separation of concerns:

### Backend Layers
1. **Domain Layer**: Business entities, value objects, and repository interfaces
2. **Application Layer**: Use cases and application logic
3. **Infrastructure Layer**: Database implementations, external services, adapters
4. **Presentation Layer**: API routes, request/response schemas, middleware

### Frontend Organization
- **Feature-First Structure**: Each feature (auth, workflows, executions) is self-contained
- **Shared Components**: Reusable UI components from shadcn/ui
- **API Client**: Centralized API communication with axios
- **State Management**: React Context for auth, Zustand for complex state

For detailed architecture documentation, see [ARCHITECTURE.md](./ARCHITECTURE.md).

## 🔐 Security

- **JWT Authentication**: Secure token-based authentication with refresh tokens
- **RBAC**: Role-based access control (Admin, Developer, Viewer)
- **Multi-Tenancy**: Complete data isolation between organizations
- **Password Hashing**: bcrypt with salt factor 12
- **Input Validation**: Pydantic (backend) and Zod (frontend)
- **SQL Injection Prevention**: SQLAlchemy ORM with parameterized queries

## 📚 Documentation

- [Architecture Documentation](./ARCHITECTURE.md)
- [API Documentation](http://localhost:8000/docs) (when running)
- [Contributing Guidelines](./CONTRIBUTING.md)
- [Deployment Guide](./DEPLOYMENT.md)

## 🤝 Contributing

We welcome contributions! Please see [CONTRIBUTING.md](./CONTRIBUTING.md) for guidelines.

### Code Style

- **Python**: Black formatter, Ruff linter
- **TypeScript**: Prettier formatter, ESLint linter
- **Commits**: Conventional Commits format

### Pre-commit Hooks

```bash
# Install pre-commit hooks
pnpm prepare
```

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](./LICENSE) file for details.

## 🙏 Acknowledgments

- [FastAPI](https://fastapi.tiangolo.com/) - Modern Python web framework
- [Next.js](https://nextjs.org/) - React framework
- [Playwright](https://playwright.dev/) - Browser automation
- [React Flow](https://reactflow.dev/) - Visual workflow builder
- [shadcn/ui](https://ui.shadcn.com/) - Component library

## 📧 Support

For questions and support, please open an issue on GitHub or contact the development team.

---

**Built with ❤️ by the AutoRPA Studio Team**
