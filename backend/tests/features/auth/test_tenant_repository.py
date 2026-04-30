"""Integration tests for TenantRepository implementation."""

import pytest
from uuid import uuid4

from src.features.auth.domain.entities.tenant import Tenant
from src.features.auth.infrastructure.repositories.tenant_repository_impl import TenantRepositoryImpl


@pytest.mark.asyncio
class TestTenantRepository:
    """Test suite for TenantRepository."""
    
    async def test_create_tenant(self, db_session):
        """Test creating a new tenant."""
        # Arrange
        repository = TenantRepositoryImpl(db_session)
        tenant = Tenant.create(
            name="Test Company",
            slug="test-company",
            max_concurrent_executions=20,
            settings={"feature_flags": {"ai_enabled": True}}
        )
        
        # Act
        created_tenant = await repository.create(tenant)
        
        # Assert
        assert created_tenant.id == tenant.id
        assert created_tenant.name == "Test Company"
        assert created_tenant.slug == "test-company"
        assert created_tenant.is_active is True
        assert created_tenant.max_concurrent_executions == 20
        assert created_tenant.settings == {"feature_flags": {"ai_enabled": True}}
    
    async def test_create_tenant_duplicate_slug_raises_error(self, db_session):
        """Test that creating a tenant with duplicate slug raises ValueError."""
        # Arrange
        repository = TenantRepositoryImpl(db_session)
        
        tenant1 = Tenant.create(
            name="Company 1",
            slug="duplicate-slug"
        )
        await repository.create(tenant1)
        
        tenant2 = Tenant.create(
            name="Company 2",
            slug="duplicate-slug"
        )
        
        # Act & Assert
        with pytest.raises(ValueError, match="already exists"):
            await repository.create(tenant2)
    
    async def test_get_by_id(self, db_session):
        """Test getting tenant by ID."""
        # Arrange
        repository = TenantRepositoryImpl(db_session)
        tenant = Tenant.create(
            name="Test Company",
            slug="test-company"
        )
        created_tenant = await repository.create(tenant)
        
        # Act
        found_tenant = await repository.get_by_id(created_tenant.id)
        
        # Assert
        assert found_tenant is not None
        assert found_tenant.id == created_tenant.id
        assert found_tenant.name == "Test Company"
        assert found_tenant.slug == "test-company"
    
    async def test_get_by_id_not_found(self, db_session):
        """Test getting tenant by non-existent ID returns None."""
        # Arrange
        repository = TenantRepositoryImpl(db_session)
        non_existent_id = uuid4()
        
        # Act
        found_tenant = await repository.get_by_id(non_existent_id)
        
        # Assert
        assert found_tenant is None
    
    async def test_get_by_slug(self, db_session):
        """Test getting tenant by slug."""
        # Arrange
        repository = TenantRepositoryImpl(db_session)
        tenant = Tenant.create(
            name="Test Company",
            slug="test-company"
        )
        await repository.create(tenant)
        
        # Act
        found_tenant = await repository.get_by_slug("test-company")
        
        # Assert
        assert found_tenant is not None
        assert found_tenant.slug == "test-company"
        assert found_tenant.name == "Test Company"
    
    async def test_get_by_slug_not_found(self, db_session):
        """Test getting tenant by non-existent slug returns None."""
        # Arrange
        repository = TenantRepositoryImpl(db_session)
        
        # Act
        found_tenant = await repository.get_by_slug("non-existent-slug")
        
        # Assert
        assert found_tenant is None
    
    async def test_get_by_slug_case_insensitive(self, db_session):
        """Test that slug lookups are case-insensitive."""
        # Arrange
        repository = TenantRepositoryImpl(db_session)
        tenant = Tenant.create(
            name="Test Company",
            slug="Test-Company"
        )
        await repository.create(tenant)
        
        # Act - Search with different case
        found_lower = await repository.get_by_slug("test-company")
        found_upper = await repository.get_by_slug("TEST-COMPANY")
        found_mixed = await repository.get_by_slug("TeSt-CoMpAnY")
        
        # Assert - All variations find the same tenant
        assert found_lower is not None
        assert found_upper is not None
        assert found_mixed is not None
        assert found_lower.id == found_upper.id == found_mixed.id
    
    async def test_update_tenant(self, db_session):
        """Test updating a tenant."""
        # Arrange
        repository = TenantRepositoryImpl(db_session)
        tenant = Tenant.create(
            name="Original Name",
            slug="original-slug",
            max_concurrent_executions=10
        )
        created_tenant = await repository.create(tenant)
        
        # Act - Update tenant
        created_tenant.name = "Updated Name"
        created_tenant.max_concurrent_executions = 25
        created_tenant.update_settings({"new_feature": True})
        updated_tenant = await repository.update(created_tenant)
        
        # Assert
        assert updated_tenant.name == "Updated Name"
        assert updated_tenant.max_concurrent_executions == 25
        assert updated_tenant.settings["new_feature"] is True
        
        # Verify persistence
        fetched_tenant = await repository.get_by_id(created_tenant.id)
        assert fetched_tenant.name == "Updated Name"
        assert fetched_tenant.max_concurrent_executions == 25
    
    async def test_update_tenant_not_found_raises_error(self, db_session):
        """Test that updating non-existent tenant raises error."""
        # Arrange
        repository = TenantRepositoryImpl(db_session)
        tenant = Tenant.create(
            name="Non-existent",
            slug="non-existent"
        )
        tenant.id = uuid4()  # Use non-existent ID
        
        # Act & Assert
        with pytest.raises(ValueError, match="not found"):
            await repository.update(tenant)
    
    async def test_update_tenant_duplicate_slug_raises_error(self, db_session):
        """Test that updating tenant to duplicate slug raises error."""
        # Arrange
        repository = TenantRepositoryImpl(db_session)
        
        tenant1 = Tenant.create(name="Company 1", slug="company-1")
        await repository.create(tenant1)
        
        tenant2 = Tenant.create(name="Company 2", slug="company-2")
        created_tenant2 = await repository.create(tenant2)
        
        # Act - Try to update tenant2 to use tenant1's slug
        created_tenant2.slug = "company-1"
        
        # Assert
        with pytest.raises(ValueError, match="already exists"):
            await repository.update(created_tenant2)
    
    async def test_list_all_tenants(self, db_session):
        """Test listing all tenants."""
        # Arrange
        repository = TenantRepositoryImpl(db_session)
        
        # Create multiple tenants
        for i in range(5):
            tenant = Tenant.create(
                name=f"Company {i}",
                slug=f"company-{i}"
            )
            await repository.create(tenant)
        
        # Act
        tenants = await repository.list_all()
        
        # Assert
        assert len(tenants) >= 5  # At least the ones we created
        tenant_slugs = [t.slug for t in tenants]
        for i in range(5):
            assert f"company-{i}" in tenant_slugs
    
    async def test_list_all_with_pagination(self, db_session):
        """Test pagination in list_all."""
        # Arrange
        repository = TenantRepositoryImpl(db_session)
        
        # Create 5 tenants
        for i in range(5):
            tenant = Tenant.create(
                name=f"Company {i}",
                slug=f"pagination-test-{i}"
            )
            await repository.create(tenant)
        
        # Act - Get first page (2 tenants)
        page1 = await repository.list_all(skip=0, limit=2)
        
        # Act - Get second page (2 tenants)
        page2 = await repository.list_all(skip=2, limit=2)
        
        # Act - Get third page (1 tenant)
        page3 = await repository.list_all(skip=4, limit=2)
        
        # Assert
        assert len(page1) == 2
        assert len(page2) == 2
        assert len(page3) >= 1
        
        # Verify no duplicates in first 5 results
        all_tenant_ids = [t.id for t in page1 + page2 + page3[:1]]
        assert len(all_tenant_ids) == len(set(all_tenant_ids))
    
    async def test_list_all_active_only(self, db_session):
        """Test listing only active tenants."""
        # Arrange
        repository = TenantRepositoryImpl(db_session)
        
        # Create active tenants
        active_tenant1 = Tenant.create(name="Active 1", slug="active-1")
        await repository.create(active_tenant1)
        
        active_tenant2 = Tenant.create(name="Active 2", slug="active-2")
        await repository.create(active_tenant2)
        
        # Create inactive tenant
        inactive_tenant = Tenant.create(name="Inactive", slug="inactive")
        created_inactive = await repository.create(inactive_tenant)
        created_inactive.deactivate()
        await repository.update(created_inactive)
        
        # Act - List all tenants
        all_tenants = await repository.list_all(active_only=False)
        
        # Act - List only active tenants
        active_tenants = await repository.list_all(active_only=True)
        
        # Assert
        all_slugs = [t.slug for t in all_tenants]
        active_slugs = [t.slug for t in active_tenants]
        
        assert "active-1" in all_slugs
        assert "active-2" in all_slugs
        assert "inactive" in all_slugs
        
        assert "active-1" in active_slugs
        assert "active-2" in active_slugs
        assert "inactive" not in active_slugs
    
    async def test_exists_by_slug(self, db_session):
        """Test checking if tenant exists by slug."""
        # Arrange
        repository = TenantRepositoryImpl(db_session)
        tenant = Tenant.create(
            name="Test Company",
            slug="exists-test"
        )
        await repository.create(tenant)
        
        # Act & Assert
        assert await repository.exists_by_slug("exists-test") is True
        assert await repository.exists_by_slug("does-not-exist") is False
    
    async def test_tenant_activation_deactivation(self, db_session):
        """Test tenant activation and deactivation."""
        # Arrange
        repository = TenantRepositoryImpl(db_session)
        tenant = Tenant.create(
            name="Test Company",
            slug="activation-test"
        )
        created_tenant = await repository.create(tenant)
        
        # Assert - Initially active
        assert created_tenant.is_active is True
        
        # Act - Deactivate
        created_tenant.deactivate()
        updated_tenant = await repository.update(created_tenant)
        
        # Assert - Now inactive
        assert updated_tenant.is_active is False
        
        # Act - Reactivate
        updated_tenant.activate()
        reactivated_tenant = await repository.update(updated_tenant)
        
        # Assert - Active again
        assert reactivated_tenant.is_active is True
    
    async def test_tenant_can_execute_robot(self, db_session):
        """Test tenant's can_execute_robot method."""
        # Arrange
        repository = TenantRepositoryImpl(db_session)
        tenant = Tenant.create(
            name="Test Company",
            slug="execution-test",
            max_concurrent_executions=5
        )
        created_tenant = await repository.create(tenant)
        
        # Assert - Can execute when under limit
        assert created_tenant.can_execute_robot(current_executions=0) is True
        assert created_tenant.can_execute_robot(current_executions=4) is True
        
        # Assert - Cannot execute when at or over limit
        assert created_tenant.can_execute_robot(current_executions=5) is False
        assert created_tenant.can_execute_robot(current_executions=10) is False
        
        # Act - Deactivate tenant
        created_tenant.deactivate()
        await repository.update(created_tenant)
        
        # Assert - Cannot execute when inactive
        assert created_tenant.can_execute_robot(current_executions=0) is False
    
    async def test_tenant_settings_update(self, db_session):
        """Test updating tenant settings."""
        # Arrange
        repository = TenantRepositoryImpl(db_session)
        tenant = Tenant.create(
            name="Test Company",
            slug="settings-test",
            settings={"initial": "value"}
        )
        created_tenant = await repository.create(tenant)
        
        # Act - Update settings
        created_tenant.update_settings({"new_key": "new_value", "another": 123})
        updated_tenant = await repository.update(created_tenant)
        
        # Assert - Settings merged
        assert updated_tenant.settings["initial"] == "value"
        assert updated_tenant.settings["new_key"] == "new_value"
        assert updated_tenant.settings["another"] == 123
        
        # Verify persistence
        fetched_tenant = await repository.get_by_id(created_tenant.id)
        assert fetched_tenant.settings["initial"] == "value"
        assert fetched_tenant.settings["new_key"] == "new_value"
