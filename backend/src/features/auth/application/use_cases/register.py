"""
User registration use case.

This module implements the business logic for user registration with validation.
"""

from dataclasses import dataclass

from ...domain.entities.user import User
from ...domain.repositories.user_repository import UserRepository
from ...domain.value_objects.user_role import UserRole
from ...infrastructure.services.password_service import PasswordService
from ..dtos.auth_dto import RegisterUserDTO, UserResponseDTO


class RegistrationError(Exception):
    """Exception raised when registration fails."""
    pass


@dataclass
class RegisterUserUseCase:
    """
    Use case for registering a new user.
    
    This use case handles:
    - Email format validation (via DTO)
    - Password strength validation (via DTO)
    - Duplicate email check
    - Password hashing
    - User creation
    
    Requirements: 1.1, 1.2, 1.8
    """
    
    user_repository: UserRepository
    password_service: PasswordService
    
    async def execute(self, dto: RegisterUserDTO) -> UserResponseDTO:
        """
        Execute user registration.
        
        Args:
            dto: Registration data transfer object with validated data
        
        Returns:
            UserResponseDTO with created user information
        
        Raises:
            RegistrationError: If registration fails (e.g., duplicate email)
        """
        # Check if user with email already exists (across all tenants)
        # Email must be globally unique
        if await self.user_repository.exists_by_email(dto.email):
            raise RegistrationError(
                f"User with email {dto.email} already exists"
            )
        
        # Check if user with email exists in the specific tenant
        # This is an additional check for tenant-specific validation
        existing_user = await self.user_repository.get_by_email(
            dto.email,
            dto.tenant_id
        )
        if existing_user:
            raise RegistrationError(
                f"User with email {dto.email} already exists in this tenant"
            )
        
        # Hash the password using bcrypt with salt factor 12
        try:
            hashed_password = self.password_service.hash_password(dto.password)
        except ValueError as e:
            raise RegistrationError(f"Password hashing failed: {str(e)}")
        
        # Map role string to UserRole enum
        role_mapping = {
            "admin": UserRole.ADMIN,
            "developer": UserRole.DEVELOPER,
            "viewer": UserRole.VIEWER,
        }
        user_role = role_mapping.get(dto.role.lower(), UserRole.VIEWER)
        
        # Create user entity using factory method
        user = User.create(
            tenant_id=dto.tenant_id,
            email=dto.email,
            hashed_password=hashed_password,
            full_name=dto.full_name,
            role=user_role
        )
        
        # Persist user to database
        try:
            created_user = await self.user_repository.create(user)
        except ValueError as e:
            # Repository may raise ValueError for constraint violations
            raise RegistrationError(f"Failed to create user: {str(e)}")
        except Exception as e:
            # Catch any other unexpected errors
            raise RegistrationError(f"Unexpected error during registration: {str(e)}")
        
        # Return user response DTO
        return UserResponseDTO(
            id=created_user.id,
            tenant_id=created_user.tenant_id,
            email=created_user.email,
            full_name=created_user.full_name,
            role=created_user.role.value,
            is_active=created_user.is_active,
            created_at=created_user.created_at,
            last_login=created_user.last_login
        )
