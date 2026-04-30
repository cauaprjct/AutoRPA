"""User repository interface (port)."""

from abc import ABC, abstractmethod
from typing import Optional
from uuid import UUID

from ..entities.user import User


class UserRepository(ABC):
    """
    Repository interface for User entity.
    
    This is a port in Clean Architecture - it defines the contract
    that infrastructure adapters must implement.
    
    All methods must enforce multi-tenant isolation by filtering on tenant_id.
    """
    
    @abstractmethod
    async def create(self, user: User) -> User:
        """
        Create a new user.
        
        Args:
            user: User entity to create
            
        Returns:
            Created user entity with generated ID
            
        Raises:
            ValueError: If user with email already exists
        """
        pass
    
    @abstractmethod
    async def get_by_email(self, email: str, tenant_id: UUID) -> Optional[User]:
        """
        Get user by email address within a specific tenant.
        
        CRITICAL: Must filter by tenant_id to ensure multi-tenant isolation.
        
        Args:
            email: User's email address
            tenant_id: Tenant ID for data isolation
            
        Returns:
            User entity if found, None otherwise
        """
        pass
    
    @abstractmethod
    async def get_by_id(self, user_id: UUID, tenant_id: UUID) -> Optional[User]:
        """
        Get user by ID within a specific tenant.
        
        CRITICAL: Must filter by tenant_id to ensure multi-tenant isolation.
        
        Args:
            user_id: User's unique identifier
            tenant_id: Tenant ID for data isolation
            
        Returns:
            User entity if found, None otherwise
        """
        pass
    
    @abstractmethod
    async def list_by_tenant(
        self,
        tenant_id: UUID,
        skip: int = 0,
        limit: int = 100
    ) -> list[User]:
        """
        List all users belonging to a specific tenant.
        
        Args:
            tenant_id: Tenant ID to filter users
            skip: Number of records to skip (for pagination)
            limit: Maximum number of records to return
            
        Returns:
            List of user entities belonging to the tenant
        """
        pass
    
    @abstractmethod
    async def update(self, user: User) -> User:
        """
        Update an existing user.
        
        CRITICAL: Must verify user belongs to correct tenant before updating.
        
        Args:
            user: User entity with updated fields
            
        Returns:
            Updated user entity
            
        Raises:
            ValueError: If user not found or tenant mismatch
        """
        pass
    
    @abstractmethod
    async def delete(self, user_id: UUID, tenant_id: UUID) -> bool:
        """
        Delete a user by ID within a specific tenant.
        
        CRITICAL: Must filter by tenant_id to prevent cross-tenant deletion.
        
        Args:
            user_id: User's unique identifier
            tenant_id: Tenant ID for data isolation
            
        Returns:
            True if user was deleted, False if not found
        """
        pass
    
    @abstractmethod
    async def exists_by_email(self, email: str) -> bool:
        """
        Check if a user with the given email exists (across all tenants).
        
        Note: This is used for email uniqueness validation during registration.
        Email must be unique globally, not just within a tenant.
        
        Args:
            email: Email address to check
            
        Returns:
            True if user exists, False otherwise
        """
        pass
