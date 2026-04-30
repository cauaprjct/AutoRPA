"""
User login use case.

This module implements the business logic for user authentication and token generation.
"""

from dataclasses import dataclass

from ...domain.entities.user import User
from ...domain.repositories.user_repository import UserRepository
from ...infrastructure.services.password_service import PasswordService
from ...infrastructure.services.jwt_service import JWTService
from ..dtos.auth_dto import LoginUserDTO, LoginResponseDTO, AuthTokensDTO, UserResponseDTO


class AuthenticationError(Exception):
    """Exception raised when authentication fails."""
    pass


@dataclass
class LoginUserUseCase:
    """
    Use case for user login and authentication.
    
    This use case handles:
    - User lookup by email and tenant
    - Password verification
    - JWT token generation (access + refresh)
    - Last login timestamp update
    
    Requirements: 1.1, 1.2, 1.8
    """
    
    user_repository: UserRepository
    password_service: PasswordService
    jwt_service: JWTService
    
    async def execute(self, dto: LoginUserDTO) -> LoginResponseDTO:
        """
        Execute user login.
        
        Args:
            dto: Login data transfer object with credentials
        
        Returns:
            LoginResponseDTO with tokens and user information
        
        Raises:
            AuthenticationError: If authentication fails
        """
        # Get user by email and tenant (multi-tenant isolation)
        user = await self.user_repository.get_by_email(
            dto.email,
            dto.tenant_id
        )
        
        # Check if user exists
        if not user:
            raise AuthenticationError(
                "Invalid email or password"
            )
        
        # Check if user is active
        if not user.is_active:
            raise AuthenticationError(
                "User account is deactivated"
            )
        
        # Verify password
        is_valid_password = self.password_service.verify_password(
            dto.password,
            user.hashed_password
        )
        
        if not is_valid_password:
            raise AuthenticationError(
                "Invalid email or password"
            )
        
        # Generate JWT tokens
        access_token = self.jwt_service.create_access_token(
            user_id=user.id,
            tenant_id=user.tenant_id,
            role=user.role.value
        )
        
        refresh_token = self.jwt_service.create_refresh_token(
            user_id=user.id,
            tenant_id=user.tenant_id,
            role=user.role.value
        )
        
        # Update last login timestamp
        user.update_last_login()
        try:
            await self.user_repository.update(user)
        except Exception:
            # Non-critical error - don't fail login if last_login update fails
            pass
        
        # Prepare response
        tokens = AuthTokensDTO(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            expires_in=900  # 15 minutes in seconds
        )
        
        user_response = UserResponseDTO(
            id=user.id,
            tenant_id=user.tenant_id,
            email=user.email,
            full_name=user.full_name,
            role=user.role.value,
            is_active=user.is_active,
            created_at=user.created_at,
            last_login=user.last_login
        )
        
        return LoginResponseDTO(
            tokens=tokens,
            user=user_response
        )
