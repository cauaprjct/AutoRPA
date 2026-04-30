"""
JWT authentication middleware for FastAPI.

This module provides authentication dependencies for protecting endpoints:
- get_current_user: Validates JWT and returns authenticated user
- require_role: Factory for role-based access control (RBAC)

Requirements: 1.3, 1.4, 1.5
"""

from typing import Annotated, Callable
from uuid import UUID

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from ...infrastructure.config.settings import get_settings, Settings
from ...infrastructure.database.connection import get_db
from ...features.auth.infrastructure.services.jwt_service import JWTService
from ...features.auth.infrastructure.repositories.user_repository_impl import UserRepositoryImpl
from ...features.auth.domain.entities.user import User
from ...features.auth.domain.value_objects.user_role import UserRole


# HTTP Bearer token scheme for extracting Authorization header
security = HTTPBearer(
    scheme_name="Bearer",
    description="JWT access token in Authorization header",
    auto_error=False  # We'll handle errors manually for better error messages
)


def get_jwt_service_dependency(settings: Settings = Depends(get_settings)) -> JWTService:
    """
    Dependency to get JWT service instance.
    
    Args:
        settings: Application settings (injected)
    
    Returns:
        JWTService instance configured with settings
    """
    return JWTService(
        secret_key=settings.jwt_secret,
        algorithm=settings.jwt_algorithm,
        access_token_expire_minutes=settings.jwt_access_token_expire_minutes,
        refresh_token_expire_days=settings.jwt_refresh_token_expire_days,
    )


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(security)],
    jwt_service: Annotated[JWTService, Depends(get_jwt_service_dependency)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> User:
    """
    Dependency to get the current authenticated user from JWT token.
    
    This dependency:
    1. Extracts JWT token from Authorization header (Bearer token)
    2. Validates the token using JWT service
    3. Extracts user_id and tenant_id from token payload
    4. Fetches the full user entity from the database
    5. Returns the authenticated user
    
    Args:
        credentials: HTTP Bearer credentials from Authorization header
        jwt_service: JWT service for token validation (injected)
        db: Database session (injected)
    
    Returns:
        User entity of the authenticated user
    
    Raises:
        HTTPException 401: If token is missing, invalid, expired, or user not found
    
    Example:
        ```python
        @router.get("/protected")
        async def protected_endpoint(
            current_user: User = Depends(get_current_user)
        ):
            return {"user_id": current_user.id, "email": current_user.email}
        ```
    """
    # Check if Authorization header is present
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated. Authorization header is missing.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Extract token from credentials
    token = credentials.credentials
    
    # Validate and decode token
    token_payload = jwt_service.verify_token(token, expected_type="access")
    
    if token_payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token. Please login again.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Extract user_id and tenant_id from token payload
    try:
        user_id = UUID(token_payload.sub)
        tenant_id = UUID(token_payload.tenant_id)
    except (ValueError, AttributeError) as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload. Token is malformed.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Fetch user from database
    user_repository = UserRepositoryImpl(session=db)
    user = await user_repository.get_by_id(user_id, tenant_id)
    
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or does not belong to the specified tenant.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Check if user is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account is inactive. Please contact support.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return user


def require_role(*allowed_roles: UserRole) -> Callable:
    """
    Dependency factory for role-based access control (RBAC).
    
    Creates a dependency that checks if the current user has one of the allowed roles.
    Returns 403 Forbidden if the user doesn't have sufficient permissions.
    
    Args:
        *allowed_roles: One or more UserRole values that are allowed to access the endpoint
    
    Returns:
        Dependency function that validates user role
    
    Raises:
        HTTPException 403: If user doesn't have one of the allowed roles
    
    Examples:
        ```python
        # Only admins can access
        @router.delete("/users/{user_id}")
        async def delete_user(
            user_id: UUID,
            current_user: User = Depends(require_role(UserRole.ADMIN))
        ):
            # Delete user logic
            pass
        
        # Admins and developers can access
        @router.post("/workflows")
        async def create_workflow(
            data: CreateWorkflowRequest,
            current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.DEVELOPER))
        ):
            # Create workflow logic
            pass
        
        # All authenticated users can access (no role restriction)
        @router.get("/workflows")
        async def list_workflows(
            current_user: User = Depends(get_current_user)
        ):
            # List workflows logic
            pass
        ```
    """
    async def role_checker(
        current_user: Annotated[User, Depends(get_current_user)]
    ) -> User:
        """
        Check if current user has one of the allowed roles.
        
        Args:
            current_user: Authenticated user (injected)
        
        Returns:
            User entity if role check passes
        
        Raises:
            HTTPException 403: If user doesn't have sufficient permissions
        """
        if current_user.role not in allowed_roles:
            # Build friendly error message
            allowed_role_names = ", ".join(role.value for role in allowed_roles)
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient permissions. Required role(s): {allowed_role_names}. "
                       f"Your role: {current_user.role.value}",
            )
        
        return current_user
    
    return role_checker


def require_permission(permission: str) -> Callable:
    """
    Dependency factory for permission-based access control.
    
    Creates a dependency that checks if the current user has a specific permission.
    This is more granular than role-based checks.
    
    Args:
        permission: Permission string to check (e.g., 'write', 'execute', 'manage_users')
    
    Returns:
        Dependency function that validates user permission
    
    Raises:
        HTTPException 403: If user doesn't have the required permission
    
    Examples:
        ```python
        # Only users with 'execute' permission can access
        @router.post("/executions")
        async def start_execution(
            data: StartExecutionRequest,
            current_user: User = Depends(require_permission('execute'))
        ):
            # Start execution logic
            pass
        
        # Only users with 'manage_users' permission can access
        @router.post("/users")
        async def create_user(
            data: CreateUserRequest,
            current_user: User = Depends(require_permission('manage_users'))
        ):
            # Create user logic
            pass
        ```
    """
    async def permission_checker(
        current_user: Annotated[User, Depends(get_current_user)]
    ) -> User:
        """
        Check if current user has the required permission.
        
        Args:
            current_user: Authenticated user (injected)
        
        Returns:
            User entity if permission check passes
        
        Raises:
            HTTPException 403: If user doesn't have the required permission
        """
        if not current_user.has_permission(permission):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient permissions. Required permission: '{permission}'. "
                       f"Your role '{current_user.role.value}' does not have this permission.",
            )
        
        return current_user
    
    return permission_checker


# Type aliases for cleaner endpoint signatures
CurrentUser = Annotated[User, Depends(get_current_user)]
AdminUser = Annotated[User, Depends(require_role(UserRole.ADMIN))]
DeveloperUser = Annotated[User, Depends(require_role(UserRole.ADMIN, UserRole.DEVELOPER))]
