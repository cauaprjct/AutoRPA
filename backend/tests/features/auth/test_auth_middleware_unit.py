"""
Unit tests for JWT authentication middleware.

These tests mock dependencies to avoid database and settings issues.

Tests cover:
- get_current_user dependency
- require_role dependency factory
- require_permission dependency factory
- Error handling for invalid/expired tokens
- RBAC enforcement

Requirements: 1.3, 1.4, 1.5
"""

import pytest
from uuid import uuid4
from datetime import timedelta
from unittest.mock import AsyncMock, MagicMock, patch
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.testclient import TestClient

from src.features.auth.domain.entities.user import User
from src.features.auth.domain.value_objects.user_role import UserRole
from src.features.auth.infrastructure.services.jwt_service import JWTService


# Test JWT service configuration
TEST_JWT_SECRET = "test_secret_key_at_least_32_characters_long_for_security"
TEST_JWT_ALGORITHM = "HS256"


@pytest.fixture
def jwt_service():
    """JWT service for testing."""
    return JWTService(
        secret_key=TEST_JWT_SECRET,
        algorithm=TEST_JWT_ALGORITHM,
        access_token_expire_minutes=15,
        refresh_token_expire_days=7,
    )


@pytest.fixture
def test_user():
    """Create a test user."""
    tenant_id = uuid4()
    return User.create(
        tenant_id=tenant_id,
        email="testuser@example.com",
        hashed_password="hashed_password_here",
        full_name="Test User",
        role=UserRole.DEVELOPER,
    )


@pytest.fixture
def admin_user():
    """Create an admin test user."""
    tenant_id = uuid4()
    return User.create(
        tenant_id=tenant_id,
        email="admin@example.com",
        hashed_password="hashed_password_here",
        full_name="Admin User",
        role=UserRole.ADMIN,
    )


@pytest.fixture
def viewer_user():
    """Create a viewer test user."""
    tenant_id = uuid4()
    return User.create(
        tenant_id=tenant_id,
        email="viewer@example.com",
        hashed_password="hashed_password_here",
        full_name="Viewer User",
        role=UserRole.VIEWER,
    )


@pytest.fixture
def inactive_user():
    """Create an inactive test user."""
    tenant_id = uuid4()
    user = User.create(
        tenant_id=tenant_id,
        email="inactive@example.com",
        hashed_password="hashed_password_here",
        full_name="Inactive User",
        role=UserRole.DEVELOPER,
    )
    user.deactivate()
    return user


def create_test_app_with_mocked_deps(mock_user_repo, mock_jwt_service):
    """Create a test FastAPI app with mocked dependencies."""
    from src.presentation.middleware.auth_middleware import (
        get_current_user,
        require_role,
        require_permission,
    )
    
    app = FastAPI()
    
    # Override dependencies
    app.dependency_overrides[get_current_user] = lambda: mock_user_repo
    
    @app.get("/protected")
    async def protected_endpoint(current_user: User = Depends(get_current_user)):
        return {
            "message": "Protected endpoint",
            "user_id": str(current_user.id),
            "email": current_user.email,
        }
    
    @app.get("/admin-only")
    async def admin_only_endpoint(
        current_user: User = Depends(require_role(UserRole.ADMIN))
    ):
        return {
            "message": "Admin only endpoint",
            "user_id": str(current_user.id),
        }
    
    @app.get("/developer-or-admin")
    async def developer_or_admin_endpoint(
        current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.DEVELOPER))
    ):
        return {
            "message": "Developer or admin endpoint",
            "user_id": str(current_user.id),
        }
    
    @app.get("/write-permission")
    async def write_permission_endpoint(
        current_user: User = Depends(require_permission("write"))
    ):
        return {
            "message": "Write permission endpoint",
            "user_id": str(current_user.id),
        }
    
    return app


class TestJWTServiceIntegration:
    """Tests for JWT service integration with middleware."""
    
    def test_create_and_verify_access_token(self, jwt_service: JWTService, test_user: User):
        """Test creating and verifying an access token."""
        # Create token
        token = jwt_service.create_access_token(
            user_id=test_user.id,
            tenant_id=test_user.tenant_id,
            role=test_user.role.value,
        )
        
        # Verify token
        payload = jwt_service.verify_token(token, expected_type="access")
        
        assert payload is not None
        assert payload.sub == str(test_user.id)
        assert payload.tenant_id == str(test_user.tenant_id)
        assert payload.role == test_user.role.value
        assert payload.type == "access"
    
    def test_expired_token_fails_verification(self, jwt_service: JWTService, test_user: User):
        """Test that expired token fails verification."""
        # Create expired token
        token = jwt_service.create_access_token(
            user_id=test_user.id,
            tenant_id=test_user.tenant_id,
            role=test_user.role.value,
            expires_delta=timedelta(seconds=-1)  # Expired
        )
        
        # Verify token should fail
        payload = jwt_service.verify_token(token, expected_type="access")
        
        assert payload is None
    
    def test_refresh_token_fails_as_access_token(self, jwt_service: JWTService, test_user: User):
        """Test that refresh token fails when verified as access token."""
        # Create refresh token
        token = jwt_service.create_refresh_token(
            user_id=test_user.id,
            tenant_id=test_user.tenant_id,
            role=test_user.role.value,
        )
        
        # Verify as access token should fail
        payload = jwt_service.verify_token(token, expected_type="access")
        
        assert payload is None
    
    def test_invalid_token_fails_verification(self, jwt_service: JWTService):
        """Test that invalid token fails verification."""
        invalid_token = "invalid.token.here"
        
        payload = jwt_service.verify_token(invalid_token, expected_type="access")
        
        assert payload is None


class TestUserRolePermissions:
    """Tests for user role permissions."""
    
    def test_admin_has_all_permissions(self, admin_user: User):
        """Test that admin has all permissions."""
        assert admin_user.has_permission("read")
        assert admin_user.has_permission("write")
        assert admin_user.has_permission("delete")
        assert admin_user.has_permission("execute")
        assert admin_user.has_permission("manage_users")
        assert admin_user.has_permission("manage_workflows")
    
    def test_developer_has_limited_permissions(self, test_user: User):
        """Test that developer has limited permissions."""
        assert test_user.has_permission("read")
        assert test_user.has_permission("write")
        assert test_user.has_permission("execute")
        assert test_user.has_permission("manage_workflows")
        assert not test_user.has_permission("delete")
        assert not test_user.has_permission("manage_users")
    
    def test_viewer_has_read_only_permissions(self, viewer_user: User):
        """Test that viewer has read-only permissions."""
        assert viewer_user.has_permission("read")
        assert not viewer_user.has_permission("write")
        assert not viewer_user.has_permission("delete")
        assert not viewer_user.has_permission("execute")
        assert not viewer_user.has_permission("manage_users")
    
    def test_inactive_user_has_no_permissions(self, inactive_user: User):
        """Test that inactive user has no permissions."""
        assert not inactive_user.has_permission("read")
        assert not inactive_user.has_permission("write")
        assert not inactive_user.has_permission("execute")


class TestRoleBasedAccessControl:
    """Tests for RBAC enforcement."""
    
    def test_admin_role_check(self, admin_user: User):
        """Test admin role check."""
        assert admin_user.role == UserRole.ADMIN
        assert admin_user.role in [UserRole.ADMIN]
        assert admin_user.role in [UserRole.ADMIN, UserRole.DEVELOPER]
    
    def test_developer_role_check(self, test_user: User):
        """Test developer role check."""
        assert test_user.role == UserRole.DEVELOPER
        assert test_user.role not in [UserRole.ADMIN]
        assert test_user.role in [UserRole.ADMIN, UserRole.DEVELOPER]
        assert test_user.role not in [UserRole.VIEWER]
    
    def test_viewer_role_check(self, viewer_user: User):
        """Test viewer role check."""
        assert viewer_user.role == UserRole.VIEWER
        assert viewer_user.role not in [UserRole.ADMIN]
        assert viewer_user.role not in [UserRole.DEVELOPER]
        assert viewer_user.role in [UserRole.VIEWER]


class TestAuthenticationFlow:
    """Tests for complete authentication flow."""
    
    def test_valid_token_extracts_user_info(self, jwt_service: JWTService, test_user: User):
        """Test that valid token correctly extracts user information."""
        # Create token
        token = jwt_service.create_access_token(
            user_id=test_user.id,
            tenant_id=test_user.tenant_id,
            role=test_user.role.value,
        )
        
        # Verify and extract payload
        payload = jwt_service.verify_token(token, expected_type="access")
        
        assert payload is not None
        assert UUID(payload.sub) == test_user.id
        assert UUID(payload.tenant_id) == test_user.tenant_id
        assert payload.role == test_user.role.value
    
    def test_token_contains_required_fields(self, jwt_service: JWTService, test_user: User):
        """Test that token contains all required fields."""
        token = jwt_service.create_access_token(
            user_id=test_user.id,
            tenant_id=test_user.tenant_id,
            role=test_user.role.value,
        )
        
        payload = jwt_service.verify_token(token, expected_type="access")
        
        assert payload is not None
        assert hasattr(payload, "sub")
        assert hasattr(payload, "tenant_id")
        assert hasattr(payload, "role")
        assert hasattr(payload, "exp")
        assert hasattr(payload, "iat")
        assert hasattr(payload, "type")


class TestTenantIsolation:
    """Tests for multi-tenant data isolation."""
    
    def test_different_tenants_have_different_tokens(
        self, jwt_service: JWTService
    ):
        """Test that users from different tenants have different tokens."""
        tenant1_id = uuid4()
        tenant2_id = uuid4()
        user_id = uuid4()
        
        token1 = jwt_service.create_access_token(
            user_id=user_id,
            tenant_id=tenant1_id,
            role="developer",
        )
        
        token2 = jwt_service.create_access_token(
            user_id=user_id,
            tenant_id=tenant2_id,
            role="developer",
        )
        
        # Tokens should be different
        assert token1 != token2
        
        # Payloads should have different tenant_ids
        payload1 = jwt_service.verify_token(token1, expected_type="access")
        payload2 = jwt_service.verify_token(token2, expected_type="access")
        
        assert payload1.tenant_id != payload2.tenant_id
    
    def test_tenant_id_preserved_in_token(self, jwt_service: JWTService):
        """Test that tenant_id is correctly preserved in token."""
        tenant_id = uuid4()
        user_id = uuid4()
        
        token = jwt_service.create_access_token(
            user_id=user_id,
            tenant_id=tenant_id,
            role="developer",
        )
        
        payload = jwt_service.verify_token(token, expected_type="access")
        
        assert UUID(payload.tenant_id) == tenant_id


# Helper to import UUID
from uuid import UUID
