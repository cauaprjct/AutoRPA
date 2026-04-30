# AutoRPA Studio - Architecture Documentation

## Table of Contents

1. [Overview](#overview)
2. [Architectural Principles](#architectural-principles)
3. [Clean Architecture Layers](#clean-architecture-layers)
4. [Feature-First Organization](#feature-first-organization)
5. [Multi-Tenancy Implementation](#multi-tenancy-implementation)
6. [Technology Stack](#technology-stack)
7. [System Architecture](#system-architecture)
8. [Data Flow](#data-flow)
9. [Security Architecture](#security-architecture)
10. [Deployment Architecture](#deployment-architecture)

---

## Overview

AutoRPA Studio is a professional Robotic Process Automation (RPA) platform with integrated artificial intelligence. The system enables users to create, execute, and monitor automation robots through a modern low-code visual interface, combined with AI agents that make intelligent decisions during execution.

### Core Capabilities

- **Visual Workflow Builder**: Drag-and-drop interface for creating complex automations
- **AI-Powered Execution**: Multimodal LLM integration for intelligent decision-making
- **Multi-Tenant Architecture**: Complete data isolation between organizations
- **Browser Automation**: Reliable web automation using Playwright
- **Document Intelligence**: Smart data extraction from PDFs, Excel, and images
- **Real-Time Monitoring**: Live execution tracking with WebSocket updates

### Design Philosophy

The architecture follows these core principles:

1. **Clean Architecture**: Clear separation of concerns across domain, application, infrastructure, and presentation layers
2. **Feature-First**: Vertical slicing by business capability for better modularity
3. **Multi-Tenancy**: Security-first design with tenant isolation at every layer
4. **Scalability**: Horizontal scaling through stateless services and queue-based execution
5. **Testability**: Dependency injection and interface-based design for comprehensive testing

---

## Architectural Principles

### 1. Clean Architecture

We follow Uncle Bob's Clean Architecture principles to maintain a maintainable, testable, and scalable codebase:

```mermaid
graph TB
    subgraph "Presentation Layer"
        API[FastAPI Routers]
        Schemas[Request/Response Schemas]
        Middleware[Middleware]
    end
    
    subgraph "Application Layer"
        UseCases[Use Cases]
        DTOs[DTOs]
        Interfaces[Service Interfaces]
    end
    
    subgraph "Domain Layer"
        Entities[Entities]
        ValueObjects[Value Objects]
        DomainServices[Domain Services]
        Repositories[Repository Interfaces]
    end
    
    subgraph "Infrastructure Layer"
        RepoImpl[Repository Implementations]
        Database[SQLAlchemy Models]
        External[External Services]
        Queue[Redis Queue]
    end
    
    API --> UseCases
    Schemas --> DTOs
    UseCases --> Entities
    UseCases --> Repositories
    Repositories --> RepoImpl
    RepoImpl --> Database
    UseCases --> Interfaces
    Interfaces --> External
```

**Key Principles:**

- **Dependency Rule**: Dependencies point inward. Domain layer has no external dependencies.
- **Interface Segregation**: Small, focused interfaces rather than large, monolithic ones.
- **Dependency Inversion**: High-level modules don't depend on low-level modules; both depend on abstractions.
- **Single Responsibility**: Each module has one reason to change.

### 2. Feature-First Organization

Instead of organizing by technical layers (controllers, services, repositories), we organize by business features:

```
src/features/
├── auth/           # Authentication & Authorization
├── workflows/      # Workflow Management
├── executions/     # Execution Engine
├── documents/      # Document Intelligence
└── ai_agent/       # AI Agent Services
```

**Benefits:**

- **Cohesion**: Related code stays together
- **Discoverability**: Easy to find feature-specific code
- **Team Autonomy**: Teams can own entire features
- **Modularity**: Features can be extracted into microservices if needed

### 3. Multi-Tenancy First

Every component is designed with multi-tenancy in mind:

- **Database Level**: All tables include `tenant_id` with automatic filtering
- **API Level**: JWT tokens contain `tenant_id` for request context
- **Execution Level**: Isolated browser contexts per tenant
- **Storage Level**: Separate file storage paths per tenant

---

## Clean Architecture Layers

### Domain Layer

The **Domain Layer** contains the core business logic and is completely independent of frameworks, databases, or external services.

```
domain/
├── entities/           # Business entities with behavior
│   ├── workflow.py
│   ├── node.py
│   ├── execution.py
│   ├── user.py
│   └── tenant.py
├── value_objects/      # Immutable value objects
│   ├── node_type.py
│   ├── user_role.py
│   └── execution_status.py
├── repositories/       # Repository interfaces (ports)
│   ├── workflow_repository.py
│   ├── execution_repository.py
│   └── user_repository.py
└── services/          # Domain services
    ├── workflow_parser.py
    ├── workflow_validator.py
    └── execution_engine.py
```

**Responsibilities:**

- Define business entities and their behavior
- Implement business rules and validation logic
- Define repository interfaces (ports)
- Contain no framework-specific code

**Example Entity:**

```python
@dataclass
class Workflow:
    id: UUID
    tenant_id: UUID
    name: str
    nodes: List[Node]
    edges: List[Edge]
    
    def validate(self) -> List[str]:
        """Business rule: Workflow must have exactly one start node"""
        errors = []
        start_nodes = [n for n in self.nodes if n.type == NodeType.START]
        if len(start_nodes) != 1:
            errors.append("Workflow must have exactly one start node")
        return errors
```

### Application Layer

The **Application Layer** orchestrates the flow of data between the domain and external layers.

```
application/
├── use_cases/          # Application use cases
│   ├── create_workflow.py
│   ├── execute_workflow.py
│   ├── login.py
│   └── register.py
├── dtos/              # Data Transfer Objects
│   ├── workflow_dto.py
│   ├── execution_dto.py
│   └── auth_dto.py
└── interfaces/        # External service interfaces
    ├── llm_service.py
    ├── storage_service.py
    └── notification_service.py
```

**Responsibilities:**

- Implement application-specific business rules
- Orchestrate domain entities and services
- Define DTOs for data transfer
- Define interfaces for external services

**Example Use Case:**

```python
@dataclass
class CreateWorkflowUseCase:
    workflow_repository: WorkflowRepository
    
    async def execute(self, dto: CreateWorkflowDTO, user_id: UUID, tenant_id: UUID) -> Workflow:
        # Create domain entity
        workflow = Workflow(
            id=uuid4(),
            tenant_id=tenant_id,
            name=dto.name,
            nodes=dto.nodes,
            edges=dto.edges,
            created_by=user_id
        )
        
        # Validate using domain logic
        errors = workflow.validate()
        if errors:
            raise ValidationError(errors)
        
        # Persist using repository
        return await self.workflow_repository.create(workflow)
```

### Infrastructure Layer

The **Infrastructure Layer** implements the interfaces defined by inner layers and handles external concerns.

```
infrastructure/
├── database/           # Database implementations
│   ├── models/        # SQLAlchemy models
│   ├── repositories/  # Repository implementations
│   └── session.py     # Database session management
├── cache/             # Redis cache
│   └── redis_client.py
├── external/          # External service adapters
│   ├── llm_client.py
│   ├── whatsapp_client.py
│   └── storage_client.py
├── automation/        # Browser automation
│   └── playwright_adapter.py
└── messaging/         # WebSocket
    └── websocket_manager.py
```

**Responsibilities:**

- Implement repository interfaces
- Handle database operations
- Integrate with external APIs
- Manage caching and queuing

**Example Repository Implementation:**

```python
class WorkflowRepositoryImpl(WorkflowRepository):
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create(self, workflow: Workflow) -> Workflow:
        # Convert domain entity to database model
        db_workflow = WorkflowModel(
            id=workflow.id,
            tenant_id=workflow.tenant_id,
            name=workflow.name,
            nodes=workflow.nodes,
            edges=workflow.edges
        )
        self.session.add(db_workflow)
        await self.session.commit()
        return workflow
```

### Presentation Layer

The **Presentation Layer** handles HTTP requests, authentication, and response formatting.

```
presentation/
├── api/               # FastAPI routers
│   ├── workflows.py
│   ├── executions.py
│   └── auth.py
├── schemas/           # Pydantic request/response schemas
│   ├── workflow_schemas.py
│   └── auth_schemas.py
├── dependencies/      # Dependency injection
│   └── container.py
└── middleware/        # Middleware
    ├── auth_middleware.py
    ├── tenant_middleware.py
    └── logging_middleware.py
```

**Responsibilities:**

- Handle HTTP requests and responses
- Validate input data
- Inject dependencies
- Apply middleware (auth, logging, CORS)

**Example Router:**

```python
@router.post("/workflows", response_model=WorkflowResponse)
async def create_workflow(
    data: CreateWorkflowRequest,
    current_user: User = Depends(get_current_user),
    use_case: CreateWorkflowUseCase = Depends(get_create_workflow_use_case)
):
    dto = CreateWorkflowDTO.from_request(data)
    workflow = await use_case.execute(dto, current_user.id, current_user.tenant_id)
    return WorkflowResponse.from_entity(workflow)
```

---

## Feature-First Organization

Each feature is organized as a self-contained vertical slice with all layers:

```
features/
└── workflows/
    ├── domain/
    │   ├── entities/
    │   │   ├── workflow.py
    │   │   └── node.py
    │   ├── repositories/
    │   │   └── workflow_repository.py
    │   └── services/
    │       └── workflow_parser.py
    ├── application/
    │   ├── use_cases/
    │   │   ├── create_workflow.py
    │   │   ├── update_workflow.py
    │   │   └── delete_workflow.py
    │   └── dtos/
    │       └── workflow_dto.py
    ├── infrastructure/
    │   └── repositories/
    │       └── workflow_repository_impl.py
    └── presentation/
        ├── routers/
        │   └── workflow_router.py
        └── schemas/
            └── workflow_schemas.py
```

### Feature: Authentication (`auth/`)

**Purpose**: Handle user authentication, authorization, and multi-tenant access control.

**Components:**
- **Entities**: User, Tenant
- **Value Objects**: UserRole (Admin, Developer, Viewer)
- **Use Cases**: Register, Login, RefreshToken, GetCurrentUser
- **Services**: PasswordService (bcrypt), JWTService
- **Repositories**: UserRepository, TenantRepository

### Feature: Workflows (`workflows/`)

**Purpose**: Manage workflow creation, validation, and storage.

**Components:**
- **Entities**: Workflow, Node, Edge
- **Value Objects**: NodeType
- **Use Cases**: CreateWorkflow, UpdateWorkflow, DeleteWorkflow, ListWorkflows
- **Services**: WorkflowParser, WorkflowValidator
- **Repositories**: WorkflowRepository

### Feature: Executions (`executions/`)

**Purpose**: Execute workflows and manage execution lifecycle.

**Components:**
- **Entities**: Execution, ExecutionLog
- **Value Objects**: ExecutionStatus
- **Use Cases**: StartExecution, GetExecutionStatus, CancelExecution
- **Services**: ExecutionEngine, BrowserAutomation
- **Repositories**: ExecutionRepository
- **Workers**: ExecutionWorker (background processing)

### Feature: Documents (`documents/`)

**Purpose**: Handle document upload and intelligent data extraction.

**Components:**
- **Entities**: Document
- **Use Cases**: UploadDocument, ExtractData
- **Services**: DocumentIntelligence, LLMService
- **Repositories**: DocumentRepository

### Feature: AI Agent (`ai_agent/`)

**Purpose**: Generate workflows from natural language descriptions.

**Components:**
- **Use Cases**: GenerateWorkflowFromText
- **Services**: AIAgentService, LangGraphService
- **External**: LLM API integration

---

## Multi-Tenancy Implementation

Multi-tenancy is implemented at every layer to ensure complete data isolation between organizations.

```mermaid
graph TB
    subgraph "Request Flow"
        Client[Client Request]
        JWT[JWT Token<br/>contains tenant_id]
        Middleware[Tenant Middleware]
        Context[Request Context<br/>tenant_id injected]
    end
    
    subgraph "Data Access"
        Repository[Repository]
        Query[SQL Query<br/>WHERE tenant_id = ?]
        Database[(PostgreSQL)]
    end
    
    subgraph "Execution Isolation"
        Worker[Execution Worker]
        BrowserContext[Isolated Browser Context]
        Storage[Tenant-Specific Storage]
    end
    
    Client --> JWT
    JWT --> Middleware
    Middleware --> Context
    Context --> Repository
    Repository --> Query
    Query --> Database
    Context --> Worker
    Worker --> BrowserContext
    Worker --> Storage
```

### Database Level

All tables include `tenant_id` with foreign key constraints:

```sql
CREATE TABLE workflows (
    id UUID PRIMARY KEY,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    name VARCHAR(255) NOT NULL,
    -- ... other fields
    CONSTRAINT fk_tenant FOREIGN KEY (tenant_id) REFERENCES tenants(id)
);

CREATE INDEX idx_workflows_tenant ON workflows(tenant_id);
```

### Repository Level

Base repository automatically filters by tenant:

```python
class BaseRepository:
    def __init__(self, session: AsyncSession, tenant_id: UUID):
        self.session = session
        self.tenant_id = tenant_id
    
    def _apply_tenant_filter(self, query):
        """Automatically add tenant_id filter to all queries"""
        return query.filter(Model.tenant_id == self.tenant_id)
    
    async def list_all(self):
        query = select(Model)
        query = self._apply_tenant_filter(query)
        result = await self.session.execute(query)
        return result.scalars().all()
```

### Middleware Level

Tenant context is extracted from JWT and injected into request:

```python
@app.middleware("http")
async def tenant_middleware(request: Request, call_next):
    # Extract tenant_id from JWT token
    token = request.headers.get("Authorization")
    payload = decode_jwt(token)
    tenant_id = payload.get("tenant_id")
    
    # Inject into request state
    request.state.tenant_id = tenant_id
    
    response = await call_next(request)
    return response
```

### Execution Level

Each tenant gets isolated browser contexts:

```python
class ExecutionEngine:
    async def execute(self, execution: Execution):
        # Create isolated browser context for tenant
        browser = await playwright.chromium.launch()
        context = await browser.new_context(
            storage_state=f"storage/{execution.tenant_id}/state.json"
        )
        
        # Execute workflow in isolated context
        page = await context.new_page()
        # ... execution logic
        
        await context.close()
        await browser.close()
```

### Storage Level

Files are stored in tenant-specific directories:

```python
def get_storage_path(tenant_id: UUID, filename: str) -> str:
    return f"storage/{tenant_id}/documents/{filename}"
```

---

## Technology Stack

### Backend

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Framework** | FastAPI | Async web framework with automatic OpenAPI docs |
| **Language** | Python 3.12 | Modern Python with type hints |
| **ORM** | SQLAlchemy 2.0 | Async ORM with type safety |
| **Migrations** | Alembic | Database schema versioning |
| **Validation** | Pydantic | Data validation and serialization |
| **Testing** | pytest | Unit and integration testing |
| **Auth** | python-jose | JWT token generation and validation |
| **Password** | bcrypt | Secure password hashing |
| **Browser** | Playwright | Reliable browser automation |
| **AI** | LangGraph/CrewAI | AI agent orchestration |
| **LLM** | Claude/Gemini | Multimodal language models |

### Frontend

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Framework** | Next.js 15 | React framework with App Router |
| **Language** | TypeScript | Type-safe JavaScript |
| **Styling** | Tailwind CSS | Utility-first CSS framework |
| **Components** | shadcn/ui | Accessible component library |
| **Workflow** | React Flow | Visual workflow builder |
| **Animation** | Framer Motion | Smooth animations and transitions |
| **Forms** | React Hook Form | Form state management |
| **Validation** | Zod | Schema validation |
| **HTTP** | axios | HTTP client with interceptors |
| **Theme** | next-themes | Dark mode support |

### Infrastructure

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Database** | PostgreSQL 16 | Relational database with JSONB support |
| **Cache/Queue** | Redis 7 | In-memory cache and message queue |
| **Container** | Docker | Application containerization |
| **Orchestration** | Docker Compose | Multi-container orchestration |
| **Package Manager** | pnpm | Fast, disk-efficient package manager |

---

## System Architecture

### High-Level Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        Browser[Web Browser]
        Mobile[Mobile Browser]
    end
    
    subgraph "Frontend Layer"
        NextJS[Next.js 15 App]
        ReactFlow[React Flow Builder]
        WebSocket[WebSocket Client]
    end
    
    subgraph "API Gateway"
        FastAPI[FastAPI Server]
        AuthMW[Auth Middleware]
        TenantMW[Tenant Middleware]
        CORS[CORS Middleware]
    end
    
    subgraph "Application Services"
        AuthSvc[Auth Service]
        WorkflowSvc[Workflow Service]
        ExecutionSvc[Execution Service]
        DocumentSvc[Document Service]
        AISvc[AI Agent Service]
    end
    
    subgraph "Background Workers"
        ExecutionWorker[Execution Worker]
        DocumentWorker[Document Worker]
    end
    
    subgraph "External Services"
        Playwright[Playwright]
        LLM[Multimodal LLM]
        WhatsApp[WhatsApp API]
    end
    
    subgraph "Data Layer"
        PostgreSQL[(PostgreSQL)]
        Redis[(Redis)]
        FileStorage[File Storage]
    end
    
    Browser --> NextJS
    Mobile --> NextJS
    NextJS --> FastAPI
    ReactFlow --> FastAPI
    WebSocket --> FastAPI
    
    FastAPI --> AuthMW
    AuthMW --> TenantMW
    TenantMW --> CORS
    
    CORS --> AuthSvc
    CORS --> WorkflowSvc
    CORS --> ExecutionSvc
    CORS --> DocumentSvc
    CORS --> AISvc
    
    ExecutionSvc --> Redis
    Redis --> ExecutionWorker
    DocumentSvc --> Redis
    Redis --> DocumentWorker
    
    ExecutionWorker --> Playwright
    ExecutionWorker --> LLM
    DocumentWorker --> LLM
    AISvc --> LLM
    ExecutionWorker --> WhatsApp
    
    AuthSvc --> PostgreSQL
    WorkflowSvc --> PostgreSQL
    ExecutionSvc --> PostgreSQL
    DocumentSvc --> PostgreSQL
    
    ExecutionWorker --> PostgreSQL
    DocumentWorker --> PostgreSQL
    
    DocumentSvc --> FileStorage
    ExecutionWorker --> FileStorage
```

### Component Interactions

```mermaid
sequenceDiagram
    participant U as User
    participant F as Frontend
    participant A as API
    participant W as Workflow Service
    participant E as Execution Service
    participant Q as Redis Queue
    participant EW as Execution Worker
    participant P as Playwright
    participant L as LLM
    participant D as Database
    
    U->>F: Create Workflow
    F->>A: POST /workflows
    A->>W: CreateWorkflow UseCase
    W->>D: Save Workflow
    D-->>W: Workflow Created
    W-->>A: Workflow Response
    A-->>F: 201 Created
    F-->>U: Success Message
    
    U->>F: Execute Workflow
    F->>A: POST /executions
    A->>E: StartExecution UseCase
    E->>D: Create Execution (queued)
    E->>Q: Enqueue Execution
    E-->>A: Execution Response
    A-->>F: 202 Accepted
    
    Q->>EW: Dequeue Execution
    EW->>D: Update Status (running)
    EW->>P: Execute Browser Actions
    P->>L: Screenshot for AI Decision
    L-->>P: Decision Response
    P-->>EW: Action Results
    EW->>D: Save Logs + Screenshots
    EW->>F: WebSocket: Progress Update
    EW->>D: Update Status (completed)
    EW->>F: WebSocket: Completion
    F-->>U: Execution Complete
```

---

## Data Flow

### Workflow Creation Flow

```mermaid
flowchart LR
    A[User Drags Nodes] --> B[React Flow State]
    B --> C[Validate Client-Side]
    C --> D[POST /workflows]
    D --> E[Auth Middleware]
    E --> F[Tenant Middleware]
    F --> G[CreateWorkflow UseCase]
    G --> H[Workflow Entity]
    H --> I[Validate Domain Rules]
    I --> J[WorkflowRepository]
    J --> K[SQLAlchemy Model]
    K --> L[(PostgreSQL)]
    L --> M[Return Workflow]
    M --> N[Response Schema]
    N --> O[Frontend Update]
```

### Execution Flow

```mermaid
flowchart TB
    Start[User Clicks Execute] --> API[POST /executions]
    API --> CreateExec[Create Execution Entity]
    CreateExec --> SaveDB[Save to Database<br/>status: queued]
    SaveDB --> Enqueue[Push to Redis Queue]
    
    Enqueue --> Worker[Execution Worker<br/>Dequeues Job]
    Worker --> UpdateRunning[Update Status: running]
    UpdateRunning --> LoadWorkflow[Load Workflow from DB]
    LoadWorkflow --> InitBrowser[Initialize Playwright Browser]
    
    InitBrowser --> ExecuteNodes[Execute Nodes Sequentially]
    ExecuteNodes --> NodeType{Node Type?}
    
    NodeType -->|Click| ClickAction[Playwright Click]
    NodeType -->|Type| TypeAction[Playwright Type]
    NodeType -->|Extract| ExtractAction[Extract Data]
    NodeType -->|AI Decision| AIAction[Send Screenshot to LLM]
    NodeType -->|Conditional| ConditionalAction[Evaluate Expression]
    
    ClickAction --> LogNode[Log Node Execution]
    TypeAction --> LogNode
    ExtractAction --> LogNode
    AIAction --> LogNode
    ConditionalAction --> LogNode
    
    LogNode --> Screenshot[Capture Screenshot]
    Screenshot --> SaveLog[Save Log to Database]
    SaveLog --> WebSocketUpdate[Send WebSocket Update]
    WebSocketUpdate --> MoreNodes{More Nodes?}
    
    MoreNodes -->|Yes| ExecuteNodes
    MoreNodes -->|No| Complete[Update Status: completed]
    Complete --> CloseBrowser[Close Browser]
    CloseBrowser --> FinalNotify[Send Final WebSocket Update]
```

### Authentication Flow

```mermaid
sequenceDiagram
    participant U as User
    participant F as Frontend
    participant A as API
    participant Auth as Auth Service
    participant JWT as JWT Service
    participant DB as Database
    
    U->>F: Enter Credentials
    F->>A: POST /auth/login
    A->>Auth: Login UseCase
    Auth->>DB: Get User by Email
    DB-->>Auth: User Entity
    Auth->>Auth: Verify Password (bcrypt)
    Auth->>JWT: Generate Access Token
    JWT-->>Auth: JWT Token (15min)
    Auth->>JWT: Generate Refresh Token
    JWT-->>Auth: Refresh Token (7 days)
    Auth-->>A: Tokens + User Info
    A-->>F: 200 OK + Tokens
    F->>F: Store Tokens
    F-->>U: Redirect to Dashboard
    
    Note over F,A: Subsequent Requests
    F->>A: GET /workflows<br/>Authorization: Bearer {token}
    A->>A: Auth Middleware
    A->>JWT: Verify Token
    JWT-->>A: Token Valid + Claims
    A->>A: Extract tenant_id, user_id
    A->>A: Inject into Request Context
    A->>A: Execute Request Handler
```

---

## Security Architecture

### Authentication & Authorization

```mermaid
graph TB
    subgraph "Authentication"
        Login[Login Endpoint]
        Password[Password Service<br/>bcrypt salt=12]
        JWT[JWT Service<br/>HS256 algorithm]
        AccessToken[Access Token<br/>15 min expiry]
        RefreshToken[Refresh Token<br/>7 day expiry]
    end
    
    subgraph "Authorization"
        Middleware[Auth Middleware]
        RoleCheck[Role-Based Access Control]
        Admin[Admin Role<br/>Full Access]
        Developer[Developer Role<br/>Read/Write/Execute]
        Viewer[Viewer Role<br/>Read Only]
    end
    
    subgraph "Multi-Tenancy"
        TenantMW[Tenant Middleware]
        TenantFilter[Automatic Tenant Filtering]
        DataIsolation[Complete Data Isolation]
    end
    
    Login --> Password
    Password --> JWT
    JWT --> AccessToken
    JWT --> RefreshToken
    
    AccessToken --> Middleware
    Middleware --> RoleCheck
    RoleCheck --> Admin
    RoleCheck --> Developer
    RoleCheck --> Viewer
    
    Middleware --> TenantMW
    TenantMW --> TenantFilter
    TenantFilter --> DataIsolation
```

### Security Layers

1. **Transport Security**
   - HTTPS in production
   - Secure WebSocket (WSS)
   - CORS configuration

2. **Authentication Security**
   - JWT tokens with short expiration (15 minutes)
   - Refresh tokens with longer expiration (7 days)
   - Bcrypt password hashing with salt factor 12
   - Token validation on every request

3. **Authorization Security**
   - Role-Based Access Control (RBAC)
   - Three roles: Admin, Developer, Viewer
   - Permission checks at use case level
   - Resource-level authorization

4. **Multi-Tenancy Security**
   - Tenant ID in JWT claims
   - Automatic tenant filtering in all queries
   - Isolated browser contexts per tenant
   - Separate file storage per tenant

5. **Data Security**
   - SQL injection prevention (parameterized queries)
   - XSS prevention (input sanitization)
   - CSRF protection
   - Sensitive data sanitization in logs

6. **API Security**
   - Rate limiting
   - Request size limits
   - Input validation (Pydantic/Zod)
   - Error message sanitization

---

## Deployment Architecture

### Docker Compose Architecture

```mermaid
graph TB
    subgraph "Docker Network"
        subgraph "Frontend Container"
            NextJS[Next.js App<br/>Port 3000]
        end
        
        subgraph "Backend Container"
            FastAPI[FastAPI Server<br/>Port 8000]
            Workers[Background Workers]
        end
        
        subgraph "Database Container"
            PostgreSQL[(PostgreSQL 16<br/>Port 5432)]
            PGVolume[Persistent Volume]
        end
        
        subgraph "Cache Container"
            Redis[(Redis 7<br/>Port 6379)]
            RedisVolume[Persistent Volume]
        end
    end
    
    NextJS --> FastAPI
    FastAPI --> PostgreSQL
    FastAPI --> Redis
    Workers --> PostgreSQL
    Workers --> Redis
    PostgreSQL --> PGVolume
    Redis --> RedisVolume
```

### Container Configuration

**Frontend Container:**
```dockerfile
FROM node:20-alpine
WORKDIR /app
COPY package.json pnpm-lock.yaml ./
RUN npm install -g pnpm && pnpm install
COPY . .
RUN pnpm build
EXPOSE 3000
CMD ["pnpm", "start"]
```

**Backend Container:**
```dockerfile
FROM python:3.12-slim
WORKDIR /app
RUN pip install poetry
COPY pyproject.toml poetry.lock ./
RUN poetry install --no-dev
COPY . .
EXPOSE 8000
CMD ["poetry", "run", "uvicorn", "src.main:app", "--host", "0.0.0.0"]
```

### Service Dependencies

```yaml
services:
  postgres:
    image: postgres:16
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 5s
      timeout: 5s
      retries: 5
  
  redis:
    image: redis:7
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 5s
      timeout: 5s
      retries: 5
  
  backend:
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
  
  frontend:
    depends_on:
      - backend
```

### Scaling Strategy

**Horizontal Scaling:**
- Frontend: Multiple Next.js instances behind load balancer
- Backend: Multiple FastAPI instances (stateless)
- Workers: Multiple execution workers consuming from Redis queue

**Vertical Scaling:**
- Database: Increase PostgreSQL resources
- Redis: Increase memory allocation

**Future Considerations:**
- Kubernetes deployment for production
- Separate microservices for execution engine
- Distributed tracing with OpenTelemetry
- Centralized logging with ELK stack

---

## Conclusion

AutoRPA Studio's architecture is designed for:

- **Maintainability**: Clean Architecture and feature-first organization
- **Scalability**: Stateless services and queue-based execution
- **Security**: Multi-tenancy with complete data isolation
- **Testability**: Dependency injection and interface-based design
- **Extensibility**: Plugin architecture for new node types

The architecture supports the current requirements while providing a solid foundation for future enhancements such as:
- Microservices migration
- Multi-region deployment
- Advanced AI capabilities
- Third-party integrations
- Enterprise features

For implementation details, refer to:
- `requirements.md` - Detailed requirements
- `design.md` - Technical design specifications
- `tasks.md` - Implementation task breakdown
- `README.md` - Setup and development guide
