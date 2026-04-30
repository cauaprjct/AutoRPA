"""
Dependency Injection Container for AutoRPA Studio Backend.

This module provides factory functions for creating and injecting dependencies
throughout the application following Clean Architecture principles.

Requirements: 17.8 - Dependency injection for inversión of control
"""

from typing import AsyncGenerator
from functools import lru_cache

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

# Infrastructure
from ...infrastructure.database.connection import get_db
from ...infrastructure.config.settings import Settings, get_settings

# Auth Feature - Repositories
from ...features.auth.domain.repositories.user_repository import UserRepository
from ...features.auth.domain.repositories.tenant_repository import TenantRepository
from ...features.auth.infrastructure.repositories.user_repository_impl import UserRepositoryImpl
from ...features.auth.infrastructure.repositories.tenant_repository_impl import TenantRepositoryImpl

# Auth Feature - Services
from ...features.auth.infrastructure.services.password_service import PasswordService
from ...features.auth.infrastructure.services.jwt_service import JWTService

# Auth Feature - Use Cases
from ...features.auth.application.use_cases.register import RegisterUserUseCase
from ...features.auth.application.use_cases.login import LoginUserUseCase
from ...features.auth.application.use_cases.refresh_token import RefreshTokenUseCase

# Workflow Feature - Repositories
from ...features.workflows.domain.repositories.workflow_repository import WorkflowRepository
from ...features.workflows.infrastructure.repositories.workflow_repository_impl import WorkflowRepositoryImpl

# Workflow Feature - Use Cases
from ...features.workflows.application.use_cases.create_workflow import CreateWorkflowUseCase
from ...features.workflows.application.use_cases.list_workflows import ListWorkflowsUseCase
from ...features.workflows.application.use_cases.update_workflow import UpdateWorkflowUseCase
from ...features.workflows.application.use_cases.get_workflow import GetWorkflowUseCase
from ...features.workflows.application.use_cases.delete_workflow import DeleteWorkflowUseCase

# Execution Feature - Repositories
from ...features.executions.domain.repositories.execution_repository import ExecutionRepository
from ...features.executions.infrastructure.repositories.execution_repository_impl import ExecutionRepositoryImpl

# Execution Feature - Use Cases
from ...features.executions.application.use_cases.create_execution import CreateExecutionUseCase
from ...features.executions.application.use_cases.list_executions import ListExecutionsUseCase
from ...features.executions.application.use_cases.get_execution import GetExecutionUseCase
from ...features.executions.application.use_cases.cancel_execution import CancelExecutionUseCase

# AI Agents Feature
from ...features.ai_agents.infrastructure.services.ai_agent_service import AIAgentService
from ...features.ai_agents.application.use_cases.generate_workflow import GenerateWorkflowUseCase
from ...features.ai_agents.application.use_cases.chat_agent import ChatUseCase


# ============================================================================
# Service Factories (Singleton Pattern)
# ============================================================================

@lru_cache()
def get_password_service() -> PasswordService:
    """
    Factory function for PasswordService (singleton).

    Creates a password service with bcrypt hashing configured
    from application settings.

    Returns:
        PasswordService instance
    """
    settings = get_settings()
    return PasswordService(salt_rounds=settings.bcrypt_salt_rounds)


@lru_cache()
def get_jwt_service() -> JWTService:
    """
    Factory function for JWTService (singleton).

    Creates a JWT service configured with secret key and expiration
    times from application settings.

    Returns:
        JWTService instance
    """
    settings = get_settings()
    return JWTService(
        secret_key=settings.jwt_secret,
        algorithm=settings.jwt_algorithm,
        access_token_expire_minutes=settings.jwt_access_token_expire_minutes,
        refresh_token_expire_days=settings.jwt_refresh_token_expire_days,
    )


# ============================================================================
# Repository Factories (Per-Request Pattern)
# ============================================================================

def get_user_repository(
    db: AsyncSession = Depends(get_db)
) -> UserRepository:
    """
    Factory function for UserRepository (per-request).
    
    Creates a new user repository instance for each request
    with the current database session.
    
    Args:
        db: Database session from dependency injection
    
    Returns:
        UserRepository implementation
    """
    return UserRepositoryImpl(session=db)


def get_tenant_repository(
    db: AsyncSession = Depends(get_db)
) -> TenantRepository:
    """
    Factory function for TenantRepository (per-request).
    
    Creates a new tenant repository instance for each request
    with the current database session.
    
    Args:
        db: Database session from dependency injection
    
    Returns:
        TenantRepository implementation
    """
    return TenantRepositoryImpl(session=db)


def get_workflow_repository(
    db: AsyncSession = Depends(get_db)
) -> WorkflowRepository:
    """Factory function for WorkflowRepository (per-request)."""
    return WorkflowRepositoryImpl(session=db)


# ============================================================================
# Use Case Factories (Per-Request Pattern)
# ============================================================================

def get_register_user_use_case(
    user_repository: UserRepository = Depends(get_user_repository),
    password_service: PasswordService = Depends(get_password_service),
) -> RegisterUserUseCase:
    """
    Factory function for RegisterUserUseCase (per-request).
    
    Creates a user registration use case with injected dependencies.
    
    Args:
        user_repository: User repository implementation
        password_service: Password hashing service
    
    Returns:
        RegisterUserUseCase instance
    """
    return RegisterUserUseCase(
        user_repository=user_repository,
        password_service=password_service,
    )


def get_login_user_use_case(
    user_repository: UserRepository = Depends(get_user_repository),
    password_service: PasswordService = Depends(get_password_service),
    jwt_service: JWTService = Depends(get_jwt_service),
) -> LoginUserUseCase:
    """
    Factory function for LoginUserUseCase (per-request).
    
    Creates a user login use case with injected dependencies.
    
    Args:
        user_repository: User repository implementation
        password_service: Password hashing service
        jwt_service: JWT token service
    
    Returns:
        LoginUserUseCase instance
    """
    return LoginUserUseCase(
        user_repository=user_repository,
        password_service=password_service,
        jwt_service=jwt_service,
    )


def get_refresh_token_use_case(
    user_repository: UserRepository = Depends(get_user_repository),
    jwt_service: JWTService = Depends(get_jwt_service),
) -> RefreshTokenUseCase:
    """
    Factory function for RefreshTokenUseCase (per-request).
    
    Creates a token refresh use case with injected dependencies.
    
    Args:
        user_repository: User repository implementation
        jwt_service: JWT token service
    
    Returns:
        RefreshTokenUseCase instance
    """
    return RefreshTokenUseCase(
        user_repository=user_repository,
        jwt_service=jwt_service,
    )


def get_create_workflow_use_case(
    workflow_repository: WorkflowRepository = Depends(get_workflow_repository),
) -> CreateWorkflowUseCase:
    """Factory function for CreateWorkflowUseCase (per-request)."""
    return CreateWorkflowUseCase(workflow_repository=workflow_repository)


def get_list_workflows_use_case(
    workflow_repository: WorkflowRepository = Depends(get_workflow_repository),
) -> ListWorkflowsUseCase:
    """Factory function for ListWorkflowsUseCase (per-request)."""
    return ListWorkflowsUseCase(workflow_repository=workflow_repository)


def get_update_workflow_use_case(
    workflow_repository: WorkflowRepository = Depends(get_workflow_repository),
) -> UpdateWorkflowUseCase:
    """Factory function for UpdateWorkflowUseCase (per-request)."""
    return UpdateWorkflowUseCase(workflow_repository=workflow_repository)


def get_get_workflow_use_case(
    workflow_repository: WorkflowRepository = Depends(get_workflow_repository),
) -> GetWorkflowUseCase:
    """Factory function for GetWorkflowUseCase (per-request)."""
    return GetWorkflowUseCase(workflow_repository=workflow_repository)


def get_delete_workflow_use_case(
    workflow_repository: WorkflowRepository = Depends(get_workflow_repository),
) -> DeleteWorkflowUseCase:
    """Factory function for DeleteWorkflowUseCase (per-request)."""
    return DeleteWorkflowUseCase(workflow_repository=workflow_repository)


def get_execution_repository(
    db: AsyncSession = Depends(get_db)
) -> ExecutionRepository:
    """Factory function for ExecutionRepository (per-request)."""
    return ExecutionRepositoryImpl(session=db)


def get_create_execution_use_case(
    execution_repository: ExecutionRepository = Depends(get_execution_repository),
) -> CreateExecutionUseCase:
    """Factory function for CreateExecutionUseCase (per-request)."""
    return CreateExecutionUseCase(execution_repository=execution_repository)


def get_list_executions_use_case(
    execution_repository: ExecutionRepository = Depends(get_execution_repository),
) -> ListExecutionsUseCase:
    """Factory function for ListExecutionsUseCase (per-request)."""
    return ListExecutionsUseCase(execution_repository=execution_repository)


def get_get_execution_use_case(
    execution_repository: ExecutionRepository = Depends(get_execution_repository),
) -> GetExecutionUseCase:
    """Factory function for GetExecutionUseCase (per-request)."""
    return GetExecutionUseCase(execution_repository=execution_repository)


def get_cancel_execution_use_case(
    execution_repository: ExecutionRepository = Depends(get_execution_repository),
) -> CancelExecutionUseCase:
    """Factory function for CancelExecutionUseCase (per-request)."""
    return CancelExecutionUseCase(execution_repository=execution_repository)


@lru_cache()
def get_ai_agent_service() -> AIAgentService:
    """Factory function for AIAgentService (singleton)."""
    settings = get_settings()
    api_key = settings.llm_api_key if settings.llm_provider == "anthropic" else None
    return AIAgentService(api_key=api_key)


def get_generate_workflow_use_case(
    ai_service: AIAgentService = Depends(get_ai_agent_service),
) -> GenerateWorkflowUseCase:
    """Factory function for GenerateWorkflowUseCase (per-request)."""
    return GenerateWorkflowUseCase(ai_service=ai_service)


def get_chat_use_case(
    ai_service: AIAgentService = Depends(get_ai_agent_service),
) -> ChatUseCase:
    """Factory function for ChatUseCase (per-request)."""
    return ChatUseCase(ai_service=ai_service)


# ============================================================================
# Dependency Injection Summary
# ============================================================================

"""
Dependency Injection Pattern Summary:

1. **Singleton Services** (cached with @lru_cache):
   - PasswordService: Stateless password hashing service
   - JWTService: Stateless JWT token service
   - Settings: Application configuration
   
   These services are created once and reused across all requests
   for performance optimization.

2. **Per-Request Repositories** (created for each request):
   - UserRepository: Requires database session (per-request)
   - TenantRepository: Requires database session (per-request)
   
   These repositories are created for each request with a fresh
   database session to ensure proper transaction isolation.

3. **Per-Request Use Cases** (created for each request):
   - RegisterUserUseCase: Orchestrates user registration logic
   - LoginUserUseCase: Orchestrates user login logic
   - RefreshTokenUseCase: Orchestrates token refresh logic
   
   These use cases are created for each request and receive
   their dependencies through constructor injection.

Usage in FastAPI Endpoints:
```python
@router.post("/register")
async def register(
    data: RegisterRequest,
    use_case: RegisterUserUseCase = Depends(get_register_user_use_case)
):
    result = await use_case.execute(dto)
    return result
```

Benefits:
- Clean separation of concerns
- Easy testing with mock dependencies
- Flexible configuration through settings
- Proper resource management (database sessions)
- Type-safe dependency injection
"""
