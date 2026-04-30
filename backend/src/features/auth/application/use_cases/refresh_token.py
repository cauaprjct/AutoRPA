"""
Token refresh use case.

This module implements the business logic for refreshing JWT access tokens.
"""

from dataclasses import dataclass
from uuid import UUID

from ...domain.repositories.user_repository import UserRepository
from ...infrastructure.services.jwt_service import JWTService
from ..dtos.auth_dto import RefreshTokenDTO, AuthTokensDTO


class TokenRefreshError(Exception):
    """Exception raised when token refresh fails."""
    pass


@dataclass
class RefreshTokenUseCase:
    """
    Use case for refreshing JWT access tokens.
    
    This use case handles:
    - Refresh token validation
    - User verification
    - New access token generation
    - New refresh token generation (token rotation)
    
    Requirements: 1.8
    """
    
    user_repository: UserRepository
    jwt_service: JWTService
    
    async def execute(self, dto: RefreshTokenDTO) -> AuthTokensDTO:
        """
        Execute token refresh.
        
        Args:
            dto: Refresh token data transfer object
        
        Returns:
            AuthTokensDTO with new access and refresh tokens
        
        Raises:
            TokenRefreshError: If token refresh fails
        """
        # Verify refresh token
        token_payload = self.jwt_service.verify_token(
            dto.refresh_token,
            expected_type="refresh"
        )
        
        if not token_payload:
            raise TokenRefreshError(
                "Invalid or expired refresh token"
            )
        
        # Extract user and tenant IDs from token
        try:
            user_id = UUID(token_payload.sub)
            tenant_id = UUID(token_payload.tenant_id)
        except (ValueError, AttributeError):
            raise TokenRefreshError(
                "Invalid token payload"
            )
        
        # Verify user still exists and is active
        user = await self.user_repository.get_by_id(user_id, tenant_id)
        
        if not user:
            raise TokenRefreshError(
                "User not found"
            )
        
        if not user.is_active:
            raise TokenRefreshError(
                "User account is deactivated"
            )
        
        # Verify tenant matches
        if not user.belongs_to_tenant(tenant_id):
            raise TokenRefreshError(
                "Tenant mismatch"
            )
        
        # Generate new access token
        new_access_token = self.jwt_service.create_access_token(
            user_id=user.id,
            tenant_id=user.tenant_id,
            role=user.role.value
        )
        
        # Generate new refresh token (token rotation for security)
        new_refresh_token = self.jwt_service.create_refresh_token(
            user_id=user.id,
            tenant_id=user.tenant_id,
            role=user.role.value
        )
        
        # Return new tokens
        return AuthTokensDTO(
            access_token=new_access_token,
            refresh_token=new_refresh_token,
            token_type="bearer",
            expires_in=900  # 15 minutes in seconds
        )
