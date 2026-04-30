"""
Test to verify pytest fixtures are working correctly.
Requirements: 18.3
"""
import pytest
from uuid import UUID


def test_test_tenant_id_fixture(test_tenant_id):
    """Test that test_tenant_id fixture provides a UUID"""
    assert isinstance(test_tenant_id, UUID)


def test_test_user_id_fixture(test_user_id):
    """Test that test_user_id fixture provides a UUID"""
    assert isinstance(test_user_id, UUID)


def test_test_user_fixture(test_user):
    """Test that test_user fixture provides user data"""
    assert "id" in test_user
    assert "tenant_id" in test_user
    assert "email" in test_user
    assert test_user["email"] == "test@example.com"
    assert test_user["role"] == "admin"


def test_test_access_token_fixture(test_access_token):
    """Test that test_access_token fixture provides a JWT token"""
    assert isinstance(test_access_token, str)
    assert len(test_access_token) > 0
    # JWT tokens have 3 parts separated by dots
    assert test_access_token.count(".") == 2


def test_sample_user_data_fixture(sample_user_data):
    """Test that sample_user_data fixture provides user data"""
    assert "email" in sample_user_data
    assert "password" in sample_user_data
    assert "full_name" in sample_user_data
    assert "role" in sample_user_data


def test_sample_tenant_data_fixture(sample_tenant_data):
    """Test that sample_tenant_data fixture provides tenant data"""
    assert "name" in sample_tenant_data
    assert "slug" in sample_tenant_data
    assert "is_active" in sample_tenant_data


def test_sample_workflow_data_fixture(sample_workflow_data):
    """Test that sample_workflow_data fixture provides workflow data"""
    assert "name" in sample_workflow_data
    assert "nodes" in sample_workflow_data
    assert "edges" in sample_workflow_data
    assert len(sample_workflow_data["nodes"]) > 0


@pytest.mark.asyncio
async def test_async_client_fixture(async_client):
    """Test that async_client fixture provides an HTTP client"""
    # Make a simple request to the root endpoint
    response = await async_client.get("/")
    assert response.status_code in [200, 404]  # Either works or endpoint doesn't exist


@pytest.mark.asyncio
async def test_db_session_fixture(db_session):
    """Test that db_session fixture provides a database session"""
    from sqlalchemy.ext.asyncio import AsyncSession
    assert isinstance(db_session, AsyncSession)


@pytest.mark.asyncio
async def test_test_tenant_fixture(test_tenant):
    """Test that test_tenant fixture creates a tenant in the database"""
    assert "id" in test_tenant
    assert "name" in test_tenant
    assert test_tenant["name"] == "Test Company"
    assert test_tenant["slug"] == "test-company"


@pytest.mark.asyncio
async def test_test_user_db_fixture(test_user_db):
    """Test that test_user_db fixture creates a user in the database"""
    assert "id" in test_user_db
    assert "email" in test_user_db
    assert test_user_db["email"] == "admin@example.com"
    assert test_user_db["role"] == "admin"
    assert "password" in test_user_db  # Plain password for testing


@pytest.mark.asyncio
async def test_test_developer_user_fixture(test_developer_user):
    """Test that test_developer_user fixture creates a developer user"""
    assert "id" in test_developer_user
    assert "email" in test_developer_user
    assert test_developer_user["email"] == "developer@example.com"
    assert test_developer_user["role"] == "developer"


@pytest.mark.asyncio
async def test_test_viewer_user_fixture(test_viewer_user):
    """Test that test_viewer_user fixture creates a viewer user"""
    assert "id" in test_viewer_user
    assert "email" in test_viewer_user
    assert test_viewer_user["email"] == "viewer@example.com"
    assert test_viewer_user["role"] == "viewer"


@pytest.mark.asyncio
async def test_test_tenant_2_fixture(test_tenant_2):
    """Test that test_tenant_2 fixture creates a second tenant"""
    assert "id" in test_tenant_2
    assert "name" in test_tenant_2
    assert test_tenant_2["name"] == "Test Company 2"
    assert test_tenant_2["slug"] == "test-company-2"


@pytest.mark.asyncio
async def test_multi_tenant_isolation(test_tenant, test_tenant_2):
    """Test that two tenants have different IDs"""
    assert test_tenant["id"] != test_tenant_2["id"]
    assert test_tenant["slug"] != test_tenant_2["slug"]
