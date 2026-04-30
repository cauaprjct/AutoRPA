"""
Request and Response schemas for authentication endpoints.

These Pydantic models define the API contract for authentication endpoints.
They are separate from DTOs to allow different validation rules for API layer.
"""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    """Request schema for user registration."""
    
    email: EmailStr = Field(
        ...,
        description="User's email address (must be unique)",
        examples=["user@example.com"],
    )
    password: str = Field(
        ...,
        min_length=8,
        max_length=128,
        description="User's password (min 8 chars, must include uppercase, lowercase, digit, special char)",
        examples=["SecureP@ss123"],
    )
    full_name: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="User's full name",
        examples=["John Doe"],
    )
    tenant_id: UUID = Field(
        ...,
        description="Tenant ID the user belongs to",
        examples=["123e4567-e89b-12d3-a456-426614174000"],
    )
    role: str = Field(
        default="viewer",
        description="User role: admin, developer, or viewer",
        examples=["developer"],
    )
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "email": "john.doe@example.com",
                "password": "SecureP@ss123",
                "full_name": "John Doe",
                "tenant_id": "123e4567-e89b-12d3-a456-426614174000",
                "role": "developer",
            }
        }
    }


class LoginRequest(BaseModel):
    """Request schema for user login."""
    
    email: EmailStr = Field(
        ...,
        description="User's email address",
        examples=["user@example.com"],
    )
    password: str = Field(
        ...,
        description="User's password",
        examples=["SecureP@ss123"],
    )
    tenant_id: UUID | None = Field(
        default=None,
        description="Tenant ID for multi-tenant isolation. Optional: if omitted, resolved by email.",
        examples=["123e4567-e89b-12d3-a456-426614174000"],
    )
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "email": "john.doe@example.com",
                "password": "SecureP@ss123",
                "tenant_id": "123e4567-e89b-12d3-a456-426614174000",
            }
        }
    }


class RefreshTokenRequest(BaseModel):
    """Request schema for token refresh."""
    
    refresh_token: str = Field(
        ...,
        description="Valid refresh token to exchange for new access token",
        examples=["eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."],
    )
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c",
            }
        }
    }


class TokenResponse(BaseModel):
    """Response schema for token endpoints (login and refresh)."""
    
    access_token: str = Field(
        ...,
        description="JWT access token (15 minutes expiration)",
    )
    refresh_token: str = Field(
        ...,
        description="JWT refresh token (7 days expiration)",
    )
    token_type: str = Field(
        default="bearer",
        description="Token type (always 'bearer')",
    )
    expires_in: int = Field(
        ...,
        description="Access token expiration time in seconds",
        examples=[900],
    )
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "token_type": "bearer",
                "expires_in": 900,
            }
        }
    }


class UserResponse(BaseModel):
    """Response schema for user information."""
    
    id: UUID = Field(
        ...,
        description="User's unique identifier",
    )
    tenant_id: UUID = Field(
        ...,
        description="Tenant ID the user belongs to",
    )
    email: str = Field(
        ...,
        description="User's email address",
    )
    full_name: str = Field(
        ...,
        description="User's full name",
    )
    role: str = Field(
        ...,
        description="User role (admin, developer, viewer)",
    )
    is_active: bool = Field(
        ...,
        description="Whether the user account is active",
    )
    created_at: datetime = Field(
        ...,
        description="Account creation timestamp",
    )
    last_login: Optional[datetime] = Field(
        None,
        description="Last login timestamp (null if never logged in)",
    )
    
    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "tenant_id": "123e4567-e89b-12d3-a456-426614174001",
                "email": "john.doe@example.com",
                "full_name": "John Doe",
                "role": "developer",
                "is_active": True,
                "created_at": "2024-01-15T10:30:00Z",
                "last_login": "2024-01-20T14:45:00Z",
            }
        }
    }


class LoginResponse(BaseModel):
    """Response schema for login endpoint (tokens + user info)."""
    
    access_token: str = Field(
        ...,
        description="JWT access token (15 minutes expiration)",
    )
    refresh_token: str = Field(
        ...,
        description="JWT refresh token (7 days expiration)",
    )
    token_type: str = Field(
        default="bearer",
        description="Token type (always 'bearer')",
    )
    expires_in: int = Field(
        ...,
        description="Access token expiration time in seconds",
    )
    user: UserResponse = Field(
        ...,
        description="Authenticated user information",
    )
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "token_type": "bearer",
                "expires_in": 900,
                "user": {
                    "id": "123e4567-e89b-12d3-a456-426614174000",
                    "tenant_id": "123e4567-e89b-12d3-a456-426614174001",
                    "email": "john.doe@example.com",
                    "full_name": "John Doe",
                    "role": "developer",
                    "is_active": True,
                    "created_at": "2024-01-15T10:30:00Z",
                    "last_login": "2024-01-20T14:45:00Z",
                },
            }
        }
    }


class ErrorResponse(BaseModel):
    """Standard error response schema."""
    
    detail: str = Field(
        ...,
        description="Error message describing what went wrong",
    )
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "detail": "Invalid email or password",
            }
        }
    }
