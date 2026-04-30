"""
FastAPI router for authentication endpoints.

This module provides REST API endpoints for user authentication:
- POST /auth/register - User registration
- POST /auth/login - User login with JWT tokens
- POST /auth/refresh - Refresh access token
- GET /auth/me - Get current user information

Requirements: 1.1, 1.2, 1.3
"""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from .....presentation.dependencies import (
    get_register_user_use_case,
    get_login_user_use_case,
    get_refresh_token_use_case,
)
from .....infrastructure.database.connection import get_db
from .....infrastructure.database.models import User as UserModel
from sqlalchemy import select as sa_select
from .....presentation.middleware.auth_middleware import get_current_user as get_current_user_dependency
from ...application.use_cases.register import RegisterUserUseCase, RegistrationError
from ...application.use_cases.login import LoginUserUseCase, AuthenticationError
from ...application.use_cases.refresh_token import RefreshTokenUseCase, TokenRefreshError
from ...application.dtos.auth_dto import (
    RegisterUserDTO,
    LoginUserDTO,
    RefreshTokenDTO,
    LoginResponseDTO,
    AuthTokensDTO,
    UserResponseDTO,
)
from ...domain.entities.user import User
from ..schemas.auth_schemas import (
    RegisterRequest,
    LoginRequest,
    RefreshTokenRequest,
    LoginResponse,
    TokenResponse,
    UserResponse,
)


# Create router with prefix and tags
router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


# Endpoint implementations
# Note: Dependency injection is now handled by the centralized container
# in backend/src/presentation/dependencies/container.py

@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    description="Create a new user account with email, password, and role. "
                "Email must be unique globally. Password must meet strength requirements.",
    responses={
        201: {
            "description": "User successfully registered",
            "model": UserResponse,
        },
        400: {
            "description": "Invalid input or user already exists",
            "content": {
                "application/json": {
                    "example": {"detail": "User with email user@example.com already exists"}
                }
            },
        },
        422: {
            "description": "Validation error (e.g., weak password, invalid email)",
            "content": {
                "application/json": {
                    "example": {
                        "detail": [
                            {
                                "loc": ["body", "password"],
                                "msg": "Password must contain at least one uppercase letter",
                                "type": "value_error",
                            }
                        ]
                    }
                }
            },
        },
    },
)
async def register(
    request: RegisterRequest,
    use_case: RegisterUserUseCase = Depends(get_register_user_use_case),
) -> UserResponse:
    """
    Register a new user.
    
    Creates a new user account with the provided credentials and information.
    The password is hashed using bcrypt with salt factor 12 before storage.
    
    Args:
        request: Registration request with user details
        use_case: Register user use case (injected)
    
    Returns:
        UserResponse with created user information (without password)
    
    Raises:
        HTTPException 400: If user already exists or registration fails
        HTTPException 422: If validation fails (handled by Pydantic)
    """
    try:
        # Convert request to DTO
        dto = RegisterUserDTO(
            email=request.email,
            password=request.password,
            full_name=request.full_name,
            tenant_id=request.tenant_id,
            role=request.role,
        )
        
        # Execute use case
        user_response = await use_case.execute(dto)
        
        # Convert to response schema
        return UserResponse(
            id=user_response.id,
            tenant_id=user_response.tenant_id,
            email=user_response.email,
            full_name=user_response.full_name,
            role=user_response.role,
            is_active=user_response.is_active,
            created_at=user_response.created_at,
            last_login=user_response.last_login,
        )
        
    except RegistrationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        # Log unexpected errors in production
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred during registration",
        )


@router.post(
    "/login",
    response_model=LoginResponse,
    status_code=status.HTTP_200_OK,
    summary="Login user",
    description="Authenticate user with email and password. "
                "Returns JWT access token (15 min) and refresh token (7 days).",
    responses={
        200: {
            "description": "Login successful",
            "model": LoginResponse,
        },
        401: {
            "description": "Invalid credentials or user inactive",
            "content": {
                "application/json": {
                    "example": {"detail": "Invalid email or password"}
                }
            },
        },
    },
)
async def login(
    request: LoginRequest,
    use_case: LoginUserUseCase = Depends(get_login_user_use_case),
    db: AsyncSession = Depends(get_db),
) -> LoginResponse:
    """
    Login user and return JWT tokens.
    
    Authenticates the user with email and password, then generates:
    - Access token (15 minutes expiration) for API requests
    - Refresh token (7 days expiration) for obtaining new access tokens
    
    Args:
        request: Login request with credentials
        use_case: Login user use case (injected)
    
    Returns:
        LoginResponse with tokens and user information
    
    Raises:
        HTTPException 401: If authentication fails
    """
    try:
        # Resolve tenant_id from email if not provided
        tenant_id = request.tenant_id
        if tenant_id is None:
            stmt = sa_select(UserModel.tenant_id).where(UserModel.email == request.email)
            result = await db.execute(stmt)
            row = result.first()
            if row is None:
                raise AuthenticationError("Invalid email or password")
            tenant_id = row[0]

        # Convert request to DTO
        dto = LoginUserDTO(
            email=request.email,
            password=request.password,
            tenant_id=tenant_id,
        )
        
        # Execute use case
        login_response = await use_case.execute(dto)
        
        # Convert to response schema
        return LoginResponse(
            access_token=login_response.tokens.access_token,
            refresh_token=login_response.tokens.refresh_token,
            token_type=login_response.tokens.token_type,
            expires_in=login_response.tokens.expires_in,
            user=UserResponse(
                id=login_response.user.id,
                tenant_id=login_response.user.tenant_id,
                email=login_response.user.email,
                full_name=login_response.user.full_name,
                role=login_response.user.role,
                is_active=login_response.user.is_active,
                created_at=login_response.user.created_at,
                last_login=login_response.user.last_login,
            ),
        )
        
    except AuthenticationError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )
    except Exception as e:
        # Log unexpected errors in production
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred during login",
        )


@router.post(
    "/refresh",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    summary="Refresh access token",
    description="Exchange a valid refresh token for a new access token and refresh token. "
                "Implements token rotation for enhanced security.",
    responses={
        200: {
            "description": "Token refresh successful",
            "model": TokenResponse,
        },
        401: {
            "description": "Invalid or expired refresh token",
            "content": {
                "application/json": {
                    "example": {"detail": "Invalid or expired refresh token"}
                }
            },
        },
    },
)
async def refresh_token(
    request: RefreshTokenRequest,
    use_case: RefreshTokenUseCase = Depends(get_refresh_token_use_case),
) -> TokenResponse:
    """
    Refresh access token using refresh token.
    
    Validates the refresh token and generates new access and refresh tokens.
    Implements token rotation: the old refresh token is invalidated and a new one is issued.
    
    Args:
        request: Refresh token request
        use_case: Refresh token use case (injected)
    
    Returns:
        TokenResponse with new access and refresh tokens
    
    Raises:
        HTTPException 401: If refresh token is invalid or expired
    """
    try:
        # Convert request to DTO
        dto = RefreshTokenDTO(
            refresh_token=request.refresh_token,
        )
        
        # Execute use case
        tokens = await use_case.execute(dto)
        
        # Convert to response schema
        return TokenResponse(
            access_token=tokens.access_token,
            refresh_token=tokens.refresh_token,
            token_type=tokens.token_type,
            expires_in=tokens.expires_in,
        )
        
    except TokenRefreshError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )
    except Exception as e:
        # Log unexpected errors in production
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred during token refresh",
        )


@router.get(
    "/me",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Get current user",
    description="Get information about the currently authenticated user. "
                "Requires valid JWT access token in Authorization header.",
    responses={
        200: {
            "description": "Current user information",
            "model": UserResponse,
        },
        401: {
            "description": "Not authenticated or invalid token",
            "content": {
                "application/json": {
                    "example": {"detail": "Not authenticated"}
                }
            },
        },
    },
)
async def get_me(
    current_user: User = Depends(get_current_user_dependency)
) -> UserResponse:
    """
    Get current authenticated user information.
    
    This endpoint requires a valid JWT access token in the Authorization header.
    The token is validated and the user information is returned.
    
    Args:
        current_user: Authenticated user (injected via JWT middleware)
    
    Returns:
        UserResponse with current user information
    
    Raises:
        HTTPException 401: If not authenticated or token invalid
    """
    return UserResponse(
        id=current_user.id,
        tenant_id=current_user.tenant_id,
        email=current_user.email,
        full_name=current_user.full_name,
        role=current_user.role,
        is_active=current_user.is_active,
        created_at=current_user.created_at,
        last_login=current_user.last_login,
    )
