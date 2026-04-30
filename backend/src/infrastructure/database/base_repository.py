"""Base repository class with automatic tenant isolation."""

from typing import Generic, Optional, Type, TypeVar
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .base import Base

# Type variable for SQLAlchemy models
ModelType = TypeVar("ModelType", bound=Base)


class TenantIsolatedRepository(Generic[ModelType]):
    """
    Base repository class providing automatic tenant isolation for database queries.
    
    This class implements common CRUD operations with built-in tenant_id filtering
    to ensure multi-tenant data isolation. All queries automatically filter by tenant_id
    to prevent cross-tenant data access.
    
    Requirements:
    - Req 1.6: Database SHALL store Tenant data isolated logically by tenant_id
    - Req 1.7: Backend_API SHALL filter data only for the User's Tenant
    
    Usage:
        class MyRepositoryImpl(TenantIsolatedRepository[MyModel]):
            def __init__(self, session: AsyncSession):
                super().__init__(session, MyModel)
    """
    
    def __init__(self, session: AsyncSession, model_class: Type[ModelType]):
        """
        Initialize repository with database session and model class.
        
        Args:
            session: SQLAlchemy async session
            model_class: SQLAlchemy model class for this repository
        """
        self._session = session
        self._model_class = model_class
    
    async def _get_by_id_with_tenant(
        self,
        entity_id: UUID,
        tenant_id: UUID
    ) -> Optional[ModelType]:
        """
        Get entity by ID with automatic tenant filtering.
        
        CRITICAL: Filters by both entity_id AND tenant_id for multi-tenant isolation.
        
        Args:
            entity_id: Entity's unique identifier
            tenant_id: Tenant ID for data isolation
            
        Returns:
            Model instance if found, None otherwise
        """
        stmt = select(self._model_class).where(
            self._model_class.id == entity_id,
            self._model_class.tenant_id == tenant_id  # CRITICAL: Multi-tenant filter
        )
        
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()
    
    async def _list_by_tenant(
        self,
        tenant_id: UUID,
        skip: int = 0,
        limit: int = 100,
        order_by=None
    ) -> list[ModelType]:
        """
        List all entities belonging to a specific tenant.
        
        CRITICAL: Filters by tenant_id for multi-tenant isolation.
        
        Args:
            tenant_id: Tenant ID to filter entities
            skip: Number of records to skip (for pagination)
            limit: Maximum number of records to return
            order_by: Optional SQLAlchemy order_by clause
            
        Returns:
            List of model instances belonging to the tenant
        """
        stmt = select(self._model_class).where(
            self._model_class.tenant_id == tenant_id  # CRITICAL: Multi-tenant filter
        )
        
        if order_by is not None:
            stmt = stmt.order_by(order_by)
        
        stmt = stmt.offset(skip).limit(limit)
        
        result = await self._session.execute(stmt)
        return list(result.scalars().all())
    
    async def _delete_by_id_with_tenant(
        self,
        entity_id: UUID,
        tenant_id: UUID
    ) -> bool:
        """
        Delete an entity by ID with automatic tenant filtering.
        
        CRITICAL: Filters by both entity_id AND tenant_id to prevent cross-tenant deletion.
        
        Args:
            entity_id: Entity's unique identifier
            tenant_id: Tenant ID for data isolation
            
        Returns:
            True if entity was deleted, False if not found
        """
        model_instance = await self._get_by_id_with_tenant(entity_id, tenant_id)
        
        if model_instance is None:
            return False
        
        await self._session.delete(model_instance)
        await self._session.flush()
        
        return True
    
    def _validate_tenant_id(self, tenant_id: UUID, operation: str = "operation") -> None:
        """
        Validate that tenant_id is provided and not None.
        
        This validation ensures that all create/update operations include
        a valid tenant_id to maintain data isolation.
        
        Args:
            tenant_id: Tenant ID to validate
            operation: Name of the operation (for error messages)
            
        Raises:
            ValueError: If tenant_id is None or invalid
        """
        if tenant_id is None:
            raise ValueError(
                f"tenant_id is required for {operation}. "
                "All data must be associated with a tenant for proper isolation."
            )
    
    async def _verify_tenant_ownership(
        self,
        entity_id: UUID,
        tenant_id: UUID,
        entity_name: str = "Entity"
    ) -> ModelType:
        """
        Verify that an entity exists and belongs to the specified tenant.
        
        This is used before update operations to ensure tenant isolation.
        
        Args:
            entity_id: Entity's unique identifier
            tenant_id: Expected tenant ID
            entity_name: Name of entity type (for error messages)
            
        Returns:
            Model instance if found and belongs to tenant
            
        Raises:
            ValueError: If entity not found or belongs to different tenant
        """
        model_instance = await self._get_by_id_with_tenant(entity_id, tenant_id)
        
        if model_instance is None:
            raise ValueError(
                f"{entity_name} {entity_id} not found or does not belong to tenant {tenant_id}"
            )
        
        return model_instance
