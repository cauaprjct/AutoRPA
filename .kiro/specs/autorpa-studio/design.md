# Design Document - AutoRPA Studio

## Overview

AutoRPA Studio é uma plataforma profissional de RPA (Robotic Process Automation) com inteligência artificial integrada, projetada para permitir que usuários criem, executem e monitorem automações de processos empresariais através de uma interface visual low-code moderna e intuitiva.

### Visão Geral da Solução

O sistema é composto por três pilares principais:

1. **Visual Workflow Builder**: Interface drag-and-drop baseada em React Flow que permite criar automações complexas sem código
2. **AI-Powered Execution Engine**: Motor de execução inteligente que utiliza LLMs multimodais para tomar decisões durante a execução
3. **Multi-Tenant Architecture**: Arquitetura segura que isola dados entre organizações com autenticação JWT e RBAC

### Principais Capacidades

- **Criação Visual de Workflows**: Drag-and-drop de nodes (Click, Type, Extract Data, AI Decision, etc.)
- **Recording Mode**: Captura automática de ações do usuário para gerar workflows
- **AI Agent**: Criação de workflows via linguagem natural usando LangGraph/CrewAI
- **Document Intelligence**: Extração inteligente de dados de PDFs, Excel e imagens usando LLM multimodal
- **Browser Automation**: Automação confiável de navegadores usando Playwright
- **Integrações**: WhatsApp Business API, Excel, sistemas web legados
- **Monitoramento em Tempo Real**: Dashboard com métricas, logs e screenshots de execuções
- **Multi-Tenant**: Isolamento completo de dados entre organizações

### Arquitetura de Alto Nível

```mermaid
graph TB
    subgraph "Frontend - Next.js 15"
        UI[UI Components<br/>shadcn/ui + Tailwind]
        VB[Visual Builder<br/>React Flow]
        WS[WebSocket Client<br/>Real-time Updates]
    end
    
    subgraph "Backend - FastAPI"
        API[REST API<br/>FastAPI]
        AUTH[Auth Service<br/>JWT + RBAC]
        EE[Execution Engine<br/>Background Workers]
        AI[AI Agent<br/>LangGraph/CrewAI]
        DI[Document Intelligence<br/>Multimodal LLM]
    end
    
    subgraph "Automation Layer"
        PW[Playwright<br/>Browser Automation]
        LLM[Multimodal LLM<br/>Claude/Gemini]
    end
    
    subgraph "Data Layer"
        PG[(PostgreSQL<br/>Workflows + Executions)]
        RD[(Redis<br/>Queue + Cache)]
    end
    
    UI --> API
    VB --> API
    WS --> API
    API --> AUTH
    API --> EE
    API --> AI
    API --> DI
    EE --> PW
    EE --> RD
    AI --> LLM
    DI --> LLM
    PW --> LLM
    API --> PG
    EE --> PG

```

### Fluxo de Dados Principal

```mermaid
sequenceDiagram
    participant U as User
    participant F as Frontend
    participant A as API
    participant E as Execution Engine
    participant P as Playwright
    participant L as LLM
    participant D as Database
    
    U->>F: Cria Workflow (drag-and-drop)
    F->>A: POST /workflows
    A->>D: Salva Workflow
    
    U->>F: Executa Robot
    F->>A: POST /executions
    A->>D: Cria Execution (queued)
    A->>E: Enfileira Execution
    
    E->>D: Atualiza status (running)
    E->>P: Executa Browser Actions
    P->>L: Screenshot para AI Decision
    L->>E: Retorna decisão
    E->>D: Salva logs + screenshots
    E->>F: WebSocket: progresso
    
    E->>D: Atualiza status (completed)
    F->>U: Notifica conclusão

```

---

## Architecture

### Clean Architecture Layers

O backend segue os princípios de Clean Architecture com separação clara de responsabilidades:

```
backend/
├── src/
│   ├── domain/              # Camada de Domínio (Entities + Business Rules)
│   │   ├── entities/        # Entidades de negócio
│   │   ├── value_objects/   # Value Objects imutáveis
│   │   ├── repositories/    # Interfaces de repositórios (ports)
│   │   └── services/        # Interfaces de serviços de domínio
│   │
│   ├── application/         # Camada de Aplicação (Use Cases)
│   │   ├── use_cases/       # Casos de uso da aplicação
│   │   ├── dtos/            # Data Transfer Objects (Pydantic)
│   │   └── interfaces/      # Interfaces de serviços externos
│   │
│   ├── infrastructure/      # Camada de Infraestrutura (Adapters)
│   │   ├── database/        # SQLAlchemy models + repositories
│   │   ├── cache/           # Redis adapter
│   │   ├── external/        # APIs externas (WhatsApp, LLM)
│   │   ├── automation/      # Playwright adapter
│   │   └── messaging/       # WebSocket adapter
│   │
│   └── presentation/        # Camada de Apresentação (Controllers)
│       ├── api/             # FastAPI routers
│       ├── schemas/         # Request/Response schemas
│       ├── dependencies/    # Dependency injection
│       └── middleware/      # Auth, CORS, logging

```

### Feature-First Organization

Cada feature é organizada como um módulo independente:

```
src/
├── features/
│   ├── auth/
│   │   ├── domain/
│   │   │   ├── entities/user.py
│   │   │   ├── entities/tenant.py
│   │   │   └── repositories/user_repository.py
│   │   ├── application/
│   │   │   ├── use_cases/login.py
│   │   │   ├── use_cases/register.py
│   │   │   └── dtos/auth_dto.py
│   │   ├── infrastructure/
│   │   │   ├── repositories/user_repository_impl.py
│   │   │   └── services/jwt_service.py
│   │   └── presentation/
│   │       ├── routers/auth_router.py
│   │       └── schemas/auth_schemas.py
│   │
│   ├── workflows/
│   │   ├── domain/
│   │   │   ├── entities/workflow.py
│   │   │   ├── entities/node.py
│   │   │   ├── value_objects/node_type.py
│   │   │   └── services/workflow_parser.py
│   │   ├── application/
│   │   │   ├── use_cases/create_workflow.py
│   │   │   ├── use_cases/validate_workflow.py
│   │   │   └── dtos/workflow_dto.py
│   │   ├── infrastructure/
│   │   │   └── repositories/workflow_repository_impl.py
│   │   └── presentation/
│   │       └── routers/workflow_router.py
│   │
│   ├── executions/
│   │   ├── domain/
│   │   │   ├── entities/execution.py
│   │   │   ├── entities/execution_log.py
│   │   │   └── services/execution_engine.py
│   │   ├── application/
│   │   │   ├── use_cases/start_execution.py
│   │   │   ├── use_cases/get_execution_status.py
│   │   │   └── dtos/execution_dto.py
│   │   ├── infrastructure/
│   │   │   ├── repositories/execution_repository_impl.py
│   │   │   ├── queue/redis_queue.py
│   │   │   └── workers/execution_worker.py
│   │   └── presentation/
│   │       └── routers/execution_router.py
│   │
│   ├── documents/
│   │   ├── domain/
│   │   │   ├── entities/document.py
│   │   │   └── services/document_intelligence.py
│   │   ├── application/
│   │   │   ├── use_cases/upload_document.py
│   │   │   ├── use_cases/extract_data.py
│   │   │   └── dtos/document_dto.py
│   │   ├── infrastructure/
│   │   │   ├── repositories/document_repository_impl.py
│   │   │   └── services/llm_service.py
│   │   └── presentation/
│   │       └── routers/document_router.py
│   │
│   └── ai_agent/
│       ├── domain/
│       │   └── services/ai_agent_service.py
│       ├── application/
│       │   ├── use_cases/generate_workflow_from_text.py
│       │   └── dtos/ai_agent_dto.py
│       ├── infrastructure/
│       │   ├── services/langgraph_service.py
│       │   └── services/llm_client.py
│       └── presentation/
│           └── routers/ai_agent_router.py
```

### Frontend Architecture

```
frontend/
├── src/
│   ├── app/                 # Next.js 15 App Router
│   │   ├── (auth)/          # Auth group
│   │   │   ├── login/
│   │   │   └── register/
│   │   ├── (dashboard)/     # Dashboard group (protected)
│   │   │   ├── workflows/
│   │   │   ├── executions/
│   │   │   ├── documents/
│   │   │   └── settings/
│   │   ├── layout.tsx
│   │   └── page.tsx
│   │
│   ├── features/            # Feature modules
│   │   ├── auth/
│   │   │   ├── components/
│   │   │   ├── hooks/
│   │   │   ├── services/
│   │   │   └── types/
│   │   ├── workflows/
│   │   │   ├── components/
│   │   │   │   ├── WorkflowBuilder.tsx
│   │   │   │   ├── NodePalette.tsx
│   │   │   │   ├── NodeConfigPanel.tsx
│   │   │   │   └── nodes/
│   │   │   ├── hooks/
│   │   │   ├── services/
│   │   │   └── types/
│   │   ├── executions/
│   │   │   ├── components/
│   │   │   ├── hooks/
│   │   │   └── services/
│   │   └── documents/
│   │       ├── components/
│   │       ├── hooks/
│   │       └── services/
│   │
│   ├── components/          # Shared components
│   │   ├── ui/              # shadcn/ui components
│   │   ├── layout/
│   │   └── common/
│   │
│   ├── lib/                 # Utilities
│   │   ├── api/             # API client
│   │   ├── auth/            # Auth utilities
│   │   ├── websocket/       # WebSocket client
│   │   └── utils/
│   │
│   └── styles/
│       └── globals.css
```

---

## Components and Interfaces

### Core Domain Entities

#### Workflow Entity

```python
# domain/entities/workflow.py
from dataclasses import dataclass
from typing import List, Optional
from datetime import datetime
from uuid import UUID

@dataclass
class Workflow:
    id: UUID
    tenant_id: UUID
    name: str
    description: Optional[str]
    nodes: List['Node']
    edges: List['Edge']
    created_by: UUID
    created_at: datetime
    updated_at: datetime
    status: str  # 'draft', 'active', 'archived'
    
    def validate(self) -> List[str]:
        """Valida estrutura do workflow"""
        errors = []
        
        # Valida que existe exatamente um node inicial
        start_nodes = [n for n in self.nodes if n.type == 'start']
        if len(start_nodes) != 1:
            errors.append("Workflow must have exactly one start node")
        
        # Valida que não há ciclos
        if self._has_cycles():
            errors.append("Workflow contains cycles")
        
        # Valida que todos edges conectam nodes existentes
        node_ids = {n.id for n in self.nodes}
        for edge in self.edges:
            if edge.source not in node_ids:
                errors.append(f"Edge source {edge.source} not found")
            if edge.target not in node_ids:
                errors.append(f"Edge target {edge.target} not found")
        
        return errors
    
    def _has_cycles(self) -> bool:
        """Detecta ciclos usando DFS"""
        # Implementação de detecção de ciclos
        pass
```

#### Node Entity

```python
# domain/entities/node.py
from dataclasses import dataclass
from typing import Dict, Any
from uuid import UUID
from enum import Enum

class NodeType(Enum):
    START = "start"
    BROWSER_ACTION = "browser_action"
    CLICK = "click"
    TYPE = "type"
    EXTRACT_DATA = "extract_data"
    CONDITIONAL = "conditional"
    AI_DECISION = "ai_decision"
    WHATSAPP_SEND = "whatsapp_send"
    EXCEL_OPERATION = "excel_operation"
    PDF_EXTRACT = "pdf_extract"
    END = "end"

@dataclass
class Node:
    id: UUID
    type: NodeType
    properties: Dict[str, Any]
    position: Dict[str, float]  # {x: float, y: float}
    
    def validate_properties(self) -> List[str]:
        """Valida propriedades específicas do tipo de node"""
        errors = []
        
        if self.type == NodeType.CLICK:
            if 'selector' not in self.properties:
                errors.append("Click node requires 'selector' property")
        
        elif self.type == NodeType.TYPE:
            if 'selector' not in self.properties:
                errors.append("Type node requires 'selector' property")
            if 'text' not in self.properties:
                errors.append("Type node requires 'text' property")
        
        elif self.type == NodeType.CONDITIONAL:
            if 'expression' not in self.properties:
                errors.append("Conditional node requires 'expression' property")
        
        # ... validações para outros tipos
        
        return errors
```

#### Execution Entity

```python
# domain/entities/execution.py
from dataclasses import dataclass
from typing import List, Optional, Dict, Any
from datetime import datetime
from uuid import UUID
from enum import Enum

class ExecutionStatus(Enum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

@dataclass
class Execution:
    id: UUID
    workflow_id: UUID
    tenant_id: UUID
    started_by: UUID
    status: ExecutionStatus
    started_at: datetime
    completed_at: Optional[datetime]
    duration_ms: Optional[int]
    logs: List['ExecutionLog']
    screenshots: List[str]  # URLs
    context: Dict[str, Any]  # Variáveis de contexto
    error_message: Optional[str]
    retry_count: int
    
    def can_retry(self) -> bool:
        """Verifica se execução pode ser retentada"""
        return self.status == ExecutionStatus.FAILED and self.retry_count < 3
    
    def calculate_duration(self) -> int:
        """Calcula duração em milissegundos"""
        if self.completed_at and self.started_at:
            delta = self.completed_at - self.started_at
            return int(delta.total_seconds() * 1000)
        return 0
```

#### User and Tenant Entities

```python
# domain/entities/user.py
from dataclasses import dataclass
from typing import Optional
from datetime import datetime
from uuid import UUID
from enum import Enum

class UserRole(Enum):
    ADMIN = "admin"
    DEVELOPER = "developer"
    VIEWER = "viewer"

@dataclass
class User:
    id: UUID
    tenant_id: UUID
    email: str
    hashed_password: str
    full_name: str
    role: UserRole
    is_active: bool
    created_at: datetime
    last_login: Optional[datetime]
    
    def has_permission(self, action: str) -> bool:
        """Verifica se usuário tem permissão para ação"""
        permissions = {
            UserRole.ADMIN: ['read', 'write', 'delete', 'execute', 'manage_users'],
            UserRole.DEVELOPER: ['read', 'write', 'execute'],
            UserRole.VIEWER: ['read']
        }
        return action in permissions.get(self.role, [])

# domain/entities/tenant.py
@dataclass
class Tenant:
    id: UUID
    name: str
    slug: str
    is_active: bool
    created_at: datetime
    settings: Dict[str, Any]
    max_concurrent_executions: int
```

### Repository Interfaces (Ports)

```python
# domain/repositories/workflow_repository.py
from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID
from domain.entities.workflow import Workflow

class WorkflowRepository(ABC):
    @abstractmethod
    async def create(self, workflow: Workflow) -> Workflow:
        pass
    
    @abstractmethod
    async def get_by_id(self, workflow_id: UUID, tenant_id: UUID) -> Optional[Workflow]:
        pass
    
    @abstractmethod
    async def list_by_tenant(self, tenant_id: UUID, skip: int = 0, limit: int = 100) -> List[Workflow]:
        pass
    
    @abstractmethod
    async def update(self, workflow: Workflow) -> Workflow:
        pass
    
    @abstractmethod
    async def delete(self, workflow_id: UUID, tenant_id: UUID) -> bool:
        pass
```

### Use Cases

```python
# application/use_cases/create_workflow.py
from dataclasses import dataclass
from uuid import UUID
from domain.entities.workflow import Workflow
from domain.repositories.workflow_repository import WorkflowRepository
from application.dtos.workflow_dto import CreateWorkflowDTO

@dataclass
class CreateWorkflowUseCase:
    workflow_repository: WorkflowRepository
    
    async def execute(self, dto: CreateWorkflowDTO, user_id: UUID, tenant_id: UUID) -> Workflow:
        # Cria entidade de domínio
        workflow = Workflow(
            id=uuid4(),
            tenant_id=tenant_id,
            name=dto.name,
            description=dto.description,
            nodes=dto.nodes,
            edges=dto.edges,
            created_by=user_id,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
            status='draft'
        )
        
        # Valida workflow
        errors = workflow.validate()
        if errors:
            raise ValidationError(errors)
        
        # Persiste
        return await self.workflow_repository.create(workflow)
```

### API Endpoints

```python
# presentation/routers/workflow_router.py
from fastapi import APIRouter, Depends, HTTPException
from typing import List
from uuid import UUID

router = APIRouter(prefix="/workflows", tags=["workflows"])

@router.post("/", response_model=WorkflowResponse)
async def create_workflow(
    data: CreateWorkflowRequest,
    current_user: User = Depends(get_current_user),
    use_case: CreateWorkflowUseCase = Depends(get_create_workflow_use_case)
):
    """Cria novo workflow"""
    try:
        dto = CreateWorkflowDTO.from_request(data)
        workflow = await use_case.execute(dto, current_user.id, current_user.tenant_id)
        return WorkflowResponse.from_entity(workflow)
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/{workflow_id}", response_model=WorkflowResponse)
async def get_workflow(
    workflow_id: UUID,
    current_user: User = Depends(get_current_user),
    repository: WorkflowRepository = Depends(get_workflow_repository)
):
    """Obtém workflow por ID"""
    workflow = await repository.get_by_id(workflow_id, current_user.tenant_id)
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return WorkflowResponse.from_entity(workflow)

@router.get("/", response_model=List[WorkflowResponse])
async def list_workflows(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    repository: WorkflowRepository = Depends(get_workflow_repository)
):
    """Lista workflows do tenant"""
    workflows = await repository.list_by_tenant(current_user.tenant_id, skip, limit)
    return [WorkflowResponse.from_entity(w) for w in workflows]
```

### Frontend Components

#### WorkflowBuilder Component

```typescript
// features/workflows/components/WorkflowBuilder.tsx
'use client';

import React, { useCallback, useState } from 'react';
import ReactFlow, {
  Node,
  Edge,
  Controls,
  Background,
  useNodesState,
  useEdgesState,
  addEdge,
  Connection,
} from 'reactflow';
import 'reactflow/dist/style.css';
import { NodePalette } from './NodePalette';
import { NodeConfigPanel } from './NodeConfigPanel';
import { useWorkflowStore } from '../hooks/useWorkflowStore';

export function WorkflowBuilder() {
  const [nodes, setNodes, onNodesChange] = useNodesState([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState([]);
  const [selectedNode, setSelectedNode] = useState<Node | null>(null);
  
  const { saveWorkflow, isLoading } = useWorkflowStore();
  
  const onConnect = useCallback(
    (params: Connection) => setEdges((eds) => addEdge(params, eds)),
    [setEdges]
  );
  
  const onNodeClick = useCallback((event: React.MouseEvent, node: Node) => {
    setSelectedNode(node);
  }, []);
  
  const onDrop = useCallback(
    (event: React.DragEvent) => {
      event.preventDefault();
      const type = event.dataTransfer.getData('application/reactflow');
      const position = {
        x: event.clientX,
        y: event.clientY,
      };
      
      const newNode: Node = {
        id: `${type}-${Date.now()}`,
        type,
        position,
        data: { label: type },
      };
      
      setNodes((nds) => nds.concat(newNode));
    },
    [setNodes]
  );
  
  const handleSave = async () => {
    await saveWorkflow({ nodes, edges });
  };
  
  return (
    <div className="flex h-screen">
      <NodePalette />
      
      <div className="flex-1 relative">
        <ReactFlow
          nodes={nodes}
          edges={edges}
          onNodesChange={onNodesChange}
          onEdgesChange={onEdgesChange}
          onConnect={onConnect}
          onNodeClick={onNodeClick}
          onDrop={onDrop}
          onDragOver={(e) => e.preventDefault()}
          fitView
        >
          <Controls />
          <Background />
        </ReactFlow>
        
        <button
          onClick={handleSave}
          disabled={isLoading}
          className="absolute top-4 right-4 px-4 py-2 bg-primary text-white rounded-lg"
        >
          {isLoading ? 'Saving...' : 'Save Workflow'}
        </button>
      </div>
      
      {selectedNode && (
        <NodeConfigPanel
          node={selectedNode}
          onClose={() => setSelectedNode(null)}
          onUpdate={(updatedNode) => {
            setNodes((nds) =>
              nds.map((n) => (n.id === updatedNode.id ? updatedNode : n))
            );
          }}
        />
      )}
    </div>
  );
}
```

---

## Data Models

### Database Schema

```sql
-- Tenants
CREATE TABLE tenants (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    slug VARCHAR(100) UNIQUE NOT NULL,
    is_active BOOLEAN DEFAULT true,
    settings JSONB DEFAULT '{}',
    max_concurrent_executions INTEGER DEFAULT 10,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Users
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    email VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL CHECK (role IN ('admin', 'developer', 'viewer')),
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP,
    CONSTRAINT fk_tenant FOREIGN KEY (tenant_id) REFERENCES tenants(id)
);

CREATE INDEX idx_users_tenant ON users(tenant_id);
CREATE INDEX idx_users_email ON users(email);

-- Workflows
CREATE TABLE workflows (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    nodes JSONB NOT NULL,
    edges JSONB NOT NULL,
    created_by UUID NOT NULL REFERENCES users(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(50) DEFAULT 'draft' CHECK (status IN ('draft', 'active', 'archived')),
    CONSTRAINT fk_tenant FOREIGN KEY (tenant_id) REFERENCES tenants(id),
    CONSTRAINT fk_created_by FOREIGN KEY (created_by) REFERENCES users(id)
);

CREATE INDEX idx_workflows_tenant ON workflows(tenant_id);
CREATE INDEX idx_workflows_status ON workflows(status);
CREATE INDEX idx_workflows_created_by ON workflows(created_by);

-- Executions
CREATE TABLE executions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    workflow_id UUID NOT NULL REFERENCES workflows(id) ON DELETE CASCADE,
    tenant_id UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    started_by UUID NOT NULL REFERENCES users(id),
    status VARCHAR(50) DEFAULT 'queued' CHECK (status IN ('queued', 'running', 'completed', 'failed', 'cancelled')),
    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP,
    duration_ms INTEGER,
    context JSONB DEFAULT '{}',
    error_message TEXT,
    retry_count INTEGER DEFAULT 0,
    CONSTRAINT fk_workflow FOREIGN KEY (workflow_id) REFERENCES workflows(id),
    CONSTRAINT fk_tenant FOREIGN KEY (tenant_id) REFERENCES tenants(id),
    CONSTRAINT fk_started_by FOREIGN KEY (started_by) REFERENCES users(id)
);

CREATE INDEX idx_executions_workflow ON executions(workflow_id);
CREATE INDEX idx_executions_tenant ON executions(tenant_id);
CREATE INDEX idx_executions_status ON executions(status);
CREATE INDEX idx_executions_started_at ON executions(started_at DESC);

-- Execution Logs
CREATE TABLE execution_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    execution_id UUID NOT NULL REFERENCES executions(id) ON DELETE CASCADE,
    node_id UUID NOT NULL,
    level VARCHAR(20) NOT NULL CHECK (level IN ('DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL')),
    message TEXT NOT NULL,
    data JSONB DEFAULT '{}',
    screenshot_url VARCHAR(500),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_execution FOREIGN KEY (execution_id) REFERENCES executions(id)
);

CREATE INDEX idx_execution_logs_execution ON execution_logs(execution_id);
CREATE INDEX idx_execution_logs_level ON execution_logs(level);
CREATE INDEX idx_execution_logs_created_at ON execution_logs(created_at DESC);

-- Documents
CREATE TABLE documents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    uploaded_by UUID NOT NULL REFERENCES users(id),
    filename VARCHAR(255) NOT NULL,
    file_type VARCHAR(50) NOT NULL,
    file_size INTEGER NOT NULL,
    storage_path VARCHAR(500) NOT NULL,
    extracted_data JSONB,
    status VARCHAR(50) DEFAULT 'pending' CHECK (status IN ('pending', 'processing', 'completed', 'failed')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    processed_at TIMESTAMP,
    CONSTRAINT fk_tenant FOREIGN KEY (tenant_id) REFERENCES tenants(id),
    CONSTRAINT fk_uploaded_by FOREIGN KEY (uploaded_by) REFERENCES users(id)
);

CREATE INDEX idx_documents_tenant ON documents(tenant_id);
CREATE INDEX idx_documents_status ON documents(status);
CREATE INDEX idx_documents_created_at ON documents(created_at DESC);

-- Audit Logs
CREATE TABLE audit_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    user_id UUID REFERENCES users(id),
    action VARCHAR(100) NOT NULL,
    resource_type VARCHAR(100) NOT NULL,
    resource_id UUID,
    details JSONB DEFAULT '{}',
    ip_address INET,
    user_agent TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_tenant FOREIGN KEY (tenant_id) REFERENCES tenants(id)
);

CREATE INDEX idx_audit_logs_tenant ON audit_logs(tenant_id);
CREATE INDEX idx_audit_logs_user ON audit_logs(user_id);
CREATE INDEX idx_audit_logs_action ON audit_logs(action);
CREATE INDEX idx_audit_logs_created_at ON audit_logs(created_at DESC);
```

### Pydantic Models (DTOs)

```python
# application/dtos/workflow_dto.py
from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any
from uuid import UUID
from datetime import datetime

class NodeDTO(BaseModel):
    id: UUID
    type: str
    properties: Dict[str, Any]
    position: Dict[str, float]
    
    @validator('type')
    def validate_type(cls, v):
        valid_types = ['start', 'click', 'type', 'extract_data', 'conditional', 
                       'ai_decision', 'whatsapp_send', 'excel_operation', 'end']
        if v not in valid_types:
            raise ValueError(f'Invalid node type: {v}')
        return v

class EdgeDTO(BaseModel):
    id: UUID
    source: UUID
    target: UUID
    label: Optional[str] = None

class CreateWorkflowDTO(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    nodes: List[NodeDTO]
    edges: List[EdgeDTO]
    
    @validator('nodes')
    def validate_nodes(cls, v):
        if not v:
            raise ValueError('Workflow must have at least one node')
        return v

class WorkflowResponse(BaseModel):
    id: UUID
    tenant_id: UUID
    name: str
    description: Optional[str]
    nodes: List[NodeDTO]
    edges: List[EdgeDTO]
    created_by: UUID
    created_at: datetime
    updated_at: datetime
    status: str
    
    class Config:
        from_attributes = True
```

### TypeScript Types

```typescript
// features/workflows/types/workflow.types.ts
export enum NodeType {
  START = 'start',
  BROWSER_ACTION = 'browser_action',
  CLICK = 'click',
  TYPE = 'type',
  EXTRACT_DATA = 'extract_data',
  CONDITIONAL = 'conditional',
  AI_DECISION = 'ai_decision',
  WHATSAPP_SEND = 'whatsapp_send',
  EXCEL_OPERATION = 'excel_operation',
  PDF_EXTRACT = 'pdf_extract',
  END = 'end',
}

export interface NodeData {
  id: string;
  type: NodeType;
  properties: Record<string, any>;
  position: { x: number; y: number };
}

export interface EdgeData {
  id: string;
  source: string;
  target: string;
  label?: string;
}

export interface Workflow {
  id: string;
  tenantId: string;
  name: string;
  description?: string;
  nodes: NodeData[];
  edges: EdgeData[];
  createdBy: string;
  createdAt: string;
  updatedAt: string;
  status: 'draft' | 'active' | 'archived';
}

export interface CreateWorkflowRequest {
  name: string;
  description?: string;
  nodes: NodeData[];
  edges: EdgeData[];
}

// features/executions/types/execution.types.ts
export enum ExecutionStatus {
  QUEUED = 'queued',
  RUNNING = 'running',
  COMPLETED = 'completed',
  FAILED = 'failed',
  CANCELLED = 'cancelled',
}

export interface Execution {
  id: string;
  workflowId: string;
  tenantId: string;
  startedBy: string;
  status: ExecutionStatus;
  startedAt: string;
  completedAt?: string;
  durationMs?: number;
  context: Record<string, any>;
  errorMessage?: string;
  retryCount: number;
}

export interface ExecutionLog {
  id: string;
  executionId: string;
  nodeId: string;
  level: 'DEBUG' | 'INFO' | 'WARNING' | 'ERROR' | 'CRITICAL';
  message: string;
  data: Record<string, any>;
  screenshotUrl?: string;
  createdAt: string;
}
```

### Zod Schemas (Frontend Validation)

```typescript
// lib/validations/workflow.schema.ts
import { z } from 'zod';

export const nodeSchema = z.object({
  id: z.string().uuid(),
  type: z.enum([
    'start',
    'browser_action',
    'click',
    'type',
    'extract_data',
    'conditional',
    'ai_decision',
    'whatsapp_send',
    'excel_operation',
    'pdf_extract',
    'end',
  ]),
  properties: z.record(z.any()),
  position: z.object({
    x: z.number(),
    y: z.number(),
  }),
});

export const edgeSchema = z.object({
  id: z.string().uuid(),
  source: z.string().uuid(),
  target: z.string().uuid(),
  label: z.string().optional(),
});

export const createWorkflowSchema = z.object({
  name: z.string().min(1).max(255),
  description: z.string().optional(),
  nodes: z.array(nodeSchema).min(1),
  edges: z.array(edgeSchema),
});

export type CreateWorkflowInput = z.infer<typeof createWorkflowSchema>;
```

---

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property Reflection

Após análise dos acceptance criteria, identifiquei as seguintes propriedades testáveis. Realizei reflexão para eliminar redundâncias:

**Propriedades Identificadas:**
- Autenticação: JWT generation, token validation, RBAC, tenant isolation
- Workflow Parser: validation, round-trip, cycle detection
- Conditional Node: expression evaluation, branch selection

**Redundâncias Eliminadas:**
- Propriedades 13.5 e 13.6 (branch true/false) podem ser combinadas em uma única propriedade sobre seleção de branch baseada em avaliação
- Propriedades 7.2, 7.3, 7.4 sobre validação podem ser consolidadas em uma propriedade geral de validação de workflow

### Property 1: JWT Token Generation Preserves User Identity

*For any* valid user credentials (email, password) belonging to a tenant, when the Authentication Service generates a JWT token, the decoded token SHALL contain the correct tenant_id and user_id matching the authenticated user.

**Validates: Requirements 1.1**

### Property 2: Invalid Credentials Always Reject Authentication

*For any* invalid credentials (non-existent email, wrong password, or malformed input), the Authentication Service SHALL return a 401 error with a descriptive message and SHALL NOT generate a valid JWT token.

**Validates: Requirements 1.2**

### Property 3: JWT Token Validation is Consistent

*For any* JWT token (valid or invalid) and any protected endpoint, the Authentication Service SHALL consistently validate the token: valid tokens grant access, invalid/expired tokens return 401, and tokens without required permissions return 403.

**Validates: Requirements 1.3, 1.5**

### Property 4: Tenant Data Isolation

*For any* user belonging to tenant A, when querying any resource type (workflows, executions, documents), the Backend API SHALL return only resources where tenant_id matches the user's tenant, and SHALL NOT return resources from tenant B.

**Validates: Requirements 1.7**

### Property 5: Workflow Validation Detects All Structural Errors

*For any* workflow structure, the Workflow Parser SHALL detect and report all structural errors including: missing required fields (id, type, properties), invalid node types, edges connecting non-existent nodes, missing start node, multiple start nodes, and cycles in the graph.

**Validates: Requirements 7.1, 7.2, 7.3, 7.8, 7.9**

### Property 6: Workflow Round-Trip Preserves Structure

*For any* valid workflow, parsing the workflow, pretty-printing it, and parsing again SHALL produce a workflow equivalent to the original (same nodes, edges, and properties, possibly with normalized formatting).

**Validates: Requirements 7.7**

### Property 7: Pretty Printer Produces Consistent Formatting

*For any* valid workflow, the Workflow Pretty Printer SHALL produce JSON with 2-space indentation, alphabetically sorted properties, and consistent formatting regardless of input formatting.

**Validates: Requirements 7.5, 7.6**

### Property 8: Conditional Expression Evaluation is Deterministic

*For any* valid conditional expression and execution context, evaluating the expression SHALL produce a deterministic boolean result (true or false), and evaluating the same expression with the same context multiple times SHALL always produce the same result.

**Validates: Requirements 13.1, 13.2, 13.3, 13.4**

### Property 9: Conditional Branch Selection Follows Evaluation

*For any* conditional node with true and false branches, when the condition evaluates to true, the Execution Engine SHALL follow the true branch, and when the condition evaluates to false, the Execution Engine SHALL follow the false branch.

**Validates: Requirements 13.5, 13.6**

### Property 10: Expression Syntax Validation Catches Errors

*For any* conditional expression (valid or invalid syntax), the Conditional Node validator SHALL correctly identify syntax errors before execution and reject invalid expressions with descriptive error messages.

**Validates: Requirements 13.7, 13.9**

### Property 11: Case-Insensitive String Comparison

*For any* two strings that differ only in case (e.g., "Hello" and "hello"), when compared using case-insensitive operators in a conditional expression, they SHALL be considered equal.

**Validates: Requirements 13.8**

---

## Error Handling

### Error Handling Strategy

O sistema implementa uma estratégia de error handling em múltiplas camadas:

#### 1. Domain Layer Errors

```python
# domain/exceptions.py
class DomainException(Exception):
    """Base exception para erros de domínio"""
    pass

class ValidationError(DomainException):
    """Erro de validação de entidade"""
    def __init__(self, errors: List[str]):
        self.errors = errors
        super().__init__(f"Validation failed: {', '.join(errors)}")

class WorkflowCycleError(DomainException):
    """Workflow contém ciclos"""
    pass

class UnauthorizedError(DomainException):
    """Usuário não autorizado"""
    pass

class TenantIsolationError(DomainException):
    """Violação de isolamento de tenant"""
    pass
```

#### 2. Application Layer Error Handling

```python
# application/use_cases/create_workflow.py
async def execute(self, dto: CreateWorkflowDTO, user_id: UUID, tenant_id: UUID) -> Workflow:
    try:
        workflow = Workflow(...)
        
        # Valida workflow
        errors = workflow.validate()
        if errors:
            raise ValidationError(errors)
        
        return await self.workflow_repository.create(workflow)
        
    except ValidationError as e:
        # Re-raise domain errors
        raise
    except Exception as e:
        # Log unexpected errors
        logger.error(f"Unexpected error creating workflow: {e}", exc_info=True)
        raise ApplicationError("Failed to create workflow") from e
```

#### 3. API Layer Error Handling

```python
# presentation/middleware/error_handler.py
from fastapi import Request, status
from fastapi.responses import JSONResponse

async def error_handler_middleware(request: Request, call_next):
    try:
        return await call_next(request)
    except ValidationError as e:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"error": "Validation failed", "details": e.errors}
        )
    except UnauthorizedError as e:
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content={"error": "Unauthorized", "message": str(e)}
        )
    except TenantIsolationError as e:
        return JSONResponse(
            status_code=status.HTTP_403_FORBIDDEN,
            content={"error": "Forbidden", "message": str(e)}
        )
    except Exception as e:
        logger.error(f"Unhandled error: {e}", exc_info=True)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"error": "Internal server error"}
        )
```

#### 4. Execution Engine Error Handling

```python
# infrastructure/workers/execution_worker.py
async def execute_node(self, node: Node, context: Dict[str, Any]) -> Dict[str, Any]:
    max_retries = 3
    retry_count = 0
    backoff_seconds = 1
    
    while retry_count < max_retries:
        try:
            result = await self._execute_node_action(node, context)
            return result
            
        except TransientError as e:
            # Erros temporários: retry com backoff exponencial
            retry_count += 1
            if retry_count >= max_retries:
                raise ExecutionError(f"Node failed after {max_retries} retries") from e
            
            await asyncio.sleep(backoff_seconds)
            backoff_seconds *= 2
            
        except PermanentError as e:
            # Erros permanentes: falha imediata
            raise ExecutionError(f"Node failed permanently: {e}") from e
```

#### 5. Frontend Error Handling

```typescript
// lib/api/client.ts
export class APIError extends Error {
  constructor(
    public status: number,
    public message: string,
    public details?: any
  ) {
    super(message);
  }
}

export async function apiRequest<T>(
  endpoint: string,
  options?: RequestInit
): Promise<T> {
  try {
    const response = await fetch(`${API_BASE_URL}${endpoint}`, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...options?.headers,
      },
    });
    
    if (!response.ok) {
      const error = await response.json();
      throw new APIError(response.status, error.message, error.details);
    }
    
    return await response.json();
  } catch (error) {
    if (error instanceof APIError) {
      throw error;
    }
    throw new APIError(500, 'Network error', error);
  }
}

// features/workflows/hooks/useWorkflowStore.ts
export function useWorkflowStore() {
  const [error, setError] = useState<string | null>(null);
  
  const saveWorkflow = async (data: CreateWorkflowInput) => {
    try {
      setError(null);
      const workflow = await apiRequest<Workflow>('/workflows', {
        method: 'POST',
        body: JSON.stringify(data),
      });
      toast.success('Workflow saved successfully');
      return workflow;
    } catch (err) {
      if (err instanceof APIError) {
        setError(err.message);
        toast.error(err.message);
      } else {
        setError('An unexpected error occurred');
        toast.error('An unexpected error occurred');
      }
      throw err;
    }
  };
  
  return { saveWorkflow, error };
}
```

### Error Categories

| Category | HTTP Status | Retry Strategy | User Action |
|----------|-------------|----------------|-------------|
| Validation Error | 400 | No retry | Fix input and resubmit |
| Authentication Error | 401 | No retry | Re-authenticate |
| Authorization Error | 403 | No retry | Request permission |
| Not Found | 404 | No retry | Check resource exists |
| Conflict | 409 | No retry | Resolve conflict |
| Rate Limit | 429 | Retry with backoff | Wait and retry |
| Server Error | 500 | Retry with backoff | Contact support if persists |
| Service Unavailable | 503 | Retry with backoff | Wait for service recovery |

### Timeout Configuration

```python
# config/settings.py
class Settings(BaseSettings):
    # API timeouts
    API_REQUEST_TIMEOUT: int = 30  # seconds
    
    # Execution timeouts
    NODE_EXECUTION_TIMEOUT: int = 30  # seconds
    AI_DECISION_TIMEOUT: int = 15  # seconds
    DOCUMENT_PROCESSING_TIMEOUT: int = 60  # seconds
    
    # Browser automation timeouts
    BROWSER_NAVIGATION_TIMEOUT: int = 30  # seconds
    ELEMENT_WAIT_TIMEOUT: int = 30  # seconds
    
    # Database timeouts
    DB_QUERY_TIMEOUT: int = 10  # seconds
    DB_CONNECTION_TIMEOUT: int = 5  # seconds
```

---

## Testing Strategy

### Testing Approach

O AutoRPA Studio utiliza uma estratégia de testes em múltiplas camadas:

#### 1. Property-Based Tests (Backend)

**Framework**: Hypothesis (Python)

**Configuração**: Mínimo 100 iterações por teste

**Escopo**: Testes de propriedades universais identificadas nas Correctness Properties

```python
# tests/property/test_workflow_parser.py
from hypothesis import given, strategies as st
import pytest

@given(st.builds(Workflow, nodes=st.lists(st.builds(Node), min_size=1)))
def test_workflow_round_trip_preserves_structure(workflow: Workflow):
    """
    Feature: autorpa-studio, Property 6: Workflow Round-Trip Preserves Structure
    
    For any valid workflow, parsing → pretty-printing → parsing
    should produce equivalent workflow
    """
    # Parse workflow to JSON
    json_str = workflow_parser.to_json(workflow)
    
    # Pretty print
    formatted_json = workflow_pretty_printer.format(json_str)
    
    # Parse again
    parsed_workflow = workflow_parser.from_json(formatted_json)
    
    # Assert equivalence
    assert parsed_workflow.nodes == workflow.nodes
    assert parsed_workflow.edges == workflow.edges
    assert parsed_workflow.name == workflow.name

@given(
    st.text(min_size=1, max_size=255),  # email
    st.text(min_size=8, max_size=100),  # password
    st.uuids(),  # tenant_id
    st.uuids()   # user_id
)
def test_jwt_generation_preserves_identity(email: str, password: str, tenant_id: UUID, user_id: UUID):
    """
    Feature: autorpa-studio, Property 1: JWT Token Generation Preserves User Identity
    
    For any valid credentials, JWT should contain correct tenant_id and user_id
    """
    # Create user
    user = User(id=user_id, tenant_id=tenant_id, email=email, hashed_password=hash_password(password))
    
    # Generate JWT
    token = auth_service.generate_jwt(user)
    
    # Decode and verify
    payload = auth_service.decode_jwt(token)
    assert payload['user_id'] == str(user_id)
    assert payload['tenant_id'] == str(tenant_id)

@given(st.builds(ConditionalExpression))
def test_conditional_evaluation_is_deterministic(expression: ConditionalExpression):
    """
    Feature: autorpa-studio, Property 8: Conditional Expression Evaluation is Deterministic
    
    For any expression and context, evaluation should be deterministic
    """
    context = {'x': 10, 'y': 20, 'name': 'test'}
    
    # Evaluate multiple times
    result1 = conditional_evaluator.evaluate(expression, context)
    result2 = conditional_evaluator.evaluate(expression, context)
    result3 = conditional_evaluator.evaluate(expression, context)
    
    # All results should be identical
    assert result1 == result2 == result3
    assert isinstance(result1, bool)
```

#### 2. Unit Tests (Backend)

**Framework**: pytest

**Cobertura Mínima**: 80% para camada domain

```python
# tests/unit/domain/test_workflow.py
def test_workflow_validation_detects_missing_start_node():
    """Test that workflow validation detects missing start node"""
    workflow = Workflow(
        id=uuid4(),
        tenant_id=uuid4(),
        name="Test",
        nodes=[
            Node(id=uuid4(), type=NodeType.CLICK, properties={}, position={'x': 0, 'y': 0})
        ],
        edges=[],
        created_by=uuid4(),
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
        status='draft'
    )
    
    errors = workflow.validate()
    assert "Workflow must have exactly one start node" in errors

def test_workflow_validation_detects_cycles():
    """Test that workflow validation detects cycles"""
    node1 = Node(id=uuid4(), type=NodeType.START, properties={}, position={'x': 0, 'y': 0})
    node2 = Node(id=uuid4(), type=NodeType.CLICK, properties={}, position={'x': 100, 'y': 0})
    
    workflow = Workflow(
        id=uuid4(),
        tenant_id=uuid4(),
        name="Test",
        nodes=[node1, node2],
        edges=[
            Edge(id=uuid4(), source=node1.id, target=node2.id),
            Edge(id=uuid4(), source=node2.id, target=node1.id)  # Cycle
        ],
        created_by=uuid4(),
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
        status='draft'
    )
    
    errors = workflow.validate()
    assert "Workflow contains cycles" in errors
```

#### 3. Integration Tests (Backend)

**Framework**: pytest + pytest-asyncio

**Escopo**: Testes de endpoints da API, integração com database

```python
# tests/integration/test_workflow_api.py
@pytest.mark.asyncio
async def test_create_workflow_endpoint(client: TestClient, auth_headers: dict):
    """Test workflow creation endpoint"""
    payload = {
        "name": "Test Workflow",
        "description": "Test description",
        "nodes": [
            {"id": str(uuid4()), "type": "start", "properties": {}, "position": {"x": 0, "y": 0}}
        ],
        "edges": []
    }
    
    response = await client.post("/workflows", json=payload, headers=auth_headers)
    
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Test Workflow"
    assert len(data["nodes"]) == 1

@pytest.mark.asyncio
async def test_tenant_isolation(client: TestClient, tenant_a_headers: dict, tenant_b_headers: dict):
    """Test that tenants cannot access each other's workflows"""
    # Create workflow for tenant A
    payload = {"name": "Tenant A Workflow", "nodes": [...], "edges": []}
    response_a = await client.post("/workflows", json=payload, headers=tenant_a_headers)
    workflow_id = response_a.json()["id"]
    
    # Try to access with tenant B credentials
    response_b = await client.get(f"/workflows/{workflow_id}", headers=tenant_b_headers)
    
    assert response_b.status_code == 404  # Not found (tenant isolation)
```

#### 4. Component Tests (Frontend)

**Framework**: React Testing Library + Vitest

```typescript
// features/workflows/components/__tests__/WorkflowBuilder.test.tsx
import { render, screen, fireEvent } from '@testing-library/react';
import { WorkflowBuilder } from '../WorkflowBuilder';

describe('WorkflowBuilder', () => {
  it('should render canvas and node palette', () => {
    render(<WorkflowBuilder />);
    
    expect(screen.getByText('Node Palette')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /save workflow/i })).toBeInTheDocument();
  });
  
  it('should add node when dragged from palette', async () => {
    render(<WorkflowBuilder />);
    
    const clickNode = screen.getByText('Click');
    const canvas = screen.getByTestId('workflow-canvas');
    
    // Simulate drag and drop
    fireEvent.dragStart(clickNode);
    fireEvent.drop(canvas);
    
    expect(screen.getByText('click-')).toBeInTheDocument();
  });
});
```

#### 5. E2E Tests (Frontend)

**Framework**: Playwright

```typescript
// tests/e2e/workflow-creation.spec.ts
import { test, expect } from '@playwright/test';

test('should create and save workflow', async ({ page }) => {
  // Login
  await page.goto('/login');
  await page.fill('[name="email"]', 'test@example.com');
  await page.fill('[name="password"]', 'password123');
  await page.click('button[type="submit"]');
  
  // Navigate to workflows
  await page.goto('/workflows/new');
  
  // Add nodes
  await page.dragAndDrop('[data-node-type="start"]', '[data-testid="canvas"]');
  await page.dragAndDrop('[data-node-type="click"]', '[data-testid="canvas"]');
  
  // Connect nodes
  await page.click('[data-node-id="start"]');
  await page.click('[data-node-id="click"]');
  
  // Save workflow
  await page.fill('[name="workflow-name"]', 'Test Workflow');
  await page.click('button:has-text("Save Workflow")');
  
  // Verify success
  await expect(page.locator('text=Workflow saved successfully')).toBeVisible();
});
```

### Test Coverage Goals

| Layer | Coverage Target | Test Types |
|-------|----------------|------------|
| Domain | 80%+ | Unit + Property |
| Application | 70%+ | Unit + Integration |
| Infrastructure | 60%+ | Integration |
| Presentation | 70%+ | Integration + E2E |
| Frontend Components | 70%+ | Component |
| Frontend E2E | Critical paths | E2E |

### CI/CD Pipeline

```yaml
# .github/workflows/test.yml
name: Test Suite

on: [push, pull_request]

jobs:
  backend-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.12'
      
      - name: Install dependencies
        run: |
          cd backend
          pip install -r requirements.txt
          pip install -r requirements-dev.txt
      
      - name: Run unit tests
        run: |
          cd backend
          pytest tests/unit -v --cov=src --cov-report=xml
      
      - name: Run property tests
        run: |
          cd backend
          pytest tests/property -v --hypothesis-show-statistics
      
      - name: Run integration tests
        run: |
          cd backend
          pytest tests/integration -v
      
      - name: Upload coverage
        uses: codecov/codecov-action@v3
  
  frontend-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-node@v3
        with:
          node-version: '20'
      
      - name: Install dependencies
        run: |
          cd frontend
          npm ci
      
      - name: Run component tests
        run: |
          cd frontend
          npm run test:unit
      
      - name: Run E2E tests
        run: |
          cd frontend
          npm run test:e2e
```

---

## Technology Stack

### Backend Stack

#### Core Framework
- **FastAPI 0.104+**: Framework web moderno e performático
  - Validação automática com Pydantic
  - Documentação OpenAPI automática
  - Suporte nativo a async/await
  - Type hints e validação em runtime

#### Language & Runtime
- **Python 3.12**: Linguagem principal do backend
  - Type hints avançados
  - Performance melhorada
  - Pattern matching
  - Better error messages

#### Database & ORM
- **PostgreSQL 16**: Database relacional principal
  - JSONB para dados semi-estruturados
  - Full-text search
  - Row-level security para multi-tenancy
  - Transações ACID

- **SQLAlchemy 2.0**: ORM e query builder
  - Async support
  - Type-safe queries
  - Migration support com Alembic

- **Redis 7**: Cache e message queue
  - Cache de sessões e tokens
  - Queue para execuções
  - Pub/Sub para WebSocket
  - Rate limiting

#### Authentication & Security
- **python-jose**: JWT token generation/validation
- **passlib + bcrypt**: Password hashing
- **python-multipart**: File upload handling

#### Browser Automation
- **Playwright 1.40+**: Browser automation
  - Multi-browser support (Chromium, Firefox, WebKit)
  - Headless e headed modes
  - Screenshot e video recording
  - Network interception

#### AI & LLM
- **LangGraph**: AI agent orchestration
  - State management
  - Multi-agent workflows
  - Tool calling

- **Anthropic Claude API**: Multimodal LLM
  - Vision capabilities
  - Function calling
  - Long context window

- **Google Gemini API**: Alternative multimodal LLM
  - Vision capabilities
  - Competitive pricing

#### Document Processing
- **openpyxl**: Excel file manipulation
- **pandas**: Data processing
- **PyPDF2**: PDF parsing
- **Pillow**: Image processing

#### Testing
- **pytest**: Test framework
- **pytest-asyncio**: Async test support
- **hypothesis**: Property-based testing
- **pytest-cov**: Coverage reporting
- **httpx**: Async HTTP client for tests

#### Development Tools
- **black**: Code formatting
- **ruff**: Fast linting
- **mypy**: Static type checking
- **pre-commit**: Git hooks

### Frontend Stack

#### Core Framework
- **Next.js 15**: React framework
  - App Router (RSC)
  - Server Actions
  - Streaming SSR
  - Built-in optimization

#### Language & Runtime
- **TypeScript 5.3+**: Type-safe JavaScript
  - Strict mode
  - Path aliases
  - Decorators

#### UI Framework & Styling
- **React 18**: UI library
  - Server Components
  - Suspense
  - Concurrent rendering

- **Tailwind CSS 3.4**: Utility-first CSS
  - JIT compiler
  - Custom design system
  - Dark mode support

- **shadcn/ui**: Component library
  - Radix UI primitives
  - Accessible components
  - Customizable

#### Workflow Builder
- **React Flow 11**: Visual workflow editor
  - Drag-and-drop
  - Custom nodes
  - Mini-map
  - Controls

#### Animation & Motion
- **Framer Motion 10**: Animation library
  - Declarative animations
  - Gestures
  - Layout animations
  - Variants

#### State Management
- **Zustand**: Lightweight state management
  - Simple API
  - TypeScript support
  - Middleware support

#### Data Fetching
- **TanStack Query (React Query)**: Server state management
  - Caching
  - Automatic refetching
  - Optimistic updates
  - Pagination

#### Form Handling
- **React Hook Form**: Form management
  - Performance optimized
  - Validation
  - TypeScript support

- **Zod**: Schema validation
  - Type inference
  - Composable schemas
  - Error messages

#### Real-time Communication
- **Socket.IO Client**: WebSocket client
  - Auto-reconnection
  - Room support
  - Binary support

#### Testing
- **Vitest**: Unit test framework
  - Fast execution
  - ESM support
  - Compatible with Jest

- **React Testing Library**: Component testing
  - User-centric tests
  - Accessibility focus

- **Playwright**: E2E testing
  - Multi-browser
  - Auto-wait
  - Screenshots

#### Development Tools
- **ESLint**: Linting
- **Prettier**: Code formatting
- **TypeScript ESLint**: TypeScript linting
- **Husky**: Git hooks

### Infrastructure Stack

#### Containerization
- **Docker 24+**: Containerization
- **Docker Compose**: Multi-container orchestration

#### Reverse Proxy
- **Nginx**: Reverse proxy and static file serving
  - Load balancing
  - SSL termination
  - Caching

#### Monitoring (Future)
- **Prometheus**: Metrics collection
- **Grafana**: Metrics visualization
- **Sentry**: Error tracking

#### CI/CD
- **GitHub Actions**: CI/CD pipeline
  - Automated testing
  - Docker builds
  - Deployment automation

### Development Environment

```bash
# Backend
Python 3.12
Poetry or pip for dependency management
Virtual environment (venv)

# Frontend
Node.js 20 LTS
npm or pnpm for package management

# Database
PostgreSQL 16
Redis 7

# Tools
Docker Desktop
VS Code or PyCharm/WebStorm
Git
```

### Package Versions

```toml
# backend/pyproject.toml
[tool.poetry.dependencies]
python = "^3.12"
fastapi = "^0.104.0"
uvicorn = {extras = ["standard"], version = "^0.24.0"}
sqlalchemy = "^2.0.0"
alembic = "^1.12.0"
asyncpg = "^0.29.0"
redis = "^5.0.0"
python-jose = {extras = ["cryptography"], version = "^3.3.0"}
passlib = {extras = ["bcrypt"], version = "^1.7.4"}
playwright = "^1.40.0"
langchain = "^0.1.0"
langgraph = "^0.0.20"
anthropic = "^0.7.0"
google-generativeai = "^0.3.0"
openpyxl = "^3.1.0"
pandas = "^2.1.0"
pypdf2 = "^3.0.0"
pillow = "^10.1.0"
pydantic = "^2.5.0"
pydantic-settings = "^2.1.0"

[tool.poetry.group.dev.dependencies]
pytest = "^7.4.0"
pytest-asyncio = "^0.21.0"
pytest-cov = "^4.1.0"
hypothesis = "^6.92.0"
httpx = "^0.25.0"
black = "^23.12.0"
ruff = "^0.1.0"
mypy = "^1.7.0"
```

```json
// frontend/package.json
{
  "dependencies": {
    "next": "^15.0.0",
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "typescript": "^5.3.0",
    "tailwindcss": "^3.4.0",
    "@radix-ui/react-*": "latest",
    "reactflow": "^11.10.0",
    "framer-motion": "^10.16.0",
    "zustand": "^4.4.0",
    "@tanstack/react-query": "^5.14.0",
    "react-hook-form": "^7.49.0",
    "zod": "^3.22.0",
    "socket.io-client": "^4.6.0",
    "lucide-react": "^0.300.0",
    "date-fns": "^3.0.0"
  },
  "devDependencies": {
    "@types/node": "^20.10.0",
    "@types/react": "^18.2.0",
    "vitest": "^1.0.0",
    "@testing-library/react": "^14.1.0",
    "@playwright/test": "^1.40.0",
    "eslint": "^8.56.0",
    "eslint-config-next": "^15.0.0",
    "prettier": "^3.1.0",
    "autoprefixer": "^10.4.0",
    "postcss": "^8.4.0"
  }
}
```

---

## Implementation Phases

### Fase 1: Fundação e Infraestrutura (Semanas 1-2)

**Objetivo**: Estabelecer a base do projeto com monorepo, Clean Architecture, autenticação e infraestrutura Docker.

#### 1.1 Setup do Monorepo

**Tarefas**:
- Criar estrutura de diretórios do monorepo
- Configurar backend com Poetry/pip
- Configurar frontend com Next.js 15
- Setup de linting e formatting (black, ruff, eslint, prettier)
- Configurar pre-commit hooks
- Criar README.md com instruções de setup

**Estrutura**:
```
autorpa-studio/
├── backend/
│   ├── src/
│   ├── tests/
│   ├── pyproject.toml
│   ├── Dockerfile
│   └── .env.example
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   ├── Dockerfile
│   └── .env.example
├── docker-compose.yml
├── .gitignore
└── README.md
```

**Entregáveis**:
- Monorepo funcional
- Scripts de desenvolvimento (dev, test, lint)
- Documentação de setup

#### 1.2 Clean Architecture Backend

**Tarefas**:
- Implementar estrutura de camadas (domain, application, infrastructure, presentation)
- Criar entidades base: User, Tenant
- Implementar interfaces de repositórios
- Setup de dependency injection
- Configurar SQLAlchemy com PostgreSQL
- Criar migrations iniciais com Alembic

**Entregáveis**:
- Estrutura Clean Architecture completa
- Entidades de domínio User e Tenant
- Database schema inicial
- Migrations funcionando

#### 1.3 Autenticação JWT + RBAC

**Tarefas**:
- Implementar JWT service (geração e validação)
- Implementar password hashing com bcrypt
- Criar endpoints: POST /auth/register, POST /auth/login, POST /auth/refresh
- Implementar middleware de autenticação
- Implementar RBAC com roles: Admin, Developer, Viewer
- Criar testes unitários e de integração

**Entregáveis**:
- Sistema de autenticação completo
- RBAC funcional
- Testes com cobertura > 80%

#### 1.4 Multi-Tenancy

**Tarefas**:
- Implementar isolamento de dados por tenant_id
- Criar middleware de tenant isolation
- Adicionar filtros automáticos em queries
- Implementar testes de isolamento entre tenants

**Entregáveis**:
- Multi-tenancy funcional
- Testes de isolamento passando

#### 1.5 Docker Compose Completo

**Tarefas**:
- Criar Dockerfile para backend (multi-stage)
- Criar Dockerfile para frontend (multi-stage)
- Configurar docker-compose.yml com: frontend, backend, postgres, redis, nginx
- Configurar health checks
- Configurar volumes para persistência
- Criar .env.example com todas as variáveis

**Entregáveis**:
- Docker Compose funcional
- Ambiente completo sobe com `docker-compose up`
- Documentação de variáveis de ambiente

#### 1.6 Frontend Base + Design System

**Tarefas**:
- Setup Next.js 15 com App Router
- Configurar Tailwind CSS + shadcn/ui
- Implementar tema dark mode
- Criar componentes base: Button, Input, Card, Modal, Toast
- Implementar layout principal com sidebar
- Criar páginas de login e registro
- Integrar com API de autenticação

**Entregáveis**:
- Frontend funcional com autenticação
- Design system base implementado
- Dark mode funcional

**Critérios de Aceitação da Fase 1**:
- ✅ `docker-compose up` inicia todo o ambiente
- ✅ Frontend acessível em http://localhost:3000
- ✅ Backend acessível em http://localhost:8000
- ✅ Usuário consegue registrar, fazer login e receber JWT
- ✅ Multi-tenancy funciona (dados isolados entre tenants)
- ✅ Testes passando com cobertura > 80% em auth

---

### Fase 2: Workflow Builder Visual (Semanas 3-4)

**Objetivo**: Implementar o editor visual de workflows com React Flow.

#### 2.1 Domain Layer - Workflow Entities

**Tarefas**:
- Criar entidades: Workflow, Node, Edge
- Implementar value objects: NodeType, ExecutionStatus
- Criar Workflow Parser com validação
- Implementar detecção de ciclos
- Criar Workflow Pretty Printer
- Implementar testes unitários e property-based tests

**Entregáveis**:
- Entidades de domínio completas
- Parser e Pretty Printer funcionais
- Property tests para round-trip

#### 2.2 Application Layer - Workflow Use Cases

**Tarefas**:
- Implementar CreateWorkflowUseCase
- Implementar GetWorkflowUseCase
- Implementar ListWorkflowsUseCase
- Implementar UpdateWorkflowUseCase
- Implementar DeleteWorkflowUseCase
- Criar DTOs com Pydantic
- Implementar testes de use cases

**Entregáveis**:
- Use cases completos
- DTOs validados
- Testes de aplicação

#### 2.3 Infrastructure Layer - Workflow Repository

**Tarefas**:
- Implementar WorkflowRepositoryImpl com SQLAlchemy
- Criar migrations para tabela workflows
- Implementar queries com filtro por tenant
- Criar testes de integração com database

**Entregáveis**:
- Repository funcional
- Migrations aplicadas
- Testes de integração

#### 2.4 Presentation Layer - Workflow API

**Tarefas**:
- Criar router /workflows com endpoints CRUD
- Implementar schemas de request/response
- Adicionar validação e error handling
- Documentar endpoints no OpenAPI
- Criar testes de API

**Entregáveis**:
- API REST completa
- Documentação OpenAPI
- Testes de API

#### 2.5 Frontend - Workflow Builder Component

**Tarefas**:
- Integrar React Flow
- Criar NodePalette com tipos de nodes
- Implementar drag-and-drop de nodes
- Criar NodeConfigPanel para configuração
- Implementar conexão de nodes (edges)
- Adicionar undo/redo
- Implementar auto-save
- Criar custom nodes para cada tipo

**Entregáveis**:
- Workflow Builder funcional
- Drag-and-drop funcionando
- Configuração de nodes

#### 2.6 Frontend - Workflow Management

**Tarefas**:
- Criar página de listagem de workflows
- Implementar filtros e busca
- Criar página de criação/edição
- Integrar com API backend
- Adicionar validação client-side com Zod
- Implementar feedback visual (loading, errors, success)

**Entregáveis**:
- CRUD de workflows completo no frontend
- Validação funcionando
- UX polida

**Critérios de Aceitação da Fase 2**:
- ✅ Usuário consegue criar workflow visualmente
- ✅ Drag-and-drop de nodes funciona
- ✅ Nodes podem ser conectados
- ✅ Configuração de nodes funciona
- ✅ Workflow é salvo e carregado corretamente
- ✅ Validação detecta erros (ciclos, nodes inválidos)
- ✅ Undo/redo funciona
- ✅ Property tests de round-trip passam

---

### Fase 3: Execution Engine (Semanas 5-6)

**Objetivo**: Implementar o motor de execução de workflows em background.

#### 3.1 Domain Layer - Execution Entities

**Tarefas**:
- Criar entidades: Execution, ExecutionLog
- Implementar ExecutionEngine service interface
- Criar estratégias de retry
- Implementar testes unitários

**Entregáveis**:
- Entidades de execução
- Interfaces de serviços

#### 3.2 Infrastructure Layer - Redis Queue

**Tarefas**:
- Implementar RedisQueue para enfileirar execuções
- Criar ExecutionWorker para processar fila
- Implementar retry com backoff exponencial
- Configurar concorrência (10 workers por tenant)

**Entregáveis**:
- Sistema de filas funcional
- Workers processando execuções

#### 3.3 Infrastructure Layer - Playwright Integration

**Tarefas**:
- Criar PlaywrightAdapter
- Implementar ações: navigate, click, type, extract
- Implementar captura de screenshots
- Configurar timeouts e waits
- Criar testes de integração

**Entregáveis**:
- Playwright integrado
- Ações básicas funcionando

#### 3.4 Application Layer - Execution Use Cases

**Tarefas**:
- Implementar StartExecutionUseCase
- Implementar GetExecutionStatusUseCase
- Implementar ListExecutionsUseCase
- Implementar CancelExecutionUseCase
- Criar DTOs

**Entregáveis**:
- Use cases de execução
- DTOs validados

#### 3.5 Presentation Layer - Execution API

**Tarefas**:
- Criar router /executions
- Implementar WebSocket para updates em tempo real
- Criar endpoints: POST /executions, GET /executions/:id, GET /executions
- Adicionar streaming de logs

**Entregáveis**:
- API de execuções
- WebSocket funcional

#### 3.6 Frontend - Execution Dashboard

**Tarefas**:
- Criar página de listagem de execuções
- Implementar filtros (status, data, workflow)
- Criar página de detalhes de execução
- Exibir logs em tempo real via WebSocket
- Criar timeline de screenshots
- Adicionar gráficos de métricas

**Entregáveis**:
- Dashboard de execuções
- Monitoramento em tempo real

**Critérios de Aceitação da Fase 3**:
- ✅ Usuário consegue executar workflow
- ✅ Execução roda em background
- ✅ Logs aparecem em tempo real
- ✅ Screenshots são capturados
- ✅ Retry automático funciona
- ✅ Múltiplas execuções paralelas funcionam
- ✅ Isolamento entre tenants mantido

---

### Fase 4: AI Agent e Recording Mode (Semanas 7-8)

**Objetivo**: Implementar criação de workflows via IA e modo de gravação.

#### 4.1 Infrastructure Layer - LLM Integration

**Tarefas**:
- Criar LLMClient para Anthropic Claude
- Criar LLMClient para Google Gemini
- Implementar fallback entre providers
- Configurar timeouts e rate limiting
- Criar testes com mocks

**Entregáveis**:
- Integração com LLMs
- Fallback funcional

#### 4.2 Infrastructure Layer - LangGraph Setup

**Tarefas**:
- Configurar LangGraph
- Criar agentes: WorkflowGenerator, ActionAnalyzer
- Implementar state management
- Criar tools para agentes

**Entregáveis**:
- LangGraph configurado
- Agentes básicos funcionando

#### 4.3 Application Layer - AI Agent Use Cases

**Tarefas**:
- Implementar GenerateWorkflowFromTextUseCase
- Implementar ConvertRecordingToWorkflowUseCase
- Criar prompts otimizados
- Implementar validação de workflows gerados

**Entregáveis**:
- Use cases de IA
- Prompts otimizados

#### 4.4 Presentation Layer - AI Agent API

**Tarefas**:
- Criar router /ai-agent
- Implementar POST /ai-agent/generate
- Implementar streaming de resposta
- Adicionar rate limiting

**Entregáveis**:
- API de IA funcional
- Rate limiting configurado

#### 4.5 Frontend - AI Workflow Generator

**Tarefas**:
- Criar interface de input de texto
- Implementar streaming de resposta
- Exibir workflow gerado no builder
- Permitir edição do workflow gerado

**Entregáveis**:
- Interface de geração por IA
- Streaming funcional

#### 4.6 Frontend - Recording Mode

**Tarefas**:
- Criar interface de gravação
- Implementar captura de ações do usuário
- Exibir preview das ações capturadas
- Integrar com AI Agent para conversão
- Permitir edição do workflow gravado

**Entregáveis**:
- Recording mode funcional
- Conversão para workflow

**Critérios de Aceitação da Fase 4**:
- ✅ Usuário descreve automação em texto e recebe workflow
- ✅ Recording mode captura ações do usuário
- ✅ Ações gravadas são convertidas em workflow
- ✅ Workflows gerados são válidos e executáveis
- ✅ Streaming de resposta funciona
- ✅ Rate limiting protege API

---

### Fase 5: Nodes Avançados (Semanas 9-10)

**Objetivo**: Implementar nodes especializados (AI Decision, Conditional, Extract Data, etc.).

#### 5.1 AI Decision Node

**Tarefas**:
- Implementar AI Decision Node no backend
- Integrar com LLM multimodal
- Capturar screenshot e enviar para LLM
- Implementar múltiplos branches de saída
- Criar custom node no frontend
- Adicionar configuração de prompt

**Entregáveis**:
- AI Decision Node funcional
- Integração com LLM

#### 5.2 Conditional Node

**Tarefas**:
- Implementar Conditional Node no backend
- Criar expression evaluator
- Suportar operadores: ==, !=, >, <, >=, <=, contains, etc.
- Suportar operadores lógicos: AND, OR, NOT
- Implementar acesso a variáveis de contexto
- Criar custom node no frontend
- Adicionar editor de expressões

**Entregáveis**:
- Conditional Node funcional
- Expression evaluator robusto

#### 5.3 Extract Data Node

**Tarefas**:
- Implementar Extract Data Node no backend
- Suportar seletores CSS
- Suportar extração de múltiplos elementos
- Implementar transformações (trim, uppercase, etc.)
- Suportar extração de tabelas
- Criar custom node no frontend

**Entregáveis**:
- Extract Data Node funcional
- Extração de dados robusta

#### 5.4 Excel Operation Node

**Tarefas**:
- Implementar Excel Operation Node no backend
- Suportar leitura com openpyxl/pandas
- Suportar escrita preservando formatação
- Suportar múltiplas abas
- Suportar fórmulas básicas
- Criar custom node no frontend

**Entregáveis**:
- Excel Operation Node funcional
- Operações de Excel completas

#### 5.5 WhatsApp Send Node

**Tarefas**:
- Integrar com WhatsApp Business API ou whatsapp-web.js
- Implementar WhatsApp Send Node
- Suportar texto, imagens e documentos
- Implementar templates de mensagem
- Configurar rate limiting
- Criar custom node no frontend

**Entregáveis**:
- WhatsApp Send Node funcional
- Integração com WhatsApp

**Critérios de Aceitação da Fase 5**:
- ✅ AI Decision Node toma decisões baseadas em screenshots
- ✅ Conditional Node avalia expressões corretamente
- ✅ Extract Data Node extrai dados de páginas web
- ✅ Excel Operation Node lê e escreve planilhas
- ✅ WhatsApp Send Node envia mensagens
- ✅ Todos os nodes têm UI de configuração

---

### Fase 6: Document Intelligence (Semana 11)

**Objetivo**: Implementar extração inteligente de dados de documentos.

#### 6.1 Document Upload e Storage

**Tarefas**:
- Criar entidade Document
- Implementar upload de arquivos
- Configurar storage (local ou S3)
- Validar formatos e tamanhos
- Criar API de upload

**Entregáveis**:
- Sistema de upload funcional
- Storage configurado

#### 6.2 Document Processing

**Tarefas**:
- Implementar processamento de PDF com LLM
- Implementar processamento de Excel com pandas
- Implementar OCR de imagens com LLM
- Criar workers para processamento assíncrono
- Implementar extração de campos comuns

**Entregáveis**:
- Processamento de documentos funcional
- Extração de dados estruturados

#### 6.3 Frontend - Document Management

**Tarefas**:
- Criar página de upload de documentos
- Exibir lista de documentos processados
- Exibir dados extraídos
- Permitir download de resultados em JSON

**Entregáveis**:
- Interface de documentos
- Visualização de dados extraídos

**Critérios de Aceitação da Fase 6**:
- ✅ Usuário faz upload de PDF e recebe dados extraídos
- ✅ Usuário faz upload de Excel e recebe dados estruturados
- ✅ Usuário faz upload de imagem e recebe OCR
- ✅ Processamento é assíncrono
- ✅ Dados extraídos são estruturados e úteis

---

### Fase 7: Logging, Auditoria e Polimento (Semana 12)

**Objetivo**: Implementar logging avançado, auditoria e polir a aplicação.

#### 7.1 Logging Avançado

**Tarefas**:
- Implementar logging estruturado em JSON
- Adicionar contexto (tenant_id, user_id) em todos os logs
- Configurar níveis de log
- Implementar sanitização de dados sensíveis
- Criar índices no database para busca de logs

**Entregáveis**:
- Sistema de logging robusto
- Logs estruturados e pesquisáveis

#### 7.2 Auditoria

**Tarefas**:
- Criar tabela audit_logs
- Implementar middleware de auditoria
- Registrar todas as ações importantes
- Criar API de busca de logs
- Criar interface de auditoria (Admin only)

**Entregáveis**:
- Sistema de auditoria completo
- Interface de busca de logs

#### 7.3 Testes E2E

**Tarefas**:
- Criar suite de testes E2E com Playwright
- Testar fluxos críticos: login, criar workflow, executar, ver resultados
- Configurar CI para rodar E2E
- Atingir cobertura de caminhos críticos

**Entregáveis**:
- Testes E2E completos
- CI rodando testes

#### 7.4 Documentação

**Tarefas**:
- Escrever README.md completo
- Criar ARCHITECTURE.md
- Criar CONTRIBUTING.md
- Documentar variáveis de ambiente
- Criar exemplos de workflows
- Gravar vídeo demo

**Entregáveis**:
- Documentação completa
- Exemplos funcionais

#### 7.5 Performance e Otimização

**Tarefas**:
- Otimizar queries do database (índices, N+1)
- Implementar caching com Redis
- Otimizar bundle do frontend
- Implementar lazy loading de componentes
- Configurar CDN para assets estáticos

**Entregáveis**:
- Performance otimizada
- Métricas de performance

#### 7.6 UI/UX Polimento

**Tarefas**:
- Revisar e melhorar animações
- Adicionar loading states em todas as ações
- Melhorar feedback visual (toasts, confirmações)
- Testar responsividade em diferentes telas
- Revisar acessibilidade (WCAG 2.1 AA)
- Adicionar empty states
- Melhorar error messages

**Entregáveis**:
- UI polida e profissional
- UX consistente

**Critérios de Aceitação da Fase 7**:
- ✅ Logs estruturados e pesquisáveis
- ✅ Auditoria registra todas as ações
- ✅ Testes E2E passando
- ✅ Documentação completa
- ✅ Performance otimizada (< 2s para carregar páginas)
- ✅ UI polida e responsiva
- ✅ Acessibilidade WCAG 2.1 AA

---

## Summary

Este documento de design apresenta a arquitetura completa do AutoRPA Studio, uma plataforma profissional de RPA com IA integrada.

### Principais Decisões de Design

1. **Clean Architecture**: Separação clara de responsabilidades em camadas (domain, application, infrastructure, presentation)
2. **Feature-First**: Organização por features para escalabilidade
3. **Multi-Tenancy**: Isolamento completo de dados entre organizações
4. **Property-Based Testing**: Testes de propriedades universais para garantir correção
5. **Async/Await**: Arquitetura assíncrona para performance
6. **Type Safety**: TypeScript no frontend e type hints no backend
7. **Modern Stack**: Next.js 15, FastAPI, PostgreSQL, Redis, Playwright

### Fases de Implementação

- **Fase 1** (2 semanas): Fundação - Monorepo, Clean Architecture, Auth, Docker
- **Fase 2** (2 semanas): Workflow Builder Visual
- **Fase 3** (2 semanas): Execution Engine
- **Fase 4** (2 semanas): AI Agent e Recording Mode
- **Fase 5** (2 semanas): Nodes Avançados
- **Fase 6** (1 semana): Document Intelligence
- **Fase 7** (1 semana): Logging, Auditoria e Polimento

**Total**: 12 semanas (~3 meses)

### Próximos Passos

1. Revisar e aprovar este documento de design
2. Criar tasks detalhadas para Fase 1
3. Iniciar implementação seguindo as fases definidas
4. Realizar revisões ao final de cada fase
5. Ajustar plano conforme necessário baseado em feedback

