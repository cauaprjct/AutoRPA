"""
Tests for tenant context middleware.

Requirements: 1.7
"""

import pytest
from uuid import uuid4, UUID
from fastapi import FastAPI, Request, Depends, HTTPException
from fastapi.testclient import TestClient
from starlette.responses import JSONResponse

from src.presentation.middleware.tenant_middleware import (
    TenantContextMiddleware,
    get_tenant_id_from_request,
    require_tenant_context,
    TenantAwareSession,
    create_tenant_filter,
)
from src.features.auth.infrastructure.services.jwt_service import JWTService
from src.features.auth.domain.value_objects.user_role import UserRole


@pytest.fixture
def jwt_service():
    """Create JWT service for testing."""
    return JWTService(
        secret_key="test_secret_key_minimum_32_characters_long_for_security",
        algorithm="HS256",
        access_token_expire_minutes=15,
        refresh_token_expire_days=7,
    )


@pytest.fixture
def app_with_middleware(jwt_service):
    """Create FastAPI app with tenant middleware for testing."""
    app = FastAPI()
    
    # Add tenant context middleware
    app.add_middleware(TenantContextMiddleware, jwt_service=jwt_service)
    
    # Test endpoint that returns tenant_id from request state
    @app.get("/test/tenant-id")
    async def get_tenant_id(request: Request):
        tenant_id = get_tenant_id_from_request(request)
        return {"tenant_id": str(tenant_id) if tenant_id else None}
    
    # Test endpoint that requires tenant context
    @app.get("/test/protected")
    async def protected_endpoint(tenant_id: UUID = Depends(require_tenant_context)):
        return {"tenant_id": str(tenant_id)}
    
    # Test endpoint without authentication
    @app.get("/test/public")
    async def public_endpoint(request: Request):
        tenant_id = get_tenant_id_from_request(request)
        return {"tenant_id": str(tenant_id) if tenant_id else None, "public": True}
    
    return app


@pytest.fixture
def client(app_with_middleware):
    """Create test client."""
    return TestClient(app_with_middleware)


@pytest.fixture
def valid_token(jwt_service):
    """Create a valid JWT token with tenant_id."""
    user_id = uuid4()
    tenant_id = uuid4()
    return jwt_service.create_access_token(
        user_id=user_id,
        tenant_id=tenant_id,
        role=UserRole.DEVELOPER.value,
    ), tenant_id


class TestTenantContextMiddleware:
    """Test suite for TenantContextMiddleware."""
    
    def test_middleware_extracts_tenant_id_from_valid_token(self, client, valid_token):
        """Test that middleware extracts tenant_id from valid JWT token."""
        token, expected_tenant_id = valid_token
        
        response = client.get(
            "/test/tenant-id",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["tenant_id"] == str(expected_tenant_id)
    
    def test_middleware_handles_missing_authorization_header(self, client):
        """Test that middleware handles requests without Authorization header."""
        response = client.get("/test/tenant-id")
        
        assert response.status_code == 200
        data = response.json()
        assert data["tenant_id"] is None
    
    def test_middleware_handles_invalid_token_format(self, client):
        """Test that middleware handles invalid token format gracefully."""
        response = client.get(
            "/test/tenant-id",
            headers={"Authorization": "Bearer invalid_token"}
        )
        
        assert response.status_code == 200
        data = response.json()
        # Invalid token should result in None tenant_id
        assert data["tenant_id"] is None
    
    def test_middleware_handles_token_without_bearer_prefix(self, client, valid_token):
        """Test that middleware ignores tokens without 'Bearer ' prefix."""
        token, _ = valid_token
        
        response = client.get(
            "/test/tenant-id",
            headers={"Authorization": token}  # Missing "Bearer " prefix
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["tenant_id"] is None
    
    def test_middleware_handles_malformed_tenant_id(self, client, jwt_service):
        """Test that middleware handles tokens with malformed tenant_id."""
        # Create a token with invalid tenant_id format
        user_id = uuid4()
        
        # Manually create token with invalid tenant_id
        import jwt as jose_jwt
        from datetime import datetime, timedelta, timezone
        
        payload = {
            "sub": str(user_id),
            "tenant_id": "not-a-valid-uuid",  # Invalid UUID format
            "role": "developer",
            "exp": int((datetime.now(timezone.utc) + timedelta(minutes=15)).timestamp()),
            "iat": int(datetime.now(timezone.utc).timestamp()),
            "type": "access"
        }
        
        token = jose_jwt.encode(
            payload,
            "test_secret_key_minimum_32_characters_long_for_security",
            algorithm="HS256"
        )
        
        response = client.get(
            "/test/tenant-id",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        # Malformed tenant_id should result in None
        assert data["tenant_id"] is None
    
    def test_public_endpoint_works_without_token(self, client):
        """Test that public endpoints work without authentication."""
        response = client.get("/test/public")
        
        assert response.status_code == 200
        data = response.json()
        assert data["tenant_id"] is None
        assert data["public"] is True
    
    def test_public_endpoint_works_with_token(self, client, valid_token):
        """Test that public endpoints work with authentication."""
        token, expected_tenant_id = valid_token
        
        response = client.get(
            "/test/public",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["tenant_id"] == str(expected_tenant_id)
        assert data["public"] is True


class TestRequireTenantContext:
    """Test suite for require_tenant_context dependency."""
    
    def test_require_tenant_context_with_valid_token(self, client, valid_token):
        """Test that require_tenant_context allows access with valid token."""
        token, expected_tenant_id = valid_token
        
        response = client.get(
            "/test/protected",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["tenant_id"] == str(expected_tenant_id)
    
    def test_require_tenant_context_without_token(self, client):
        """Test that require_tenant_context blocks access without token."""
        response = client.get("/test/protected")
        
        assert response.status_code == 401
        data = response.json()
        assert "Tenant context not available" in data["detail"]
    
    def test_require_tenant_context_with_invalid_token(self, client):
        """Test that require_tenant_context blocks access with invalid token."""
        response = client.get(
            "/test/protected",
            headers={"Authorization": "Bearer invalid_token"}
        )
        
        assert response.status_code == 401
        data = response.json()
        assert "Tenant context not available" in data["detail"]


class TestTenantAwareSession:
    """Test suite for TenantAwareSession wrapper."""
    
    def test_tenant_aware_session_stores_tenant_id(self):
        """Test that TenantAwareSession stores tenant_id correctly."""
        tenant_id = uuid4()
        mock_session = object()  # Mock session
        
        tenant_session = TenantAwareSession(mock_session, tenant_id)
        
        assert tenant_session.tenant_id == tenant_id
        assert tenant_session.session is mock_session
    
    def test_tenant_aware_session_delegates_to_underlying_session(self):
        """Test that TenantAwareSession delegates attribute access to session."""
        tenant_id = uuid4()
        
        # Create a mock session with a custom attribute
        class MockSession:
            def __init__(self):
                self.custom_attr = "test_value"
            
            async def execute(self, stmt):
                return "executed"
        
        mock_session = MockSession()
        tenant_session = TenantAwareSession(mock_session, tenant_id)
        
        # Test attribute delegation
        assert tenant_session.custom_attr == "test_value"


class TestCreateTenantFilter:
    """Test suite for create_tenant_filter utility."""
    
    def test_create_tenant_filter_with_valid_model(self):
        """Test that create_tenant_filter creates correct filter expression."""
        tenant_id = uuid4()
        
        # Create a mock model class with tenant_id attribute
        class MockModel:
            tenant_id = None
        
        filter_expr = create_tenant_filter(MockModel, tenant_id)
        
        # Verify filter expression is created (basic check)
        assert filter_expr is not None
    
    def test_create_tenant_filter_raises_error_for_model_without_tenant_id(self):
        """Test that create_tenant_filter raises error for models without tenant_id."""
        tenant_id = uuid4()
        
        # Create a mock model class WITHOUT tenant_id attribute
        class MockModelWithoutTenantId:
            id = None
        
        with pytest.raises(AttributeError) as exc_info:
            create_tenant_filter(MockModelWithoutTenantId, tenant_id)
        
        assert "does not have a tenant_id column" in str(exc_info.value)


class TestGetTenantIdFromRequest:
    """Test suite for get_tenant_id_from_request utility."""
    
    def test_get_tenant_id_from_request_with_tenant_id(self, client, valid_token):
        """Test extracting tenant_id from request with valid token."""
        token, expected_tenant_id = valid_token
        
        response = client.get(
            "/test/tenant-id",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["tenant_id"] == str(expected_tenant_id)
    
    def test_get_tenant_id_from_request_without_tenant_id(self, client):
        """Test extracting tenant_id from request without token."""
        response = client.get("/test/tenant-id")
        
        assert response.status_code == 200
        data = response.json()
        assert data["tenant_id"] is None


class TestMiddlewareIntegration:
    """Integration tests for tenant middleware with full request lifecycle."""
    
    def test_middleware_processes_multiple_requests_independently(self, client, jwt_service):
        """Test that middleware handles multiple requests with different tenants."""
        # Create tokens for two different tenants
        user_id_1 = uuid4()
        tenant_id_1 = uuid4()
        token_1 = jwt_service.create_access_token(
            user_id=user_id_1,
            tenant_id=tenant_id_1,
            role=UserRole.ADMIN.value,
        )
        
        user_id_2 = uuid4()
        tenant_id_2 = uuid4()
        token_2 = jwt_service.create_access_token(
            user_id=user_id_2,
            tenant_id=tenant_id_2,
            role=UserRole.DEVELOPER.value,
        )
        
        # Make request with first tenant
        response_1 = client.get(
            "/test/tenant-id",
            headers={"Authorization": f"Bearer {token_1}"}
        )
        
        # Make request with second tenant
        response_2 = client.get(
            "/test/tenant-id",
            headers={"Authorization": f"Bearer {token_2}"}
        )
        
        # Verify each request has correct tenant_id
        assert response_1.status_code == 200
        assert response_1.json()["tenant_id"] == str(tenant_id_1)
        
        assert response_2.status_code == 200
        assert response_2.json()["tenant_id"] == str(tenant_id_2)
    
    def test_middleware_does_not_interfere_with_public_endpoints(self, client):
        """Test that middleware doesn't break public endpoints."""
        response = client.get("/test/public")
        
        assert response.status_code == 200
        data = response.json()
        assert data["public"] is True
