"""Tenant repository implementation (adapter)."""

from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from ...domain.entities.tenant import Tenant as TenantEntity
from ...domain.repositories.tenant_repository import TenantRepository
from .....infrastructure.database.models import Tenant as TenantModel


class TenantRepositoryImpl(TenantRepository):
    """
    SQLAlchemy implementation of TenantRepository.
    
    This is an adapter in Clean Architecture - it implements the repository
    interface using SQLAlchemy for database operations.
    """
    
    def __init__(self, session: AsyncSession):
        """
        Initialize repository with database session.
        
        Args:
            session: SQLAlchemy async session
        """
        self._session = session
    
    async def create(self, tenant: TenantEntity) -> TenantEntity:
        """
        Create a new tenant in the database.
        
        Args:
            tenant: Tenant entity to create
            
        Returns:
            Created tenant entity
            
        Raises:
            ValueError: If tenant with slug already exists
        """
        # Convert domain entity to SQLAlchemy model
        tenant_model = TenantModel(
            id=tenant.id,
            name=tenant.name,
            slug=tenant.slug,
            is_active=tenant.is_active,
            settings=tenant.settings,
            max_concurrent_executions=tenant.max_concurrent_executions,
            created_at=tenant.created_at,
            updated_at=tenant.updated_at,
        )
        
        try:
            self._session.add(tenant_model)
            await self._session.flush()
            await self._session.refresh(tenant_model)
            
            # Convert back to domain entity
            return self._to_entity(tenant_model)
        except IntegrityError as e:
            await self._session.rollback()
            if "slug" in str(e.orig):
                raise ValueError(f"Tenant with slug '{tenant.slug}' already exists")
            raise ValueError(f"Failed to create tenant: {str(e)}")
    
    async def get_by_id(self, tenant_id: UUID) -> Optional[TenantEntity]:
        """
        Get tenant by ID.
        
        Args:
            tenant_id: Tenant's unique identifier
            
        Returns:
            Tenant entity if found, None otherwise
        """
        stmt = select(TenantModel).where(TenantModel.id == tenant_id)
        
        result = await self._session.execute(stmt)
        tenant_model = result.scalar_one_or_none()
        
        if tenant_model is None:
            return None
        
        return self._to_entity(tenant_model)
    
    async def get_by_slug(self, slug: str) -> Optional[TenantEntity]:
        """
        Get tenant by slug.
        
        Args:
            slug: Tenant's unique slug
            
        Returns:
            Tenant entity if found, None otherwise
        """
        stmt = select(TenantModel).where(TenantModel.slug == slug.lower().strip())
        
        result = await self._session.execute(stmt)
        tenant_model = result.scalar_one_or_none()
        
        if tenant_model is None:
            return None
        
        return self._to_entity(tenant_model)
    
    async def update(self, tenant: TenantEntity) -> TenantEntity:
        """
        Update an existing tenant.
        
        Args:
            tenant: Tenant entity with updated fields
            
        Returns:
            Updated tenant entity
            
        Raises:
            ValueError: If tenant not found
        """
        # First, verify tenant exists
        stmt = select(TenantModel).where(TenantModel.id == tenant.id)
        
        result = await self._session.execute(stmt)
        tenant_model = result.scalar_one_or_none()
        
        if tenant_model is None:
            raise ValueError(f"Tenant {tenant.id} not found")
        
        # Update fields
        tenant_model.name = tenant.name
        tenant_model.slug = tenant.slug
        tenant_model.is_active = tenant.is_active
        tenant_model.settings = tenant.settings
        tenant_model.max_concurrent_executions = tenant.max_concurrent_executions
        tenant_model.updated_at = tenant.updated_at
        
        try:
            await self._session.flush()
            await self._session.refresh(tenant_model)
            
            return self._to_entity(tenant_model)
        except IntegrityError as e:
            await self._session.rollback()
            if "slug" in str(e.orig):
                raise ValueError(f"Tenant with slug '{tenant.slug}' already exists")
            raise ValueError(f"Failed to update tenant: {str(e)}")
    
    async def list_all(
        self,
        skip: int = 0,
        limit: int = 100,
        active_only: bool = False
    ) -> list[TenantEntity]:
        """
        List all tenants with optional filtering.
        
        Args:
            skip: Number of records to skip (for pagination)
            limit: Maximum number of records to return
            active_only: If True, only return active tenants
            
        Returns:
            List of tenant entities
        """
        stmt = select(TenantModel).order_by(TenantModel.created_at.desc())
        
        if active_only:
            stmt = stmt.where(TenantModel.is_active == True)
        
        stmt = stmt.offset(skip).limit(limit)
        
        result = await self._session.execute(stmt)
        tenant_models = result.scalars().all()
        
        return [self._to_entity(model) for model in tenant_models]
    
    async def exists_by_slug(self, slug: str) -> bool:
        """
        Check if a tenant with the given slug exists.
        
        Args:
            slug: Slug to check
            
        Returns:
            True if tenant exists, False otherwise
        """
        stmt = select(TenantModel.id).where(
            TenantModel.slug == slug.lower().strip()
        )
        
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none() is not None
    
    def _to_entity(self, model: TenantModel) -> TenantEntity:
        """
        Convert SQLAlchemy model to domain entity.
        
        Args:
            model: SQLAlchemy TenantModel instance
            
        Returns:
            Tenant domain entity
        """
        return TenantEntity(
            id=model.id,
            name=model.name,
            slug=model.slug,
            is_active=model.is_active,
            created_at=model.created_at,
            settings=model.settings,
            max_concurrent_executions=model.max_concurrent_executions,
            updated_at=model.updated_at,
        )
