"""Unit tests for TenantIsolatedRepository base class."""

import pytest
from uuid import uuid4
from unittest.mock import AsyncMock, MagicMock

from src.infrastructure.database.base_repository import TenantIsolatedRepository
from src.infrastructure.database.models import User as UserModel


class TestTenantIsolatedRepository:
    """Test suite for TenantIsolatedRepository base class."""
    
    def test_validate_tenant_id_with_valid_id(self):
        """Test that _validate_tenant_id accepts valid UUID."""
        # Arrange
        session = MagicMock()
        repository = TenantIsolatedRepository(session, UserModel)
        tenant_id = uuid4()
        
        # Act & Assert - Should not raise
        repository._validate_tenant_id(tenant_id, "test operation")
    
    def test_validate_tenant_id_with_none_raises_error(self):
        """Test that _validate_tenant_id raises ValueError for None."""
        # Arrange
        session = MagicMock()
        repository = TenantIsolatedRepository(session, UserModel)
        
        # Act & Assert
        with pytest.raises(ValueError, match="tenant_id is required"):
            repository._validate_tenant_id(None, "test operation")
    
    def test_validate_tenant_id_error_message_includes_operation(self):
        """Test that error message includes the operation name."""
        # Arrange
        session = MagicMock()
        repository = TenantIsolatedRepository(session, UserModel)
        
        # Act & Assert
        with pytest.raises(ValueError, match="user creation"):
            repository._validate_tenant_id(None, "user creation")
    
    @pytest.mark.asyncio
    async def test_verify_tenant_ownership_with_valid_entity(self):
        """Test that _verify_tenant_ownership returns entity when found."""
        # Arrange
        session = MagicMock()
        repository = TenantIsolatedRepository(session, UserModel)
        
        entity_id = uuid4()
        tenant_id = uuid4()
        mock_entity = MagicMock()
        
        # Mock the _get_by_id_with_tenant method
        repository._get_by_id_with_tenant = AsyncMock(return_value=mock_entity)
        
        # Act
        result = await repository._verify_tenant_ownership(entity_id, tenant_id, "User")
        
        # Assert
        assert result == mock_entity
        repository._get_by_id_with_tenant.assert_called_once_with(entity_id, tenant_id)
    
    @pytest.mark.asyncio
    async def test_verify_tenant_ownership_with_nonexistent_entity_raises_error(self):
        """Test that _verify_tenant_ownership raises ValueError when entity not found."""
        # Arrange
        session = MagicMock()
        repository = TenantIsolatedRepository(session, UserModel)
        
        entity_id = uuid4()
        tenant_id = uuid4()
        
        # Mock the _get_by_id_with_tenant method to return None
        repository._get_by_id_with_tenant = AsyncMock(return_value=None)
        
        # Act & Assert
        with pytest.raises(ValueError, match="not found or does not belong to tenant"):
            await repository._verify_tenant_ownership(entity_id, tenant_id, "User")
    
    @pytest.mark.asyncio
    async def test_verify_tenant_ownership_error_includes_entity_name(self):
        """Test that error message includes the entity name."""
        # Arrange
        session = MagicMock()
        repository = TenantIsolatedRepository(session, UserModel)
        
        entity_id = uuid4()
        tenant_id = uuid4()
        
        # Mock the _get_by_id_with_tenant method to return None
        repository._get_by_id_with_tenant = AsyncMock(return_value=None)
        
        # Act & Assert
        with pytest.raises(ValueError, match="Workflow.*not found"):
            await repository._verify_tenant_ownership(entity_id, tenant_id, "Workflow")
