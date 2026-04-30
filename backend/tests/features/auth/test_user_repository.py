"""Integration tests for UserRepository implementation."""

import pytest
from uuid import uuid4
from datetime import datetime

from src.features.auth.domain.entities.user import User
from src.features.auth.domain.value_objects.user_role import UserRole
from src.features.auth.infrastructure.repositories.user_repository_impl import UserRepositoryImpl


@pytest.mark.asyncio
class TestUserRepository:
    """Test suite for UserRepository with multi-tenant isolation."""
    
    async def test_create_user(self, db_session):
        """Test creating a new user."""
        # Arrange
        repository = UserRepositoryImpl(db_session)
        tenant_id = uuid4()
        user = User.create(
            tenant_id=tenant_id,
            email="test@example.com",
            hashed_password="hashed_password_123",
            full_name="Test User",
            role=UserRole.DEVELOPER
        )
        
        # Act
        created_user = await repository.create(user)
        
        # Assert
        assert created_user.id == user.id
        assert created_user.email == "test@example.com"
        assert created_user.tenant_id == tenant_id
        assert created_user.role == UserRole.DEVELOPER
        assert created_user.is_active is True
    
    async def test_create_user_duplicate_email_raises_error(self, db_session):
        """Test that creating a user with duplicate email raises ValueError."""
        # Arrange
        repository = UserRepositoryImpl(db_session)
        tenant_id = uuid4()
        
        user1 = User.create(
            tenant_id=tenant_id,
            email="duplicate@example.com",
            hashed_password="hash1",
            full_name="User 1",
        )
        await repository.create(user1)
        
        user2 = User.create(
            tenant_id=tenant_id,
            email="duplicate@example.com",
            hashed_password="hash2",
            full_name="User 2",
        )
        
        # Act & Assert
        with pytest.raises(ValueError, match="already exists"):
            await repository.create(user2)
    
    async def test_get_by_email_with_tenant_isolation(self, db_session):
        """Test getting user by email respects tenant isolation."""
        # Arrange
        repository = UserRepositoryImpl(db_session)
        tenant1_id = uuid4()
        tenant2_id = uuid4()
        
        # Create user in tenant 1
        user1 = User.create(
            tenant_id=tenant1_id,
            email="user@example.com",
            hashed_password="hash1",
            full_name="User in Tenant 1",
        )
        await repository.create(user1)
        
        # Act - Try to get user from tenant 1
        found_user = await repository.get_by_email("user@example.com", tenant1_id)
        
        # Assert - User found in correct tenant
        assert found_user is not None
        assert found_user.email == "user@example.com"
        assert found_user.tenant_id == tenant1_id
        
        # Act - Try to get same email from different tenant
        not_found = await repository.get_by_email("user@example.com", tenant2_id)
        
        # Assert - User NOT found in different tenant (multi-tenant isolation)
        assert not_found is None
    
    async def test_get_by_id_with_tenant_isolation(self, db_session):
        """Test getting user by ID respects tenant isolation."""
        # Arrange
        repository = UserRepositoryImpl(db_session)
        tenant1_id = uuid4()
        tenant2_id = uuid4()
        
        user = User.create(
            tenant_id=tenant1_id,
            email="user@example.com",
            hashed_password="hash",
            full_name="Test User",
        )
        created_user = await repository.create(user)
        
        # Act - Get user with correct tenant
        found_user = await repository.get_by_id(created_user.id, tenant1_id)
        
        # Assert - User found
        assert found_user is not None
        assert found_user.id == created_user.id
        
        # Act - Try to get user with wrong tenant
        not_found = await repository.get_by_id(created_user.id, tenant2_id)
        
        # Assert - User NOT found (multi-tenant isolation)
        assert not_found is None
    
    async def test_list_by_tenant(self, db_session):
        """Test listing users by tenant returns only tenant's users."""
        # Arrange
        repository = UserRepositoryImpl(db_session)
        tenant1_id = uuid4()
        tenant2_id = uuid4()
        
        # Create users in tenant 1
        for i in range(3):
            user = User.create(
                tenant_id=tenant1_id,
                email=f"user{i}@tenant1.com",
                hashed_password=f"hash{i}",
                full_name=f"User {i} Tenant 1",
            )
            await repository.create(user)
        
        # Create users in tenant 2
        for i in range(2):
            user = User.create(
                tenant_id=tenant2_id,
                email=f"user{i}@tenant2.com",
                hashed_password=f"hash{i}",
                full_name=f"User {i} Tenant 2",
            )
            await repository.create(user)
        
        # Act
        tenant1_users = await repository.list_by_tenant(tenant1_id)
        tenant2_users = await repository.list_by_tenant(tenant2_id)
        
        # Assert - Each tenant sees only their users
        assert len(tenant1_users) == 3
        assert len(tenant2_users) == 2
        assert all(u.tenant_id == tenant1_id for u in tenant1_users)
        assert all(u.tenant_id == tenant2_id for u in tenant2_users)
    
    async def test_list_by_tenant_with_pagination(self, db_session):
        """Test pagination in list_by_tenant."""
        # Arrange
        repository = UserRepositoryImpl(db_session)
        tenant_id = uuid4()
        
        # Create 5 users
        for i in range(5):
            user = User.create(
                tenant_id=tenant_id,
                email=f"user{i}@example.com",
                hashed_password=f"hash{i}",
                full_name=f"User {i}",
            )
            await repository.create(user)
        
        # Act - Get first page (2 users)
        page1 = await repository.list_by_tenant(tenant_id, skip=0, limit=2)
        
        # Act - Get second page (2 users)
        page2 = await repository.list_by_tenant(tenant_id, skip=2, limit=2)
        
        # Act - Get third page (1 user)
        page3 = await repository.list_by_tenant(tenant_id, skip=4, limit=2)
        
        # Assert
        assert len(page1) == 2
        assert len(page2) == 2
        assert len(page3) == 1
        
        # Verify no duplicates
        all_user_ids = [u.id for u in page1 + page2 + page3]
        assert len(all_user_ids) == len(set(all_user_ids))
    
    async def test_update_user(self, db_session):
        """Test updating a user."""
        # Arrange
        repository = UserRepositoryImpl(db_session)
        tenant_id = uuid4()
        
        user = User.create(
            tenant_id=tenant_id,
            email="original@example.com",
            hashed_password="original_hash",
            full_name="Original Name",
            role=UserRole.VIEWER
        )
        created_user = await repository.create(user)
        
        # Act - Update user
        created_user.full_name = "Updated Name"
        created_user.role = UserRole.DEVELOPER
        updated_user = await repository.update(created_user)
        
        # Assert
        assert updated_user.full_name == "Updated Name"
        assert updated_user.role == UserRole.DEVELOPER
        
        # Verify persistence
        fetched_user = await repository.get_by_id(created_user.id, tenant_id)
        assert fetched_user.full_name == "Updated Name"
        assert fetched_user.role == UserRole.DEVELOPER
    
    async def test_update_user_wrong_tenant_raises_error(self, db_session):
        """Test that updating user with wrong tenant raises error."""
        # Arrange
        repository = UserRepositoryImpl(db_session)
        tenant1_id = uuid4()
        tenant2_id = uuid4()
        
        user = User.create(
            tenant_id=tenant1_id,
            email="user@example.com",
            hashed_password="hash",
            full_name="Test User",
        )
        created_user = await repository.create(user)
        
        # Act - Try to update with wrong tenant
        created_user.tenant_id = tenant2_id
        created_user.full_name = "Hacked Name"
        
        # Assert
        with pytest.raises(ValueError, match="not found or does not belong to tenant"):
            await repository.update(created_user)
    
    async def test_delete_user(self, db_session):
        """Test deleting a user."""
        # Arrange
        repository = UserRepositoryImpl(db_session)
        tenant_id = uuid4()
        
        user = User.create(
            tenant_id=tenant_id,
            email="delete@example.com",
            hashed_password="hash",
            full_name="To Delete",
        )
        created_user = await repository.create(user)
        
        # Act
        deleted = await repository.delete(created_user.id, tenant_id)
        
        # Assert
        assert deleted is True
        
        # Verify user is gone
        not_found = await repository.get_by_id(created_user.id, tenant_id)
        assert not_found is None
    
    async def test_delete_user_wrong_tenant_returns_false(self, db_session):
        """Test that deleting user with wrong tenant returns False."""
        # Arrange
        repository = UserRepositoryImpl(db_session)
        tenant1_id = uuid4()
        tenant2_id = uuid4()
        
        user = User.create(
            tenant_id=tenant1_id,
            email="user@example.com",
            hashed_password="hash",
            full_name="Test User",
        )
        created_user = await repository.create(user)
        
        # Act - Try to delete with wrong tenant
        deleted = await repository.delete(created_user.id, tenant2_id)
        
        # Assert - Delete failed (multi-tenant isolation)
        assert deleted is False
        
        # Verify user still exists in correct tenant
        still_exists = await repository.get_by_id(created_user.id, tenant1_id)
        assert still_exists is not None
    
    async def test_exists_by_email(self, db_session):
        """Test checking if user exists by email."""
        # Arrange
        repository = UserRepositoryImpl(db_session)
        tenant_id = uuid4()
        
        user = User.create(
            tenant_id=tenant_id,
            email="exists@example.com",
            hashed_password="hash",
            full_name="Test User",
        )
        await repository.create(user)
        
        # Act & Assert
        assert await repository.exists_by_email("exists@example.com") is True
        assert await repository.exists_by_email("notexists@example.com") is False
    
    async def test_email_case_insensitive(self, db_session):
        """Test that email lookups are case-insensitive."""
        # Arrange
        repository = UserRepositoryImpl(db_session)
        tenant_id = uuid4()
        
        user = User.create(
            tenant_id=tenant_id,
            email="Test@Example.COM",
            hashed_password="hash",
            full_name="Test User",
        )
        await repository.create(user)
        
        # Act - Search with different case
        found_lower = await repository.get_by_email("test@example.com", tenant_id)
        found_upper = await repository.get_by_email("TEST@EXAMPLE.COM", tenant_id)
        found_mixed = await repository.get_by_email("TeSt@ExAmPlE.cOm", tenant_id)
        
        # Assert - All variations find the same user
        assert found_lower is not None
        assert found_upper is not None
        assert found_mixed is not None
        assert found_lower.id == found_upper.id == found_mixed.id
