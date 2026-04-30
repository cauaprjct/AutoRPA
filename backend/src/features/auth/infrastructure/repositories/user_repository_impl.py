"""User repository implementation (adapter)."""

from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from ...domain.entities.user import User as UserEntity
from ...domain.repositories.user_repository import UserRepository
from ...domain.value_objects.user_role import UserRole
from .....infrastructure.database.models import User as UserModel
from .....infrastructure.database.base_repository import TenantIsolatedRepository


class UserRepositoryImpl(UserRepository, TenantIsolatedRepository[UserModel]):
    """
    SQLAlchemy implementation of UserRepository with automatic tenant isolation.
    
    This is an adapter in Clean Architecture - it implements the repository
    interface using SQLAlchemy for database operations.
    
    CRITICAL: All queries enforce multi-tenant isolation by filtering on tenant_id.
    Extends TenantIsolatedRepository to leverage base class utilities for tenant filtering.
    """
    
    def __init__(self, session: AsyncSession):
        """
        Initialize repository with database session.
        
        Args:
            session: SQLAlchemy async session
        """
        TenantIsolatedRepository.__init__(self, session, UserModel)
        self._session = session
    
    async def create(self, user: UserEntity) -> UserEntity:
        """
        Create a new user in the database.
        
        Args:
            user: User entity to create
            
        Returns:
            Created user entity
            
        Raises:
            ValueError: If user with email already exists or tenant_id is invalid
        """
        # Validate tenant_id is provided (Req 1.6, 1.7)
        self._validate_tenant_id(user.tenant_id, "user creation")
        
        # Convert domain entity to SQLAlchemy model
        user_model = UserModel(
            id=user.id,
            tenant_id=user.tenant_id,
            email=user.email,
            hashed_password=user.hashed_password,
            full_name=user.full_name,
            role=user.role.value,
            is_active=user.is_active,
            created_at=user.created_at,
            last_login=user.last_login,
        )
        
        try:
            self._session.add(user_model)
            await self._session.flush()
            await self._session.refresh(user_model)
            
            # Convert back to domain entity
            return self._to_entity(user_model)
        except IntegrityError as e:
            await self._session.rollback()
            if "email" in str(e.orig):
                raise ValueError(f"User with email {user.email} already exists")
            raise ValueError(f"Failed to create user: {str(e)}")
    
    async def get_by_email(self, email: str, tenant_id: UUID) -> Optional[UserEntity]:
        """
        Get user by email address within a specific tenant.
        
        CRITICAL: Filters by both email AND tenant_id for multi-tenant isolation.
        
        Args:
            email: User's email address
            tenant_id: Tenant ID for data isolation
            
        Returns:
            User entity if found, None otherwise
        """
        stmt = select(UserModel).where(
            UserModel.email == email.lower().strip(),
            UserModel.tenant_id == tenant_id  # CRITICAL: Multi-tenant filter
        )
        
        result = await self._session.execute(stmt)
        user_model = result.scalar_one_or_none()
        
        if user_model is None:
            return None
        
        return self._to_entity(user_model)
    
    async def get_by_id(self, user_id: UUID, tenant_id: UUID) -> Optional[UserEntity]:
        """
        Get user by ID within a specific tenant.
        
        CRITICAL: Filters by both user_id AND tenant_id for multi-tenant isolation.
        Uses base class method for automatic tenant filtering.
        
        Args:
            user_id: User's unique identifier
            tenant_id: Tenant ID for data isolation
            
        Returns:
            User entity if found, None otherwise
        """
        user_model = await self._get_by_id_with_tenant(user_id, tenant_id)
        
        if user_model is None:
            return None
        
        return self._to_entity(user_model)
    
    async def list_by_tenant(
        self,
        tenant_id: UUID,
        skip: int = 0,
        limit: int = 100
    ) -> list[UserEntity]:
        """
        List all users belonging to a specific tenant.
        
        CRITICAL: Filters by tenant_id for multi-tenant isolation.
        Uses base class method for automatic tenant filtering.
        
        Args:
            tenant_id: Tenant ID to filter users
            skip: Number of records to skip (for pagination)
            limit: Maximum number of records to return
            
        Returns:
            List of user entities belonging to the tenant
        """
        user_models = await self._list_by_tenant(
            tenant_id,
            skip=skip,
            limit=limit,
            order_by=UserModel.created_at.desc()
        )
        
        return [self._to_entity(model) for model in user_models]
    
    async def update(self, user: UserEntity) -> UserEntity:
        """
        Update an existing user.
        
        CRITICAL: Verifies user belongs to correct tenant before updating.
        Uses base class method for tenant ownership verification.
        
        Args:
            user: User entity with updated fields
            
        Returns:
            Updated user entity
            
        Raises:
            ValueError: If user not found or tenant mismatch
        """
        # Validate tenant_id is provided (Req 1.6, 1.7)
        self._validate_tenant_id(user.tenant_id, "user update")
        
        # Verify user exists and belongs to the tenant
        user_model = await self._verify_tenant_ownership(
            user.id,
            user.tenant_id,
            "User"
        )
        
        # Update fields
        user_model.email = user.email
        user_model.hashed_password = user.hashed_password
        user_model.full_name = user.full_name
        user_model.role = user.role.value
        user_model.is_active = user.is_active
        user_model.last_login = user.last_login
        
        try:
            await self._session.flush()
            await self._session.refresh(user_model)
            
            return self._to_entity(user_model)
        except IntegrityError as e:
            await self._session.rollback()
            if "email" in str(e.orig):
                raise ValueError(f"User with email {user.email} already exists")
            raise ValueError(f"Failed to update user: {str(e)}")
    
    async def delete(self, user_id: UUID, tenant_id: UUID) -> bool:
        """
        Delete a user by ID within a specific tenant.
        
        CRITICAL: Filters by both user_id AND tenant_id to prevent cross-tenant deletion.
        Uses base class method for automatic tenant filtering.
        
        Args:
            user_id: User's unique identifier
            tenant_id: Tenant ID for data isolation
            
        Returns:
            True if user was deleted, False if not found
        """
        return await self._delete_by_id_with_tenant(user_id, tenant_id)
    
    async def exists_by_email(self, email: str) -> bool:
        """
        Check if a user with the given email exists (across all tenants).
        
        Note: Email must be unique globally, not just within a tenant.
        This is used for email uniqueness validation during registration.
        
        Args:
            email: Email address to check
            
        Returns:
            True if user exists, False otherwise
        """
        stmt = select(UserModel.id).where(
            UserModel.email == email.lower().strip()
        )
        
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none() is not None
    
    def _to_entity(self, model: UserModel) -> UserEntity:
        """
        Convert SQLAlchemy model to domain entity.
        
        Args:
            model: SQLAlchemy UserModel instance
            
        Returns:
            User domain entity
        """
        return UserEntity(
            id=model.id,
            tenant_id=model.tenant_id,
            email=model.email,
            hashed_password=model.hashed_password,
            full_name=model.full_name,
            role=UserRole(model.role),
            is_active=model.is_active,
            created_at=model.created_at,
            last_login=model.last_login,
        )
