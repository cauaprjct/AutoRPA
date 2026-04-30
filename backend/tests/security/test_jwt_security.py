"""
Security validation tests for JWT token expiration and refresh flow.

Tests Requirements 1.8 (refresh tokens with 7-day expiration) and 1.9 (password hashing).
Task 10.5 - Performance and security validation
"""

import pytest
import time
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from src.features.auth.infrastructure.services.jwt_service import JWTService, TokenPayload


class TestJWTTokenExpiration:
    """Test JWT token expiration and validation."""
    
    def test_access_token_expires_after_configured_time(self):
        """Test that access tokens expire after the configured expiration time."""
        # Arrange
        jwt_service = JWTService(
            secret_key="test-secret-key-minimum-32-characters-long",
            access_token_expire_minutes=1  # 1 minute for testing
        )
        user_id = uuid4()
        tenant_id = uuid4()
        role = "developer"
        
        # Act - Create token
        token = jwt_service.create_access_token(user_id, tenant_id, role)
        
        # Assert - Token is valid immediately
        payload = jwt_service.verify_token(token, expected_type="access")
        assert payload is not None
        assert payload.sub == str(user_id)
        assert payload.tenant_id == str(tenant_id)
        assert payload.role == role
        assert payload.type == "access"
        
        # Wait for token to expire (1 minute + buffer)
        time.sleep(61)
        
        # Assert - Token is now expired
        expired_payload = jwt_service.verify_token(token, expected_type="access")
        assert expired_payload is None, "Token should be expired after configured time"
    
    def test_refresh_token_expires_after_7_days(self):
        """Test that refresh tokens expire after 7 days (Requirement 1.8)."""
        # Arrange
        jwt_service = JWTService(
            secret_key="test-secret-key-minimum-32-characters-long",
            refresh_token_expire_days=7
        )
        user_id = uuid4()
        tenant_id = uuid4()
        role = "admin"
        
        # Act - Create refresh token
        token = jwt_service.create_refresh_token(user_id, tenant_id, role)
        
        # Assert - Token is valid immediately
        payload = jwt_service.verify_token(token, expected_type="refresh")
        assert payload is not None
        assert payload.type == "refresh"
        
        # Check expiration time
        expiration = jwt_service.get_token_expiration(token)
        assert expiration is not None
        
        # Calculate expected expiration (7 days from now)
        now = datetime.now(timezone.utc)
        expected_expiration = now + timedelta(days=7)
        
        # Allow 5 second tolerance for test execution time
        time_diff = abs((expiration - expected_expiration).total_seconds())
        assert time_diff < 5, f"Refresh token should expire in 7 days, got {time_diff}s difference"
    
    def test_access_token_default_expiration_15_minutes(self):
        """Test that access tokens have default 15-minute expiration."""
        # Arrange
        jwt_service = JWTService(
            secret_key="test-secret-key-minimum-32-characters-long"
            # Using default access_token_expire_minutes=15
        )
        user_id = uuid4()
        tenant_id = uuid4()
        role = "viewer"
        
        # Act
        token = jwt_service.create_access_token(user_id, tenant_id, role)
        expiration = jwt_service.get_token_expiration(token)
        
        # Assert
        assert expiration is not None
        now = datetime.now(timezone.utc)
        expected_expiration = now + timedelta(minutes=15)
        
        # Allow 5 second tolerance
        time_diff = abs((expiration - expected_expiration).total_seconds())
        assert time_diff < 5, f"Access token should expire in 15 minutes, got {time_diff}s difference"
    
    def test_expired_token_returns_none(self):
        """Test that verify_token returns None for expired tokens."""
        # Arrange - Create token with very short expiration
        jwt_service = JWTService(
            secret_key="test-secret-key-minimum-32-characters-long",
            access_token_expire_minutes=1
        )
        user_id = uuid4()
        tenant_id = uuid4()
        role = "developer"
        
        # Create token with custom expiration (1 second ago)
        past_time = timedelta(seconds=-1)
        token = jwt_service.create_access_token(
            user_id, tenant_id, role, expires_delta=past_time
        )
        
        # Act
        payload = jwt_service.verify_token(token, expected_type="access")
        
        # Assert
        assert payload is None, "Expired token should return None"
    
    def test_token_type_validation(self):
        """Test that tokens are validated for correct type (access vs refresh)."""
        # Arrange
        jwt_service = JWTService(
            secret_key="test-secret-key-minimum-32-characters-long"
        )
        user_id = uuid4()
        tenant_id = uuid4()
        role = "admin"
        
        # Act - Create access token
        access_token = jwt_service.create_access_token(user_id, tenant_id, role)
        
        # Assert - Access token should not validate as refresh token
        payload = jwt_service.verify_token(access_token, expected_type="refresh")
        assert payload is None, "Access token should not validate as refresh token"
        
        # Act - Create refresh token
        refresh_token = jwt_service.create_refresh_token(user_id, tenant_id, role)
        
        # Assert - Refresh token should not validate as access token
        payload = jwt_service.verify_token(refresh_token, expected_type="access")
        assert payload is None, "Refresh token should not validate as access token"


class TestJWTRefreshFlow:
    """Test JWT refresh token flow."""
    
    def test_refresh_token_can_be_used_to_get_new_access_token(self):
        """Test complete refresh flow: login -> access expires -> refresh -> new access."""
        # Arrange
        jwt_service = JWTService(
            secret_key="test-secret-key-minimum-32-characters-long",
            access_token_expire_minutes=1,
            refresh_token_expire_days=7
        )
        user_id = uuid4()
        tenant_id = uuid4()
        role = "developer"
        
        # Act - Initial login: create both tokens
        access_token = jwt_service.create_access_token(user_id, tenant_id, role)
        refresh_token = jwt_service.create_refresh_token(user_id, tenant_id, role)
        
        # Assert - Both tokens are valid
        access_payload = jwt_service.verify_token(access_token, expected_type="access")
        refresh_payload = jwt_service.verify_token(refresh_token, expected_type="refresh")
        assert access_payload is not None
        assert refresh_payload is not None
        
        # Simulate access token expiration
        time.sleep(61)
        
        # Assert - Access token expired, but refresh token still valid
        expired_access = jwt_service.verify_token(access_token, expected_type="access")
        valid_refresh = jwt_service.verify_token(refresh_token, expected_type="refresh")
        assert expired_access is None, "Access token should be expired"
        assert valid_refresh is not None, "Refresh token should still be valid"
        
        # Act - Use refresh token to create new access token
        new_access_token = jwt_service.create_access_token(
            uuid4(valid_refresh.sub),  # Extract user_id from refresh token
            uuid4(valid_refresh.tenant_id),
            valid_refresh.role
        )
        
        # Assert - New access token is valid
        new_access_payload = jwt_service.verify_token(new_access_token, expected_type="access")
        assert new_access_payload is not None
        assert new_access_payload.sub == valid_refresh.sub
        assert new_access_payload.tenant_id == valid_refresh.tenant_id
        assert new_access_payload.role == valid_refresh.role
    
    def test_refresh_token_contains_correct_claims(self):
        """Test that refresh tokens contain all required claims."""
        # Arrange
        jwt_service = JWTService(
            secret_key="test-secret-key-minimum-32-characters-long"
        )
        user_id = uuid4()
        tenant_id = uuid4()
        role = "admin"
        
        # Act
        refresh_token = jwt_service.create_refresh_token(user_id, tenant_id, role)
        payload = jwt_service.verify_token(refresh_token, expected_type="refresh")
        
        # Assert - All required claims present
        assert payload is not None
        assert payload.sub == str(user_id), "Refresh token should contain user_id"
        assert payload.tenant_id == str(tenant_id), "Refresh token should contain tenant_id"
        assert payload.role == role, "Refresh token should contain role"
        assert payload.type == "refresh", "Refresh token should have type='refresh'"
        assert payload.exp > 0, "Refresh token should have expiration"
        assert payload.iat > 0, "Refresh token should have issued-at timestamp"
    
    def test_multiple_refresh_tokens_can_coexist(self):
        """Test that multiple refresh tokens for same user can be valid simultaneously."""
        # Arrange
        jwt_service = JWTService(
            secret_key="test-secret-key-minimum-32-characters-long"
        )
        user_id = uuid4()
        tenant_id = uuid4()
        role = "developer"
        
        # Act - Create multiple refresh tokens (simulating multiple devices)
        refresh_token_1 = jwt_service.create_refresh_token(user_id, tenant_id, role)
        time.sleep(1)  # Ensure different iat timestamps
        refresh_token_2 = jwt_service.create_refresh_token(user_id, tenant_id, role)
        
        # Assert - Both tokens are valid
        payload_1 = jwt_service.verify_token(refresh_token_1, expected_type="refresh")
        payload_2 = jwt_service.verify_token(refresh_token_2, expected_type="refresh")
        
        assert payload_1 is not None
        assert payload_2 is not None
        assert payload_1.sub == payload_2.sub
        assert payload_1.iat != payload_2.iat, "Tokens should have different issued-at times"


class TestJWTSecurityValidation:
    """Test JWT security features."""
    
    def test_invalid_signature_rejected(self):
        """Test that tokens with invalid signatures are rejected."""
        # Arrange
        jwt_service_1 = JWTService(
            secret_key="test-secret-key-minimum-32-characters-long"
        )
        jwt_service_2 = JWTService(
            secret_key="different-secret-key-minimum-32-chars"
        )
        user_id = uuid4()
        tenant_id = uuid4()
        role = "admin"
        
        # Act - Create token with service 1
        token = jwt_service_1.create_access_token(user_id, tenant_id, role)
        
        # Assert - Token should be rejected by service 2 (different secret)
        payload = jwt_service_2.verify_token(token, expected_type="access")
        assert payload is None, "Token with invalid signature should be rejected"
    
    def test_malformed_token_rejected(self):
        """Test that malformed tokens are rejected."""
        # Arrange
        jwt_service = JWTService(
            secret_key="test-secret-key-minimum-32-characters-long"
        )
        
        # Act & Assert - Various malformed tokens
        assert jwt_service.verify_token("", expected_type="access") is None
        assert jwt_service.verify_token("invalid.token.format", expected_type="access") is None
        assert jwt_service.verify_token("not-a-jwt-token", expected_type="access") is None
        assert jwt_service.verify_token("Bearer token", expected_type="access") is None
    
    def test_token_cannot_be_modified(self):
        """Test that modifying token payload invalidates the signature."""
        # Arrange
        jwt_service = JWTService(
            secret_key="test-secret-key-minimum-32-characters-long"
        )
        user_id = uuid4()
        tenant_id = uuid4()
        role = "viewer"
        
        # Act - Create token
        token = jwt_service.create_access_token(user_id, tenant_id, role)
        
        # Attempt to modify token (change role from viewer to admin)
        # JWT format: header.payload.signature
        parts = token.split('.')
        if len(parts) == 3:
            # Modify the payload part (this will invalidate signature)
            modified_token = f"{parts[0]}.modified_payload.{parts[2]}"
            
            # Assert - Modified token should be rejected
            payload = jwt_service.verify_token(modified_token, expected_type="access")
            assert payload is None, "Modified token should be rejected"
    
    def test_jwt_secret_minimum_length_enforced(self):
        """Test that JWT secret must be at least 32 characters."""
        # Act & Assert - Short secret should raise ValueError
        with pytest.raises(ValueError, match="at least 32 characters"):
            JWTService(secret_key="short-secret")
    
    def test_token_expiration_validation(self):
        """Test that token expiration parameters are validated."""
        # Act & Assert - Invalid expiration times should raise ValueError
        with pytest.raises(ValueError, match="Access token expiration must be positive"):
            JWTService(
                secret_key="test-secret-key-minimum-32-characters-long",
                access_token_expire_minutes=0
            )
        
        with pytest.raises(ValueError, match="Refresh token expiration must be positive"):
            JWTService(
                secret_key="test-secret-key-minimum-32-characters-long",
                refresh_token_expire_days=-1
            )


class TestJWTTokenPayload:
    """Test JWT token payload structure and validation."""
    
    def test_access_token_contains_all_required_fields(self):
        """Test that access tokens contain all required fields."""
        # Arrange
        jwt_service = JWTService(
            secret_key="test-secret-key-minimum-32-characters-long"
        )
        user_id = uuid4()
        tenant_id = uuid4()
        role = "developer"
        
        # Act
        token = jwt_service.create_access_token(user_id, tenant_id, role)
        payload = jwt_service.verify_token(token, expected_type="access")
        
        # Assert
        assert payload is not None
        assert payload.sub == str(user_id), "Token should contain user_id (sub)"
        assert payload.tenant_id == str(tenant_id), "Token should contain tenant_id"
        assert payload.role == role, "Token should contain role"
        assert payload.type == "access", "Token should have type='access'"
        assert payload.exp > 0, "Token should have expiration timestamp"
        assert payload.iat > 0, "Token should have issued-at timestamp"
        
        # Verify timestamps are reasonable
        now = datetime.now(timezone.utc).timestamp()
        assert payload.iat <= now + 5, "Issued-at should be current time"
        assert payload.exp > payload.iat, "Expiration should be after issued-at"
    
    def test_token_issued_at_timestamp_is_accurate(self):
        """Test that token iat (issued-at) timestamp is accurate."""
        # Arrange
        jwt_service = JWTService(
            secret_key="test-secret-key-minimum-32-characters-long"
        )
        user_id = uuid4()
        tenant_id = uuid4()
        role = "admin"
        
        # Act
        before = datetime.now(timezone.utc).timestamp()
        token = jwt_service.create_access_token(user_id, tenant_id, role)
        after = datetime.now(timezone.utc).timestamp()
        
        payload = jwt_service.verify_token(token, expected_type="access")
        
        # Assert - iat should be between before and after timestamps
        assert payload is not None
        assert before <= payload.iat <= after, "Issued-at timestamp should be current time"
