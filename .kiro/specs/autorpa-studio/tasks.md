# Implementation Plan: AutoRPA Studio - Phase 1

## Overview

This implementation plan covers **Phase 1: Foundation and Infrastructure** (Weeks 1-2) of the AutoRPA Studio project. The goal is to establish a solid foundation with monorepo structure, Clean Architecture backend, JWT authentication with RBAC, multi-tenancy support, and complete Docker infrastructure.

**Success Criteria for Phase 1:**
- ✅ `docker-compose up` starts the entire environment
- ✅ Frontend accessible at http://localhost:3000
- ✅ Backend accessible at http://localhost:8000
- ✅ Users can register, login, and receive JWT tokens
- ✅ Multi-tenancy works (data isolated between tenants)
- ✅ Tests passing with >80% coverage in auth module

---

## Tasks

### 1. Setup Monorepo Structure and Base Configuration

- [x] 1.1 Initialize monorepo with pnpm workspaces
  - Create root `package.json` with workspace configuration
  - Create `pnpm-workspace.yaml` defining workspace packages
  - Initialize Git repository with `.gitignore` for Node.js and Python
  - Create root `README.md` with project overview and setup instructions
  - _Requirements: 16.1, 16.2, 17.1, 20.1_

- [x] 1.2 Setup backend Python project structure
  - Create `backend/` directory with Poetry configuration (`pyproject.toml`)
  - Define Python dependencies: FastAPI, SQLAlchemy, Pydantic, pytest, bcrypt, python-jose
  - Create Clean Architecture folder structure: `src/domain/`, `src/application/`, `src/infrastructure/`, `src/presentation/`
  - Create feature modules: `src/features/auth/`, `src/features/workflows/`, `src/features/executions/`
  - Setup Python 3.12 virtual environment
  - _Requirements: 17.1, 17.2, 17.3, 17.4_

- [x] 1.3 Setup frontend Next.js 15 project
  - Initialize Next.js 15 with TypeScript using `create-next-app`
  - Install core dependencies: React 19, Tailwind CSS, shadcn/ui, React Flow, Zod, Framer Motion
  - Configure `tsconfig.json` with path aliases (`@/components`, `@/features`, `@/lib`)
  - Create feature-first folder structure: `src/features/auth/`, `src/features/workflows/`, `src/features/executions/`
  - Setup Tailwind CSS with custom theme configuration
  - Install and configure Framer Motion for animations
  - _Requirements: 17.6, 17.7, 19.1, 19.3, 19.4_

- [x] 1.4 Configure environment variables and secrets management
  - Create `.env.example` files for backend and frontend with all required variables
  - Document environment variables: `DATABASE_URL`, `REDIS_URL`, `JWT_SECRET`, `JWT_ALGORITHM`, `FRONTEND_URL`, `BACKEND_URL`
  - Create `.env` files (gitignored) for local development
  - Setup environment variable validation using Pydantic Settings (backend) and Zod (frontend)
  - _Requirements: 16.8, 20.9_

### 2. Database Setup with PostgreSQL and Migrations

- [x] 2.1 Setup PostgreSQL with SQLAlchemy and Alembic
  - Install SQLAlchemy 2.0 and Alembic for migrations
  - Create `backend/src/infrastructure/database/` module
  - Configure SQLAlchemy engine with async support (asyncpg driver)
  - Create `alembic.ini` and `alembic/env.py` for migration management
  - Create database connection factory with dependency injection
  - _Requirements: 16.2, 17.8_

- [x] 2.2 Create database models for multi-tenant architecture
  - Create `tenants` table model with fields: id, name, slug, is_active, settings, max_concurrent_executions, created_at, updated_at
  - Create `users` table model with fields: id, tenant_id, email, hashed_password, full_name, role, is_active, created_at, last_login
  - Add foreign key constraints and indexes for tenant_id
  - Create Alembic migration for tenants and users tables
  - _Requirements: 1.6, 1.7, 17.2_

- [x] 2.3 Create initial database migration and seed data
  - Run Alembic migration to create tables
  - Create seed script to insert default tenant and admin user
  - Verify database schema with `psql` or database client
  - _Requirements: 16.2_

### 3. Authentication Service with JWT and RBAC

- [x] 3.1 Implement domain entities for auth
  - Create `backend/src/features/auth/domain/entities/user.py` with User entity
  - Create `backend/src/features/auth/domain/entities/tenant.py` with Tenant entity
  - Create `backend/src/features/auth/domain/value_objects/user_role.py` with UserRole enum (ADMIN, DEVELOPER, VIEWER)
  - Implement `User.has_permission()` method for RBAC logic
  - _Requirements: 1.4, 17.1, 17.5_

- [x] 3.2 Implement password hashing and JWT service
  - Create `backend/src/features/auth/infrastructure/services/password_service.py` with bcrypt hashing (salt factor 12)
  - Create `backend/src/features/auth/infrastructure/services/jwt_service.py` for token generation and validation
  - Implement `create_access_token()` with 15-minute expiration
  - Implement `create_refresh_token()` with 7-day expiration
  - Implement `verify_token()` for JWT validation
  - _Requirements: 1.1, 1.8, 1.9_

- [ ]* 3.3 Write unit tests for password and JWT services
  - Test password hashing and verification
  - Test JWT token creation with correct claims (tenant_id, user_id, role)
  - Test JWT token validation and expiration
  - Test refresh token flow
  - Achieve >80% code coverage
  - _Requirements: 18.1, 18.7_

- [x] 3.4 Implement user repository with multi-tenant filtering
  - Create `backend/src/features/auth/domain/repositories/user_repository.py` interface
  - Create `backend/src/features/auth/infrastructure/repositories/user_repository_impl.py` implementation
  - Implement methods: `create()`, `get_by_email()`, `get_by_id()`, `list_by_tenant()`
  - Ensure all queries filter by tenant_id for data isolation
  - _Requirements: 1.6, 1.7, 17.4_

- [x] 3.5 Implement authentication use cases
  - Create `backend/src/features/auth/application/use_cases/register.py` for user registration
  - Create `backend/src/features/auth/application/use_cases/login.py` for user login
  - Create `backend/src/features/auth/application/use_cases/refresh_token.py` for token refresh
  - Implement validation: email format, password strength, duplicate email check
  - _Requirements: 1.1, 1.2, 1.8_

- [ ]* 3.6 Write integration tests for auth use cases
  - Test user registration flow with valid and invalid data
  - Test login flow with correct and incorrect credentials
  - Test refresh token flow
  - Test multi-tenant isolation (user from tenant A cannot access tenant B data)
  - _Requirements: 18.2, 18.7_

- [x] 3.7 Create FastAPI auth endpoints
  - Create `backend/src/features/auth/presentation/routers/auth_router.py`
  - Implement `POST /auth/register` endpoint
  - Implement `POST /auth/login` endpoint returning access_token and refresh_token
  - Implement `POST /auth/refresh` endpoint
  - Implement `GET /auth/me` endpoint to get current user info
  - _Requirements: 1.1, 1.2, 1.3_

- [x] 3.8 Implement JWT authentication middleware
  - Create `backend/src/presentation/middleware/auth_middleware.py`
  - Implement `get_current_user()` dependency that validates JWT and extracts user
  - Implement `require_role()` dependency factory for RBAC checks
  - Return 401 for invalid/expired tokens
  - Return 403 for insufficient permissions
  - _Requirements: 1.3, 1.4, 1.5_

- [ ]* 3.9 Write security tests for authentication
  - Test authentication with invalid JWT tokens
  - Test authentication with expired tokens
  - Test RBAC: viewer cannot execute write operations
  - Test RBAC: developer cannot manage users
  - Test RBAC: admin has all permissions
  - _Requirements: 18.7_

### 4. Multi-Tenancy Implementation

- [x] 4.1 Implement tenant repository and service
  - Create `backend/src/features/auth/domain/repositories/tenant_repository.py` interface
  - Create `backend/src/features/auth/infrastructure/repositories/tenant_repository_impl.py`
  - Implement methods: `create()`, `get_by_id()`, `get_by_slug()`, `update()`
  - _Requirements: 1.6, 17.4_

- [x] 4.2 Create tenant context middleware
  - Create `backend/src/presentation/middleware/tenant_middleware.py`
  - Extract tenant_id from JWT token and inject into request context
  - Ensure all database queries automatically filter by tenant_id
  - _Requirements: 1.7_

- [x] 4.3 Implement tenant isolation in database queries
  - Create base repository class with automatic tenant filtering
  - Update all repository implementations to extend base repository
  - Add tenant_id validation in all create/update operations
  - _Requirements: 1.6, 1.7_

- [ ]* 4.4 Write integration tests for multi-tenancy
  - Test data isolation: user from tenant A cannot see tenant B workflows
  - Test data isolation: user from tenant A cannot execute tenant B robots
  - Test tenant creation and user assignment
  - _Requirements: 18.2_

### 5. Docker Compose Infrastructure

- [x] 5.1 Create Dockerfile for backend
  - Create `backend/Dockerfile` with Python 3.12 base image
  - Install Poetry and project dependencies
  - Configure health check endpoint `/health`
  - Expose port 8000
  - _Requirements: 16.1, 16.2, 16.7_

- [x] 5.2 Create Dockerfile for frontend
  - Create `frontend/Dockerfile` with Node.js 20 base image
  - Install pnpm and project dependencies
  - Build Next.js production bundle
  - Expose port 3000
  - _Requirements: 16.1, 16.2_

- [x] 5.3 Create docker-compose.yml with all services
  - Define services: `frontend`, `backend`, `postgres`, `redis`
  - Configure PostgreSQL with persistent volume and health check
  - Configure Redis with persistent volume and health check
  - Configure backend with `depends_on` waiting for postgres and redis health
  - Configure frontend with `depends_on` waiting for backend
  - Map ports: frontend (3000), backend (8000), postgres (5432), redis (6379)
  - _Requirements: 16.1, 16.2, 16.3, 16.4, 16.5, 16.6, 16.7, 16.9_

- [x] 5.4 Create docker-compose.dev.yml for development
  - Configure hot-reload for backend (mount source code as volume)
  - Configure hot-reload for frontend (mount source code as volume)
  - Expose additional ports for debugging
  - _Requirements: 16.1_

- [x] 5.5 Test complete Docker environment
  - Run `docker-compose up` and verify all services start successfully
  - Verify frontend accessible at http://localhost:3000
  - Verify backend accessible at http://localhost:8000
  - Verify backend API docs at http://localhost:8000/docs
  - Test database connection from backend
  - Test Redis connection from backend
  - _Requirements: 16.3, 16.4, 16.5, 16.10_

### 6. Frontend Base Setup with Design System

- [x] 6.1 Setup shadcn/ui components library
  - Initialize shadcn/ui with `npx shadcn-ui@latest init`
  - Install core components: Button, Input, Card, Dialog, Toast, Dropdown, Tabs
  - Configure theme with CSS variables for light and dark mode
  - Create `src/components/ui/` directory with shadcn components
  - _Requirements: 19.1, 19.2, 19.3_

- [x] 6.2 Implement dark mode toggle
  - Install `next-themes` for theme management
  - Create `ThemeProvider` component wrapping the app
  - Create `ThemeToggle` component with sun/moon icon
  - Persist theme preference in localStorage
  - _Requirements: 19.2_

- [x] 6.3 Create base layout components with glassmorphism
  - Create `src/components/layout/AppLayout.tsx` with sidebar and header
  - Create `src/components/layout/Sidebar.tsx` with navigation menu using glassmorphism effect (backdrop-blur, semi-transparent background)
  - Create `src/components/layout/Header.tsx` with user menu and theme toggle, applying glassmorphism to header bar
  - Implement responsive design for mobile (375px), tablet (768px), and desktop (1920px)
  - Add subtle border glow effects on hover for navigation items
  - _Requirements: 19.5, 19.6, 19.7_

- [x] 6.4 Setup Tailwind CSS with custom configuration and glassmorphism utilities
  - Configure custom colors in `tailwind.config.ts` with primary, secondary, accent, and dark mode variants
  - Configure custom fonts: Inter/Geist for text, JetBrains Mono for code
  - Add glassmorphism utility classes: `.glass`, `.glass-card`, `.glass-panel` with backdrop-blur-md, bg-opacity, and border styles
  - Configure animations and transitions: fade-in, slide-in, scale-up
  - Add custom box-shadow utilities for depth and elevation
  - Configure responsive breakpoints: mobile (375px), tablet (768px), desktop (1920px)
  - _Requirements: 19.3, 19.5, 19.7, 19.10_

- [x] 6.5 Install and configure Framer Motion for animations
  - Install `framer-motion` package
  - Create animation variants in `src/lib/animations/variants.ts`: fadeIn, slideIn, scaleUp, stagger
  - Create reusable animated components: `AnimatedCard`, `AnimatedButton`, `AnimatedModal`
  - Configure page transition animations using Framer Motion's `AnimatePresence`
  - Add micro-interactions: button hover effects, card lift on hover, smooth page transitions
  - _Requirements: 19.4, 19.8_

- [x] 6.6 Create authentication pages with glassmorphism and animations
  - Create `src/app/(auth)/login/page.tsx` with login form in glassmorphic card
  - Create `src/app/(auth)/register/page.tsx` with registration form in glassmorphic card
  - Apply Framer Motion animations: fade-in on page load, slide-in for form fields
  - Implement form validation with Zod and react-hook-form
  - Add loading states with animated spinner and skeleton loaders
  - Add error handling with animated toast notifications (slide-in from top)
  - Add success animations: checkmark animation on successful login/register
  - _Requirements: 17.10, 19.4, 19.5, 19.8_

- [x] 6.7 Implement API client and auth context
  - Create `src/lib/api/client.ts` with axios instance
  - Configure axios interceptors for JWT token injection
  - Create `src/features/auth/context/AuthContext.tsx` for auth state management
  - Implement `useAuth()` hook for accessing auth state
  - Store JWT tokens in httpOnly cookies or localStorage
  - _Requirements: 1.1, 1.2, 1.3_

- [x] 6.8 Create protected route wrapper with loading animations
  - Create `src/components/auth/ProtectedRoute.tsx` component
  - Redirect unauthenticated users to login page with fade-out animation
  - Implement role-based access control for routes
  - Show animated loading state (skeleton + spinner) while checking authentication
  - Add Framer Motion page transitions between routes
  - _Requirements: 1.4, 1.5, 19.4, 19.8_

- [ ]* 6.9 Write component tests for auth pages
  - Test login form validation and submission
  - Test registration form validation and submission
  - Test protected route redirection
  - Test auth context state management
  - _Requirements: 18.4_

### 7. Backend API Foundation

- [x] 7.1 Setup FastAPI application with middleware
  - Create `backend/src/main.py` with FastAPI app initialization
  - Configure CORS middleware allowing frontend origin
  - Configure logging middleware with structured JSON logs
  - Configure exception handlers for validation errors and HTTP exceptions
  - _Requirements: 15.1, 15.2_

- [x] 7.2 Implement dependency injection container
  - Create `backend/src/presentation/dependencies/container.py`
  - Register repositories, services, and use cases
  - Implement factory functions for dependency injection
  - _Requirements: 17.8_

- [x] 7.3 Create health check and monitoring endpoints
  - Implement `GET /health` endpoint checking database and Redis connectivity
  - Implement `GET /metrics` endpoint with basic metrics (uptime, request count)
  - _Requirements: 16.7_

- [x] 7.4 Setup structured logging
  - Configure Python logging with JSON formatter
  - Include tenant_id, user_id, request_id in all logs
  - Configure log levels: DEBUG for development, INFO for production
  - _Requirements: 15.1, 15.2, 15.3, 15.10_

- [x] 7.5 Implement request/response logging middleware
  - Log all incoming requests with method, path, user_id, tenant_id
  - Log all responses with status code and duration
  - Sanitize sensitive data (passwords, tokens) from logs
  - _Requirements: 15.1, 15.2, 15.10_

### 8. Testing Infrastructure

- [x] 8.1 Setup pytest with fixtures and configuration
  - Create `backend/pytest.ini` with test configuration
  - Create `backend/tests/conftest.py` with shared fixtures
  - Implement database fixture with test database creation/cleanup
  - Implement authenticated client fixture for API tests
  - _Requirements: 18.3_

- [x] 8.2 Setup test database with Docker
  - Create separate PostgreSQL container for tests in docker-compose.test.yml
  - Configure test database to reset between test runs
  - _Requirements: 18.3_

- [x] 8.3 Setup frontend testing with React Testing Library
  - Install @testing-library/react and @testing-library/jest-dom
  - Create `frontend/jest.config.js` with Next.js preset
  - Create test utilities for rendering with providers (AuthContext, ThemeProvider)
  - _Requirements: 18.4_

- [x] 8.4 Setup code coverage reporting
  - Configure pytest-cov for backend coverage reports
  - Configure Jest coverage for frontend
  - Set minimum coverage threshold to 80%
  - _Requirements: 18.1, 18.10_

### 9. Documentation and Developer Experience

- [x] 9.1 Create comprehensive README.md
  - Add project description and key features
  - Add technology stack section
  - Add setup instructions for local development
  - Add Docker setup instructions
  - Add screenshots or architecture diagrams
  - _Requirements: 20.1_

- [x] 9.2 Create ARCHITECTURE.md
  - Document Clean Architecture layers and responsibilities
  - Document feature-first organization
  - Document multi-tenancy implementation
  - Add Mermaid diagrams for architecture visualization
  - _Requirements: 20.3, 20.10_

- [x] 9.3 Setup OpenAPI documentation
  - Configure FastAPI to generate OpenAPI schema
  - Add docstrings to all API endpoints
  - Verify API docs accessible at http://localhost:8000/docs
  - _Requirements: 20.5_

- [x] 9.4 Create CONTRIBUTING.md
  - Add code style guidelines (Black, Ruff for Python; Prettier, ESLint for TypeScript)
  - Add commit message conventions
  - Add pull request template
  - Add testing guidelines
  - _Requirements: 20.2_

- [x] 9.5 Setup code formatting and linting
  - Configure Black and Ruff for Python backend
  - Configure Prettier and ESLint for TypeScript frontend
  - Add pre-commit hooks with husky
  - _Requirements: 20.2_

### 10. Final Integration and Validation

- [x] 10.1 End-to-end test of authentication flow
  - Start entire environment with `docker-compose up`
  - Register new user via frontend
  - Login with registered user
  - Verify JWT token in browser DevTools
  - Access protected route and verify authentication
  - Test logout functionality
  - _Requirements: 1.1, 1.2, 1.3, 16.3, 16.4, 16.5_

- [x] 10.2 Validate multi-tenancy isolation
  - Create two tenants with separate users
  - Login as user from tenant A
  - Verify user cannot access tenant B data
  - Login as user from tenant B
  - Verify user cannot access tenant A data
  - _Requirements: 1.6, 1.7_

- [x] 10.3 Validate RBAC permissions
  - Create users with different roles: admin, developer, viewer
  - Test admin can access all features
  - Test developer can create/edit but not manage users
  - Test viewer can only read data
  - _Requirements: 1.4, 1.5_

- [x] 10.4 Run complete test suite
  - Run backend tests: `cd backend && pytest --cov`
  - Verify >80% code coverage for auth module
  - Run frontend tests: `cd frontend && npm test`
  - Fix any failing tests
  - _Requirements: 18.1, 18.2, 18.3, 18.4_

- [x] 10.5 Performance and security validation
  - Test JWT token expiration and refresh flow
  - Test password hashing performance (should be <500ms)
  - Verify HTTPS in production configuration
  - Verify environment variables are not exposed in frontend
  - _Requirements: 1.8, 1.9_

- [ ] 10.6 Final checkpoint - Phase 1 complete
  - Ensure all tests pass with >80% coverage
  - Ensure `docker-compose up` starts all services successfully
  - Ensure frontend and backend are accessible
  - Ensure authentication and multi-tenancy work correctly
  - Ask the user if questions arise or if ready to proceed to Phase 2

---

## Notes

- **Tasks marked with `*` are optional** and can be skipped for faster MVP delivery
- **Each task references specific requirements** for traceability back to requirements.md
- **Checkpoints ensure incremental validation** at key milestones
- **Phase 1 focuses on foundation** - no workflow builder or execution engine yet
- **All code should follow Clean Architecture** principles with clear separation of concerns
- **Multi-tenancy is critical** - every database query must filter by tenant_id
- **Security is paramount** - JWT tokens, password hashing, and RBAC must be implemented correctly

---

## Technology Stack Summary

**Backend:**
- Python 3.12
- FastAPI (async web framework)
- SQLAlchemy 2.0 (ORM with async support)
- Alembic (database migrations)
- Pydantic (data validation)
- pytest (testing)
- bcrypt (password hashing)
- python-jose (JWT tokens)

**Frontend:**
- Next.js 15 (React framework)
- TypeScript
- Tailwind CSS (styling with custom glassmorphism utilities)
- shadcn/ui (component library)
- Framer Motion (animations and transitions)
- React Hook Form + Zod (form validation)
- axios (HTTP client)
- next-themes (dark mode)

**Infrastructure:**
- PostgreSQL (database)
- Redis (cache and queue)
- Docker + Docker Compose
- pnpm (package manager)

**Development Tools:**
- Black + Ruff (Python linting)
- Prettier + ESLint (TypeScript linting)
- pytest-cov (code coverage)
- Husky (pre-commit hooks)
