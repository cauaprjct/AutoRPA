"""
Tests for JWT authentication middleware.

Tests cover:
- get_current_user dependency
- require_role dependency factory
- require_permission dependency factory
- Error handling for invalid/expired tokens
- RBAC enforcement

Requirements: 1.3, 1.4, 1.5
"""

import os
import pytest
from uuid import uuid4
from datetime import datetime, timedelta, timezone
from unittest.mock import patch, MagicMock
from fastapi import FastAPI, Depends, HTTPException
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession

# Set test environment variables before importing anything that uses settings
os.environ.setdefault("DATABASE_URL", "postgresql+asyncpg://test:test@localhost:5432/test")
os.environ.setdefault("REDIS_URL", "redis://localhost:6379/0")
os.environ.setdefault("JWT_SECRET", "test_secret_key_at_least_32_characters_long_for_security")
os.environ.setdefault("JWT_ALGORITHM", "HS256")
os.environ.setdefault("FRONTEND_URL", "http://localhost:3000")
os.environ.setdefault("BACKEND_URL", "http://localhost:8000")

from src.features.auth.domain.entities.user import User
from src.features.auth.domain.value_objects.user_role import UserRole
from src.features.auth.infrastructure.services.jwt_service import JWTService
from src.features.auth.infrastructure.repositories.user_repository_impl import UserRepositoryImpl
from src.features.auth.infrastructure.services.password_service import PasswordService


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
def password_service():
    """Password service for testing."""
    return PasswordService(salt_rounds=4)  # Lower rounds for faster tests


@pytest.fixture
async def test_user(db_session: AsyncSession, password_service: PasswordService) -> User:
    """Create a test user in the database."""
    tenant_id = uuid4()
    user = User.create(
        tenant_id=tenant_id,
        email="testuser@example.com",
        hashed_password=password_service.hash_password("SecurePassword123!"),
        full_name="Test User",
        role=UserRole.DEVELOPER,
    )
    
    user_repository = UserRepositoryImpl(session=db_session)
    created_user = await user_repository.create(user)
    await db_session.commit()
    
    return created_user


@pytest.fixture
async def admin_user(db_session: AsyncSession, password_service: PasswordService) -> User:
    """Create an admin test user in the database."""
    tenant_id = uuid4()
    user = User.create(
        tenant_id=tenant_id,
        email="admin@example.com",
        hashed_password=password_service.hash_password("AdminPassword123!"),
        full_name="Admin User",
        role=UserRole.ADMIN,
    )
    
    user_repository = UserRepositoryImpl(session=db_session)
    created_user = await user_repository.create(user)
    await db_session.commit()
    
    return created_user


@pytest.fixture
async def viewer_user(db_session: AsyncSession, password_service: PasswordService) -> User:
    """Create a viewer test user in the database."""
    tenant_id = uuid4()
    user = User.create(
        tenant_id=tenant_id,
        email="viewer@example.com",
        hashed_password=password_service.hash_password("ViewerPassword123!"),
        full_name="Viewer User",
        role=UserRole.VIEWER,
    )
    
    user_repository = UserRepositoryImpl(session=db_session)
    created_user = await user_repository.create(user)
    await db_session.commit()
    
    return created_user


@pytest.fixture
async def inactive_user(db_session: AsyncSession, password_service: PasswordService) -> User:
    """Create an inactive test user in the database."""
    tenant_id = uuid4()
    user = User.create(
        tenant_id=tenant_id,
        email="inactive@example.com",
        hashed_password=password_service.hash_password("InactivePassword123!"),
        full_name="Inactive User",
        role=UserRole.DEVELOPER,
    )
    user.deactivate()
    
    user_repository = UserRepositoryImpl(session=db_session)
    created_user = await user_repository.create(user)
    await db_session.commit()
    
    return created_user


def create_test_app():
    """Create a test FastAPI app with protected endpoints."""
    # Import here to avoid settings validation at module level
    from src.presentation.middleware.auth_middleware import (
        get_current_user,
        require_role,
        require_permission,
    )
    
    app = FastAPI()
    
    @app.get("/public")
    async def public_endpoint():
        return {"message": "Public endpoint"}
    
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


class TestGetCurrentUser:
    """Tests for get_current_user dependency."""
    
    @pytest.mark.asyncio
    async def test_valid_token_returns_user(
        self, test_user: User, jwt_service: JWTService
    ):
        """Test that valid JWT token returns the authenticated user."""
        # Create valid access token
        token = jwt_service.create_access_token(
            user_id=test_user.id,
            tenant_id=test_user.tenant_id,
            role=test_user.role.value,
        )
        
        # Create test app and client
        app = create_test_app()
        client = TestClient(app)
        
        # Make request with valid token
        response = client.get(
            "/protected",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        # Assert successful response
        assert response.status_code == 200
        data = response.json()
        assert data["user_id"] == str(test_user.id)
        assert data["email"] == test_user.email
    
    @pytest.mark.asyncio
    async def test_missing_token_returns_401(self):
        """Test that missing Authorization header returns 401."""
        app = create_test_app()
        client = TestClient(app)
        
        # Make request without token
        response = client.get("/protected")
        
        # Assert 401 Unauthorized
        assert response.status_code == 401
        data = response.json()
        assert "not authenticated" in data["detail"].lower()
    
    @pytest.mark.asyncio
    async def test_invalid_token_returns_401(self):
        """Test that invalid JWT token returns 401."""
        app = create_test_app()
        client = TestClient(app)
        
        # Make request with invalid token
        response = client.get(
            "/protected",
            headers={"Authorization": "Bearer invalid_token_here"}
        )
        
        # Assert 401 Unauthorized
        assert response.status_code == 401
        data = response.json()
        assert "invalid" in data["detail"].lower() or "expired" in data["detail"].lower()
    
    @pytest.mark.asyncio
    async def test_expired_token_returns_401(
        self, test_user: User, jwt_service: JWTService
    ):
        """Test that expired JWT token returns 401."""
        # Create expired access token (expired 1 hour ago)
        token = jwt_service.create_access_token(
            user_id=test_user.id,
            tenant_id=test_user.tenant_id,
            role=test_user.role.value,
            expires_delta=timedelta(hours=-1)  # Expired
        )
        
        app = create_test_app()
        client = TestClient(app)
        
        # Make request with expired token
        response = client.get(
            "/protected",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        # Assert 401 Unauthorized
        assert response.status_code == 401
        data = response.json()
        assert "invalid" in data["detail"].lower() or "expired" in data["detail"].lower()
    
    @pytest.mark.asyncio
    async def test_refresh_token_as_access_token_returns_401(
        self, test_user: User, jwt_service: JWTService
    ):
        """Test that using refresh token as access token returns 401."""
        # Create refresh token (not access token)
        token = jwt_service.create_refresh_token(
            user_id=test_user.id,
            tenant_id=test_user.tenant_id,
            role=test_user.role.value,
        )
        
        app = create_test_app()
        client = TestClient(app)
        
        # Make request with refresh token (should fail)
        response = client.get(
            "/protected",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        # Assert 401 Unauthorized
        assert response.status_code == 401
    
    @pytest.mark.asyncio
    async def test_inactive_user_returns_401(
        self, inactive_user: User, jwt_service: JWTService
    ):
        """Test that inactive user cannot authenticate even with valid token."""
        # Create valid token for inactive user
        token = jwt_service.create_access_token(
            user_id=inactive_user.id,
            tenant_id=inactive_user.tenant_id,
            role=inactive_user.role.value,
        )
        
        app = create_test_app()
        client = TestClient(app)
        
        # Make request with valid token for inactive user
        response = client.get(
            "/protected",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        # Assert 401 Unauthorized
        assert response.status_code == 401
        data = response.json()
        assert "inactive" in data["detail"].lower()
    
    @pytest.mark.asyncio
    async def test_nonexistent_user_returns_401(self, jwt_service: JWTService):
        """Test that token for non-existent user returns 401."""
        # Create token for non-existent user
        fake_user_id = uuid4()
        fake_tenant_id = uuid4()
        token = jwt_service.create_access_token(
            user_id=fake_user_id,
            tenant_id=fake_tenant_id,
            role="developer",
        )
        
        app = create_test_app()
        client = TestClient(app)
        
        # Make request with token for non-existent user
        response = client.get(
            "/protected",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        # Assert 401 Unauthorized
        assert response.status_code == 401
        data = response.json()
        assert "not found" in data["detail"].lower()


class TestRequireRole:
    """Tests for require_role dependency factory."""
    
    @pytest.mark.asyncio
    async def test_admin_can_access_admin_endpoint(
        self, admin_user: User, jwt_service: JWTService
    ):
        """Test that admin user can access admin-only endpoint."""
        token = jwt_service.create_access_token(
            user_id=admin_user.id,
            tenant_id=admin_user.tenant_id,
            role=admin_user.role.value,
        )
        
        app = create_test_app()
        client = TestClient(app)
        
        response = client.get(
            "/admin-only",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["user_id"] == str(admin_user.id)
    
    @pytest.mark.asyncio
    async def test_developer_cannot_access_admin_endpoint(
        self, test_user: User, jwt_service: JWTService
    ):
        """Test that developer user cannot access admin-only endpoint."""
        token = jwt_service.create_access_token(
            user_id=test_user.id,
            tenant_id=test_user.tenant_id,
            role=test_user.role.value,
        )
        
        app = create_test_app()
        client = TestClient(app)
        
        response = client.get(
            "/admin-only",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        # Assert 403 Forbidden
        assert response.status_code == 403
        data = response.json()
        assert "insufficient permissions" in data["detail"].lower()
        assert "admin" in data["detail"].lower()
    
    @pytest.mark.asyncio
    async def test_viewer_cannot_access_admin_endpoint(
        self, viewer_user: User, jwt_service: JWTService
    ):
        """Test that viewer user cannot access admin-only endpoint."""
        token = jwt_service.create_access_token(
            user_id=viewer_user.id,
            tenant_id=viewer_user.tenant_id,
            role=viewer_user.role.value,
        )
        
        app = create_test_app()
        client = TestClient(app)
        
        response = client.get(
            "/admin-only",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        # Assert 403 Forbidden
        assert response.status_code == 403
        data = response.json()
        assert "insufficient permissions" in data["detail"].lower()
    
    @pytest.mark.asyncio
    async def test_developer_can_access_developer_or_admin_endpoint(
        self, test_user: User, jwt_service: JWTService
    ):
        """Test that developer can access endpoint requiring developer or admin."""
        token = jwt_service.create_access_token(
            user_id=test_user.id,
            tenant_id=test_user.tenant_id,
            role=test_user.role.value,
        )
        
        app = create_test_app()
        client = TestClient(app)
        
        response = client.get(
            "/developer-or-admin",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["user_id"] == str(test_user.id)
    
    @pytest.mark.asyncio
    async def test_admin_can_access_developer_or_admin_endpoint(
        self, admin_user: User, jwt_service: JWTService
    ):
        """Test that admin can access endpoint requiring developer or admin."""
        token = jwt_service.create_access_token(
            user_id=admin_user.id,
            tenant_id=admin_user.tenant_id,
            role=admin_user.role.value,
        )
        
        app = create_test_app()
        client = TestClient(app)
        
        response = client.get(
            "/developer-or-admin",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["user_id"] == str(admin_user.id)
    
    @pytest.mark.asyncio
    async def test_viewer_cannot_access_developer_or_admin_endpoint(
        self, viewer_user: User, jwt_service: JWTService
    ):
        """Test that viewer cannot access endpoint requiring developer or admin."""
        token = jwt_service.create_access_token(
            user_id=viewer_user.id,
            tenant_id=viewer_user.tenant_id,
            role=viewer_user.role.value,
        )
        
        app = create_test_app()
        client = TestClient(app)
        
        response = client.get(
            "/developer-or-admin",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        # Assert 403 Forbidden
        assert response.status_code == 403
        data = response.json()
        assert "insufficient permissions" in data["detail"].lower()


class TestRequirePermission:
    """Tests for require_permission dependency factory."""
    
    @pytest.mark.asyncio
    async def test_admin_has_write_permission(
        self, admin_user: User, jwt_service: JWTService
    ):
        """Test that admin user has write permission."""
        token = jwt_service.create_access_token(
            user_id=admin_user.id,
            tenant_id=admin_user.tenant_id,
            role=admin_user.role.value,
        )
        
        app = create_test_app()
        client = TestClient(app)
        
        response = client.get(
            "/write-permission",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["user_id"] == str(admin_user.id)
    
    @pytest.mark.asyncio
    async def test_developer_has_write_permission(
        self, test_user: User, jwt_service: JWTService
    ):
        """Test that developer user has write permission."""
        token = jwt_service.create_access_token(
            user_id=test_user.id,
            tenant_id=test_user.tenant_id,
            role=test_user.role.value,
        )
        
        app = create_test_app()
        client = TestClient(app)
        
        response = client.get(
            "/write-permission",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["user_id"] == str(test_user.id)
    
    @pytest.mark.asyncio
    async def test_viewer_does_not_have_write_permission(
        self, viewer_user: User, jwt_service: JWTService
    ):
        """Test that viewer user does not have write permission."""
        token = jwt_service.create_access_token(
            user_id=viewer_user.id,
            tenant_id=viewer_user.tenant_id,
            role=viewer_user.role.value,
        )
        
        app = create_test_app()
        client = TestClient(app)
        
        response = client.get(
            "/write-permission",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        # Assert 403 Forbidden
        assert response.status_code == 403
        data = response.json()
        assert "insufficient permissions" in data["detail"].lower()
        assert "write" in data["detail"].lower()


class TestTenantIsolation:
    """Tests for multi-tenant data isolation in authentication."""
    
    @pytest.mark.asyncio
    async def test_user_from_different_tenant_cannot_authenticate(
        self, test_user: User, jwt_service: JWTService
    ):
        """Test that user cannot authenticate with wrong tenant_id in token."""
        # Create token with different tenant_id
        wrong_tenant_id = uuid4()
        token = jwt_service.create_access_token(
            user_id=test_user.id,
            tenant_id=wrong_tenant_id,  # Wrong tenant
            role=test_user.role.value,
        )
        
        app = create_test_app()
        client = TestClient(app)
        
        response = client.get(
            "/protected",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        # Assert 401 Unauthorized (user not found in that tenant)
        assert response.status_code == 401
        data = response.json()
        assert "not found" in data["detail"].lower() or "tenant" in data["detail"].lower()
