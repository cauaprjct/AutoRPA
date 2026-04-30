"""
Integration test for RBAC (Role-Based Access Control) validation.

This test validates that the RBAC permission model works correctly across all roles:
- Admin: Can perform all actions (read, write, delete, execute, manage_users)
- Developer: Can read, write, and execute but NOT manage users or delete
- Viewer: Can only read data, no write/execute/delete/manage_users

Task: 10.3 - Validate RBAC permissions
Requirements: 1.4, 1.5
"""

import os
import pytest
from uuid import uuid4
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession

# Set test environment variables
os.environ.setdefault("DATABASE_URL", "postgresql+asyncpg://test:test@localhost:5432/test")
os.environ.setdefault("REDIS_URL", "redis://localhost:6379/0")
os.environ.setdefault("JWT_SECRET", "test_secret_key_at_least_32_characters_long_for_security")
os.environ.setdefault("JWT_ALGORITHM", "HS256")
os.environ.setdefault("FRONTEND_URL", "http://localhost:3000")
os.environ.setdefault("BACKEND_URL", "http://localhost:8000")

from src.features.auth.domain.entities.user import User
from src.features.auth.domain.value_objects.user_role import UserRole
from src.features.auth.infrastructure.services.jwt_service import JWTService
from src.features.auth.infrastructure.services.password_service import PasswordService
from src.features.auth.infrastructure.repositories.user_repository_impl import UserRepositoryImpl
from src.presentation.middleware.auth_middleware import (
    get_current_user,
    require_permission,
)


# Test configuration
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
    return PasswordService(salt_rounds=4)


@pytest.fixture
async def admin_user(db_session: AsyncSession, password_service: PasswordService) -> User:
    """Create an admin user for testing."""
    tenant_id = uuid4()
    user = User.create(
        tenant_id=tenant_id,
        email="admin@rbactest.com",
        hashed_password=password_service.hash_password("AdminPass123!"),
        full_name="Admin User",
        role=UserRole.ADMIN,
    )
    
    user_repository = UserRepositoryImpl(session=db_session)
    created_user = await user_repository.create(user)
    await db_session.commit()
    
    return created_user


@pytest.fixture
async def developer_user(db_session: AsyncSession, password_service: PasswordService) -> User:
    """Create a developer user for testing."""
    tenant_id = uuid4()
    user = User.create(
        tenant_id=tenant_id,
        email="developer@rbactest.com",
        hashed_password=password_service.hash_password("DevPass123!"),
        full_name="Developer User",
        role=UserRole.DEVELOPER,
    )
    
    user_repository = UserRepositoryImpl(session=db_session)
    created_user = await user_repository.create(user)
    await db_session.commit()
    
    return created_user


@pytest.fixture
async def viewer_user(db_session: AsyncSession, password_service: PasswordService) -> User:
    """Create a viewer user for testing."""
    tenant_id = uuid4()
    user = User.create(
        tenant_id=tenant_id,
        email="viewer@rbactest.com",
        hashed_password=password_service.hash_password("ViewPass123!"),
        full_name="Viewer User",
        role=UserRole.VIEWER,
    )
    
    user_repository = UserRepositoryImpl(session=db_session)
    created_user = await user_repository.create(user)
    await db_session.commit()
    
    return created_user


def create_rbac_test_app():
    """
    Create a test FastAPI app with endpoints for each permission type.
    
    This app simulates the real API with protected endpoints requiring
    different permissions.
    """
    app = FastAPI()
    
    # Read permission endpoint
    @app.get("/api/read")
    async def read_endpoint(current_user: User = Depends(require_permission("read"))):
        return {
            "message": "Read access granted",
            "user_id": str(current_user.id),
            "role": current_user.role.value,
        }
    
    # Write permission endpoint
    @app.post("/api/write")
    async def write_endpoint(current_user: User = Depends(require_permission("write"))):
        return {
            "message": "Write access granted",
            "user_id": str(current_user.id),
            "role": current_user.role.value,
        }
    
    # Delete permission endpoint
    @app.delete("/api/delete")
    async def delete_endpoint(current_user: User = Depends(require_permission("delete"))):
        return {
            "message": "Delete access granted",
            "user_id": str(current_user.id),
            "role": current_user.role.value,
        }
    
    # Execute permission endpoint
    @app.post("/api/execute")
    async def execute_endpoint(current_user: User = Depends(require_permission("execute"))):
        return {
            "message": "Execute access granted",
            "user_id": str(current_user.id),
            "role": current_user.role.value,
        }
    
    # Manage users permission endpoint
    @app.post("/api/users/manage")
    async def manage_users_endpoint(current_user: User = Depends(require_permission("manage_users"))):
        return {
            "message": "Manage users access granted",
            "user_id": str(current_user.id),
            "role": current_user.role.value,
        }
    
    # Manage workflows permission endpoint
    @app.post("/api/workflows/manage")
    async def manage_workflows_endpoint(current_user: User = Depends(require_permission("manage_workflows"))):
        return {
            "message": "Manage workflows access granted",
            "user_id": str(current_user.id),
            "role": current_user.role.value,
        }
    
    return app


class TestAdminRolePermissions:
    """
    Test that Admin role has all permissions.
    
    Admin should be able to:
    - read, write, delete, execute
    - manage_users, manage_workflows, manage_executions, manage_documents
    - view_logs, manage_settings
    """
    
    @pytest.mark.asyncio
    async def test_admin_can_read(self, admin_user: User, jwt_service: JWTService):
        """Test that admin can read data."""
        token = jwt_service.create_access_token(
            user_id=admin_user.id,
            tenant_id=admin_user.tenant_id,
            role=admin_user.role.value,
        )
        
        app = create_rbac_test_app()
        client = TestClient(app)
        
        response = client.get(
            "/api/read",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Read access granted"
        assert data["role"] == "admin"
    
    @pytest.mark.asyncio
    async def test_admin_can_write(self, admin_user: User, jwt_service: JWTService):
        """Test that admin can write/create data."""
        token = jwt_service.create_access_token(
            user_id=admin_user.id,
            tenant_id=admin_user.tenant_id,
            role=admin_user.role.value,
        )
        
        app = create_rbac_test_app()
        client = TestClient(app)
        
        response = client.post(
            "/api/write",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Write access granted"
        assert data["role"] == "admin"
    
    @pytest.mark.asyncio
    async def test_admin_can_delete(self, admin_user: User, jwt_service: JWTService):
        """Test that admin can delete data."""
        token = jwt_service.create_access_token(
            user_id=admin_user.id,
            tenant_id=admin_user.tenant_id,
            role=admin_user.role.value,
        )
        
        app = create_rbac_test_app()
        client = TestClient(app)
        
        response = client.delete(
            "/api/delete",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Delete access granted"
        assert data["role"] == "admin"
    
    @pytest.mark.asyncio
    async def test_admin_can_execute(self, admin_user: User, jwt_service: JWTService):
        """Test that admin can execute workflows."""
        token = jwt_service.create_access_token(
            user_id=admin_user.id,
            tenant_id=admin_user.tenant_id,
            role=admin_user.role.value,
        )
        
        app = create_rbac_test_app()
        client = TestClient(app)
        
        response = client.post(
            "/api/execute",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Execute access granted"
        assert data["role"] == "admin"
    
    @pytest.mark.asyncio
    async def test_admin_can_manage_users(self, admin_user: User, jwt_service: JWTService):
        """Test that admin can manage users."""
        token = jwt_service.create_access_token(
            user_id=admin_user.id,
            tenant_id=admin_user.tenant_id,
            role=admin_user.role.value,
        )
        
        app = create_rbac_test_app()
        client = TestClient(app)
        
        response = client.post(
            "/api/users/manage",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Manage users access granted"
        assert data["role"] == "admin"
    
    @pytest.mark.asyncio
    async def test_admin_can_manage_workflows(self, admin_user: User, jwt_service: JWTService):
        """Test that admin can manage workflows."""
        token = jwt_service.create_access_token(
            user_id=admin_user.id,
            tenant_id=admin_user.tenant_id,
            role=admin_user.role.value,
        )
        
        app = create_rbac_test_app()
        client = TestClient(app)
        
        response = client.post(
            "/api/workflows/manage",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Manage workflows access granted"
        assert data["role"] == "admin"


class TestDeveloperRolePermissions:
    """
    Test that Developer role has limited permissions.
    
    Developer should be able to:
    - read, write, execute
    - manage_workflows, manage_executions, manage_documents
    - view_logs
    
    Developer should NOT be able to:
    - delete
    - manage_users
    - manage_settings
    """
    
    @pytest.mark.asyncio
    async def test_developer_can_read(self, developer_user: User, jwt_service: JWTService):
        """Test that developer can read data."""
        token = jwt_service.create_access_token(
            user_id=developer_user.id,
            tenant_id=developer_user.tenant_id,
            role=developer_user.role.value,
        )
        
        app = create_rbac_test_app()
        client = TestClient(app)
        
        response = client.get(
            "/api/read",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Read access granted"
        assert data["role"] == "developer"
    
    @pytest.mark.asyncio
    async def test_developer_can_write(self, developer_user: User, jwt_service: JWTService):
        """Test that developer can write/create data."""
        token = jwt_service.create_access_token(
            user_id=developer_user.id,
            tenant_id=developer_user.tenant_id,
            role=developer_user.role.value,
        )
        
        app = create_rbac_test_app()
        client = TestClient(app)
        
        response = client.post(
            "/api/write",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Write access granted"
        assert data["role"] == "developer"
    
    @pytest.mark.asyncio
    async def test_developer_can_execute(self, developer_user: User, jwt_service: JWTService):
        """Test that developer can execute workflows."""
        token = jwt_service.create_access_token(
            user_id=developer_user.id,
            tenant_id=developer_user.tenant_id,
            role=developer_user.role.value,
        )
        
        app = create_rbac_test_app()
        client = TestClient(app)
        
        response = client.post(
            "/api/execute",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Execute access granted"
        assert data["role"] == "developer"
    
    @pytest.mark.asyncio
    async def test_developer_can_manage_workflows(self, developer_user: User, jwt_service: JWTService):
        """Test that developer can manage workflows."""
        token = jwt_service.create_access_token(
            user_id=developer_user.id,
            tenant_id=developer_user.tenant_id,
            role=developer_user.role.value,
        )
        
        app = create_rbac_test_app()
        client = TestClient(app)
        
        response = client.post(
            "/api/workflows/manage",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Manage workflows access granted"
        assert data["role"] == "developer"
    
    @pytest.mark.asyncio
    async def test_developer_cannot_delete(self, developer_user: User, jwt_service: JWTService):
        """Test that developer CANNOT delete data."""
        token = jwt_service.create_access_token(
            user_id=developer_user.id,
            tenant_id=developer_user.tenant_id,
            role=developer_user.role.value,
        )
        
        app = create_rbac_test_app()
        client = TestClient(app)
        
        response = client.delete(
            "/api/delete",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        # Should return 403 Forbidden
        assert response.status_code == 403
        data = response.json()
        assert "insufficient permissions" in data["detail"].lower()
        assert "delete" in data["detail"].lower()
    
    @pytest.mark.asyncio
    async def test_developer_cannot_manage_users(self, developer_user: User, jwt_service: JWTService):
        """Test that developer CANNOT manage users."""
        token = jwt_service.create_access_token(
            user_id=developer_user.id,
            tenant_id=developer_user.tenant_id,
            role=developer_user.role.value,
        )
        
        app = create_rbac_test_app()
        client = TestClient(app)
        
        response = client.post(
            "/api/users/manage",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        # Should return 403 Forbidden
        assert response.status_code == 403
        data = response.json()
        assert "insufficient permissions" in data["detail"].lower()
        assert "manage_users" in data["detail"].lower()


class TestViewerRolePermissions:
    """
    Test that Viewer role has read-only permissions.
    
    Viewer should be able to:
    - read
    - view_logs
    
    Viewer should NOT be able to:
    - write, delete, execute
    - manage_users, manage_workflows, manage_executions, manage_documents
    - manage_settings
    """
    
    @pytest.mark.asyncio
    async def test_viewer_can_read(self, viewer_user: User, jwt_service: JWTService):
        """Test that viewer can read data."""
        token = jwt_service.create_access_token(
            user_id=viewer_user.id,
            tenant_id=viewer_user.tenant_id,
            role=viewer_user.role.value,
        )
        
        app = create_rbac_test_app()
        client = TestClient(app)
        
        response = client.get(
            "/api/read",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Read access granted"
        assert data["role"] == "viewer"
    
    @pytest.mark.asyncio
    async def test_viewer_cannot_write(self, viewer_user: User, jwt_service: JWTService):
        """Test that viewer CANNOT write/create data."""
        token = jwt_service.create_access_token(
            user_id=viewer_user.id,
            tenant_id=viewer_user.tenant_id,
            role=viewer_user.role.value,
        )
        
        app = create_rbac_test_app()
        client = TestClient(app)
        
        response = client.post(
            "/api/write",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        # Should return 403 Forbidden
        assert response.status_code == 403
        data = response.json()
        assert "insufficient permissions" in data["detail"].lower()
        assert "write" in data["detail"].lower()
    
    @pytest.mark.asyncio
    async def test_viewer_cannot_delete(self, viewer_user: User, jwt_service: JWTService):
        """Test that viewer CANNOT delete data."""
        token = jwt_service.create_access_token(
            user_id=viewer_user.id,
            tenant_id=viewer_user.tenant_id,
            role=viewer_user.role.value,
        )
        
        app = create_rbac_test_app()
        client = TestClient(app)
        
        response = client.delete(
            "/api/delete",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        # Should return 403 Forbidden
        assert response.status_code == 403
        data = response.json()
        assert "insufficient permissions" in data["detail"].lower()
        assert "delete" in data["detail"].lower()
    
    @pytest.mark.asyncio
    async def test_viewer_cannot_execute(self, viewer_user: User, jwt_service: JWTService):
        """Test that viewer CANNOT execute workflows."""
        token = jwt_service.create_access_token(
            user_id=viewer_user.id,
            tenant_id=viewer_user.tenant_id,
            role=viewer_user.role.value,
        )
        
        app = create_rbac_test_app()
        client = TestClient(app)
        
        response = client.post(
            "/api/execute",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        # Should return 403 Forbidden
        assert response.status_code == 403
        data = response.json()
        assert "insufficient permissions" in data["detail"].lower()
        assert "execute" in data["detail"].lower()
    
    @pytest.mark.asyncio
    async def test_viewer_cannot_manage_users(self, viewer_user: User, jwt_service: JWTService):
        """Test that viewer CANNOT manage users."""
        token = jwt_service.create_access_token(
            user_id=viewer_user.id,
            tenant_id=viewer_user.tenant_id,
            role=viewer_user.role.value,
        )
        
        app = create_rbac_test_app()
        client = TestClient(app)
        
        response = client.post(
            "/api/users/manage",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        # Should return 403 Forbidden
        assert response.status_code == 403
        data = response.json()
        assert "insufficient permissions" in data["detail"].lower()
        assert "manage_users" in data["detail"].lower()
    
    @pytest.mark.asyncio
    async def test_viewer_cannot_manage_workflows(self, viewer_user: User, jwt_service: JWTService):
        """Test that viewer CANNOT manage workflows."""
        token = jwt_service.create_access_token(
            user_id=viewer_user.id,
            tenant_id=viewer_user.tenant_id,
            role=viewer_user.role.value,
        )
        
        app = create_rbac_test_app()
        client = TestClient(app)
        
        response = client.post(
            "/api/workflows/manage",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        # Should return 403 Forbidden
        assert response.status_code == 403
        data = response.json()
        assert "insufficient permissions" in data["detail"].lower()
        assert "manage_workflows" in data["detail"].lower()


class TestRBACPermissionMatrix:
    """
    Comprehensive test validating the complete RBAC permission matrix.
    
    This test validates all permissions for all roles in a single test,
    providing a clear overview of the permission model.
    """
    
    @pytest.mark.asyncio
    async def test_complete_rbac_permission_matrix(
        self,
        admin_user: User,
        developer_user: User,
        viewer_user: User,
    ):
        """
        Test complete RBAC permission matrix for all roles.
        
        This test validates the entire permission model:
        
        Permission Matrix:
        | Permission         | Admin | Developer | Viewer |
        |--------------------|-------|-----------|--------|
        | read               | ✓     | ✓         | ✓      |
        | write              | ✓     | ✓         | ✗      |
        | delete             | ✓     | ✗         | ✗      |
        | execute            | ✓     | ✓         | ✗      |
        | manage_users       | ✓     | ✗         | ✗      |
        | manage_workflows   | ✓     | ✓         | ✗      |
        | manage_executions  | ✓     | ✓         | ✗      |
        | manage_documents   | ✓     | ✓         | ✗      |
        | view_logs          | ✓     | ✓         | ✓      |
        | manage_settings    | ✓     | ✗         | ✗      |
        """
        # Define permission matrix
        permission_matrix = {
            'read': {
                UserRole.ADMIN: True,
                UserRole.DEVELOPER: True,
                UserRole.VIEWER: True,
            },
            'write': {
                UserRole.ADMIN: True,
                UserRole.DEVELOPER: True,
                UserRole.VIEWER: False,
            },
            'delete': {
                UserRole.ADMIN: True,
                UserRole.DEVELOPER: False,
                UserRole.VIEWER: False,
            },
            'execute': {
                UserRole.ADMIN: True,
                UserRole.DEVELOPER: True,
                UserRole.VIEWER: False,
            },
            'manage_users': {
                UserRole.ADMIN: True,
                UserRole.DEVELOPER: False,
                UserRole.VIEWER: False,
            },
            'manage_workflows': {
                UserRole.ADMIN: True,
                UserRole.DEVELOPER: True,
                UserRole.VIEWER: False,
            },
            'manage_executions': {
                UserRole.ADMIN: True,
                UserRole.DEVELOPER: True,
                UserRole.VIEWER: False,
            },
            'manage_documents': {
                UserRole.ADMIN: True,
                UserRole.DEVELOPER: True,
                UserRole.VIEWER: False,
            },
            'view_logs': {
                UserRole.ADMIN: True,
                UserRole.DEVELOPER: True,
                UserRole.VIEWER: True,
            },
            'manage_settings': {
                UserRole.ADMIN: True,
                UserRole.DEVELOPER: False,
                UserRole.VIEWER: False,
            },
        }
        
        # Test all users against all permissions
        users = [
            (admin_user, "Admin"),
            (developer_user, "Developer"),
            (viewer_user, "Viewer"),
        ]
        
        for user, role_name in users:
            for permission, expected_access in permission_matrix.items():
                has_access = user.has_permission(permission)
                expected = expected_access[user.role]
                
                assert has_access == expected, (
                    f"{role_name} permission check failed for '{permission}': "
                    f"expected {expected}, got {has_access}"
                )
        
        print("\n✓ RBAC Permission Matrix Validation Complete")
        print("\nPermission Matrix:")
        print("| Permission         | Admin | Developer | Viewer |")
        print("|--------------------|-------|-----------|--------|")
        for permission in permission_matrix.keys():
            admin_check = "✓" if permission_matrix[permission][UserRole.ADMIN] else "✗"
            dev_check = "✓" if permission_matrix[permission][UserRole.DEVELOPER] else "✗"
            viewer_check = "✓" if permission_matrix[permission][UserRole.VIEWER] else "✗"
            print(f"| {permission:<18} | {admin_check:<5} | {dev_check:<9} | {viewer_check:<6} |")
