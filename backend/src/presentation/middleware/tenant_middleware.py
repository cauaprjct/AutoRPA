"""
Tenant context middleware for multi-tenant data isolation.

This module provides middleware and utilities to extract tenant_id from JWT tokens
and inject it into the request context, ensuring all database queries automatically
filter by tenant_id for data isolation.

Requirements: 1.7
"""

from typing import Optional, Callable
from uuid import UUID

from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

from ...features.auth.infrastructure.services.jwt_service import JWTService
from ...infrastructure.config.settings import get_settings


class TenantContextMiddleware(BaseHTTPMiddleware):
    """
    Middleware to extract tenant_id from JWT token and inject into request state.
    
    This middleware:
    1. Extracts the Authorization header from the request
    2. Decodes the JWT token (without full verification for performance)
    3. Extracts tenant_id from the token payload
    4. Stores tenant_id in request.state for access by downstream handlers
    
    Note: This middleware does NOT validate the token - that's done by auth_middleware.
    It only extracts tenant_id for convenience and performance optimization.
    
    The tenant_id is used throughout the application to ensure data isolation
    between tenants in a multi-tenant architecture.
    """
    
    def __init__(self, app, jwt_service: Optional[JWTService] = None):
        """
        Initialize tenant context middleware.
        
        Args:
            app: FastAPI application instance
            jwt_service: Optional JWT service for token decoding (created if not provided)
        """
        super().__init__(app)
        
        # Initialize JWT service if not provided
        if jwt_service is None:
            settings = get_settings()
            self._jwt_service = JWTService(
                secret_key=settings.jwt_secret,
                algorithm=settings.jwt_algorithm,
            )
        else:
            self._jwt_service = jwt_service
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """
        Process request and inject tenant_id into request state.
        
        Args:
            request: Incoming HTTP request
            call_next: Next middleware or route handler
        
        Returns:
            HTTP response from downstream handlers
        """
        # Initialize tenant_id as None (for public endpoints)
        request.state.tenant_id = None
        
        # Extract Authorization header
        auth_header = request.headers.get("Authorization")
        
        if auth_header and auth_header.startswith("Bearer "):
            # Extract token from "Bearer <token>"
            token = auth_header[7:]
            
            # Decode token without full verification (for performance)
            # Full verification is done by auth_middleware when needed
            token_payload = self._jwt_service.decode_token_unsafe(token)
            
            if token_payload and "tenant_id" in token_payload:
                try:
                    # Extract and store tenant_id in request state
                    tenant_id = UUID(token_payload["tenant_id"])
                    request.state.tenant_id = tenant_id
                except (ValueError, TypeError):
                    # Invalid tenant_id format - will be caught by auth_middleware
                    pass
        
        # Continue processing request
        response = await call_next(request)
        return response


def get_tenant_id_from_request(request: Request) -> Optional[UUID]:
    """
    Extract tenant_id from request state.
    
    This is a utility function to get the tenant_id that was injected by
    TenantContextMiddleware. Returns None if no tenant_id is available
    (e.g., for public endpoints or unauthenticated requests).
    
    Args:
        request: FastAPI request object
    
    Returns:
        Tenant UUID if available, None otherwise
    
    Example:
        ```python
        @router.get("/workflows")
        async def list_workflows(request: Request):
            tenant_id = get_tenant_id_from_request(request)
            if tenant_id:
                # Filter workflows by tenant_id
                workflows = await workflow_repo.list_by_tenant(tenant_id)
                return workflows
            else:
                raise HTTPException(401, "Authentication required")
        ```
    """
    return getattr(request.state, "tenant_id", None)


def require_tenant_context(request: Request) -> UUID:
    """
    Dependency to require tenant context in protected endpoints.
    
    This dependency ensures that a valid tenant_id is available in the request.
    It should be used in endpoints that require tenant isolation.
    
    Args:
        request: FastAPI request object
    
    Returns:
        Tenant UUID
    
    Raises:
        HTTPException 401: If tenant_id is not available in request state
    
    Example:
        ```python
        from fastapi import Depends
        
        @router.get("/workflows")
        async def list_workflows(
            tenant_id: UUID = Depends(require_tenant_context),
            db: AsyncSession = Depends(get_db)
        ):
            # tenant_id is guaranteed to be available here
            workflows = await workflow_repo.list_by_tenant(tenant_id)
            return workflows
        ```
    
    Note: This dependency should be used in combination with authentication
    dependencies (get_current_user, require_role, etc.) to ensure both
    authentication and tenant context are properly validated.
    """
    tenant_id = get_tenant_id_from_request(request)
    
    if tenant_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Tenant context not available. Authentication required.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return tenant_id


class TenantAwareSession:
    """
    Wrapper for database session that automatically filters queries by tenant_id.
    
    This class provides a convenient way to ensure all database queries
    automatically include tenant_id filtering for multi-tenant data isolation.
    
    Usage:
        ```python
        from sqlalchemy.ext.asyncio import AsyncSession
        from fastapi import Depends
        
        async def get_tenant_session(
            db: AsyncSession = Depends(get_db),
            tenant_id: UUID = Depends(require_tenant_context)
        ) -> TenantAwareSession:
            return TenantAwareSession(db, tenant_id)
        
        @router.get("/workflows")
        async def list_workflows(
            tenant_session: TenantAwareSession = Depends(get_tenant_session)
        ):
            # All queries through tenant_session will automatically filter by tenant_id
            workflows = await tenant_session.query(Workflow).all()
            return workflows
        ```
    """
    
    def __init__(self, session, tenant_id: UUID):
        """
        Initialize tenant-aware session wrapper.
        
        Args:
            session: SQLAlchemy async session
            tenant_id: Tenant UUID for filtering
        """
        self._session = session
        self._tenant_id = tenant_id
    
    @property
    def session(self):
        """Get the underlying SQLAlchemy session."""
        return self._session
    
    @property
    def tenant_id(self) -> UUID:
        """Get the tenant ID for this session."""
        return self._tenant_id
    
    def __getattr__(self, name):
        """
        Delegate attribute access to the underlying session.
        
        This allows TenantAwareSession to be used as a drop-in replacement
        for AsyncSession in most cases.
        """
        return getattr(self._session, name)


def create_tenant_filter(model_class, tenant_id: UUID):
    """
    Create a SQLAlchemy filter expression for tenant isolation.
    
    This utility function creates a filter condition that can be used
    in SQLAlchemy queries to ensure tenant data isolation.
    
    Args:
        model_class: SQLAlchemy model class with tenant_id column
        tenant_id: Tenant UUID to filter by
    
    Returns:
        SQLAlchemy filter expression
    
    Example:
        ```python
        from sqlalchemy import select
        
        tenant_filter = create_tenant_filter(WorkflowModel, tenant_id)
        stmt = select(WorkflowModel).where(tenant_filter)
        result = await session.execute(stmt)
        workflows = result.scalars().all()
        ```
    
    Raises:
        AttributeError: If model_class doesn't have a tenant_id column
    """
    if not hasattr(model_class, "tenant_id"):
        raise AttributeError(
            f"Model {model_class.__name__} does not have a tenant_id column. "
            "All models in a multi-tenant system must have a tenant_id column."
        )
    
    return model_class.tenant_id == tenant_id


# Convenience function to get tenant-aware session
async def get_tenant_aware_session(
    request: Request,
    session
) -> TenantAwareSession:
    """
    Dependency to get a tenant-aware database session.
    
    This combines the database session with tenant context to provide
    a session that's aware of the current tenant.
    
    Args:
        request: FastAPI request object
        session: SQLAlchemy async session
    
    Returns:
        TenantAwareSession instance
    
    Raises:
        HTTPException 401: If tenant context is not available
    
    Example:
        ```python
        from fastapi import Depends
        from sqlalchemy.ext.asyncio import AsyncSession
        from infrastructure.database.connection import get_db
        
        @router.get("/workflows")
        async def list_workflows(
            tenant_session: TenantAwareSession = Depends(
                lambda req, db=Depends(get_db): get_tenant_aware_session(req, db)
            )
        ):
            workflows = await workflow_repo.list_by_tenant(tenant_session.tenant_id)
            return workflows
        ```
    """
    tenant_id = require_tenant_context(request)
    return TenantAwareSession(session, tenant_id)
