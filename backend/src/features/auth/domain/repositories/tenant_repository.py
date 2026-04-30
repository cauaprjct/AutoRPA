"""Tenant repository interface (port)."""

from abc import ABC, abstractmethod
from typing import Optional
from uuid import UUID

from ..entities.tenant import Tenant


class TenantRepository(ABC):
    """
    Repository interface for Tenant entity.
    
    This is a port in Clean Architecture - it defines the contract
    that infrastructure adapters must implement.
    """
    
    @abstractmethod
    async def create(self, tenant: Tenant) -> Tenant:
        """
        Create a new tenant.
        
        Args:
            tenant: Tenant entity to create
            
        Returns:
            Created tenant entity with generated ID
            
        Raises:
            ValueError: If tenant with slug already exists
        """
        pass
    
    @abstractmethod
    async def get_by_id(self, tenant_id: UUID) -> Optional[Tenant]:
        """
        Get tenant by ID.
        
        Args:
            tenant_id: Tenant's unique identifier
            
        Returns:
            Tenant entity if found, None otherwise
        """
        pass
    
    @abstractmethod
    async def get_by_slug(self, slug: str) -> Optional[Tenant]:
        """
        Get tenant by slug.
        
        Args:
            slug: Tenant's unique slug
            
        Returns:
            Tenant entity if found, None otherwise
        """
        pass
    
    @abstractmethod
    async def update(self, tenant: Tenant) -> Tenant:
        """
        Update an existing tenant.
        
        Args:
            tenant: Tenant entity with updated fields
            
        Returns:
            Updated tenant entity
            
        Raises:
            ValueError: If tenant not found
        """
        pass
    
    @abstractmethod
    async def list_all(
        self,
        skip: int = 0,
        limit: int = 100,
        active_only: bool = False
    ) -> list[Tenant]:
        """
        List all tenants with optional filtering.
        
        Args:
            skip: Number of records to skip (for pagination)
            limit: Maximum number of records to return
            active_only: If True, only return active tenants
            
        Returns:
            List of tenant entities
        """
        pass
    
    @abstractmethod
    async def exists_by_slug(self, slug: str) -> bool:
        """
        Check if a tenant with the given slug exists.
        
        Args:
            slug: Slug to check
            
        Returns:
            True if tenant exists, False otherwise
        """
        pass
