"""
JWT token service for authentication.

This module provides JWT token generation and validation for access and refresh tokens.
"""

from datetime import datetime, timedelta, timezone
from typing import Dict, Any, Optional
from uuid import UUID

from jose import JWTError, jwt
from pydantic import BaseModel, ValidationError


class TokenPayload(BaseModel):
    """JWT token payload structure."""
    sub: str  # Subject (user_id)
    tenant_id: str
    role: str
    exp: int  # Expiration timestamp
    iat: int  # Issued at timestamp
    type: str  # Token type: 'access' or 'refresh'


class JWTService:
    """Service for JWT token generation and validation."""
    
    def __init__(
        self,
        secret_key: str,
        algorithm: str = "HS256",
        access_token_expire_minutes: int = 15,
        refresh_token_expire_days: int = 7
    ):
        """
        Initialize JWT service.
        
        Args:
            secret_key: Secret key for signing tokens (minimum 32 characters)
            algorithm: JWT algorithm (default: HS256)
            access_token_expire_minutes: Access token expiration in minutes (default: 15)
            refresh_token_expire_days: Refresh token expiration in days (default: 7)
        
        Raises:
            ValueError: If secret_key is too short or invalid parameters
        """
        if len(secret_key) < 32:
            raise ValueError("JWT secret key must be at least 32 characters long")
        
        if access_token_expire_minutes <= 0:
            raise ValueError("Access token expiration must be positive")
        
        if refresh_token_expire_days <= 0:
            raise ValueError("Refresh token expiration must be positive")
        
        self._secret_key = secret_key
        self._algorithm = algorithm
        self._access_token_expire_minutes = access_token_expire_minutes
        self._refresh_token_expire_days = refresh_token_expire_days
    
    def create_access_token(
        self,
        user_id: UUID,
        tenant_id: UUID,
        role: str,
        expires_delta: Optional[timedelta] = None
    ) -> str:
        """
        Create a JWT access token.
        
        Args:
            user_id: User UUID
            tenant_id: Tenant UUID
            role: User role (admin, developer, viewer)
            expires_delta: Optional custom expiration delta
        
        Returns:
            Encoded JWT access token string
        """
        now = datetime.now(timezone.utc)
        
        if expires_delta:
            expire = now + expires_delta
        else:
            expire = now + timedelta(minutes=self._access_token_expire_minutes)
        
        payload = {
            "sub": str(user_id),
            "tenant_id": str(tenant_id),
            "role": role,
            "exp": int(expire.timestamp()),
            "iat": int(now.timestamp()),
            "type": "access"
        }
        
        return jwt.encode(payload, self._secret_key, algorithm=self._algorithm)
    
    def create_refresh_token(
        self,
        user_id: UUID,
        tenant_id: UUID,
        role: str,
        expires_delta: Optional[timedelta] = None
    ) -> str:
        """
        Create a JWT refresh token.
        
        Args:
            user_id: User UUID
            tenant_id: Tenant UUID
            role: User role (admin, developer, viewer)
            expires_delta: Optional custom expiration delta
        
        Returns:
            Encoded JWT refresh token string
        """
        now = datetime.now(timezone.utc)
        
        if expires_delta:
            expire = now + expires_delta
        else:
            expire = now + timedelta(days=self._refresh_token_expire_days)
        
        payload = {
            "sub": str(user_id),
            "tenant_id": str(tenant_id),
            "role": role,
            "exp": int(expire.timestamp()),
            "iat": int(now.timestamp()),
            "type": "refresh"
        }
        
        return jwt.encode(payload, self._secret_key, algorithm=self._algorithm)
    
    def verify_token(self, token: str, expected_type: str = "access") -> Optional[TokenPayload]:
        """
        Verify and decode a JWT token.
        
        Args:
            token: JWT token string to verify
            expected_type: Expected token type ('access' or 'refresh')
        
        Returns:
            TokenPayload if valid, None if invalid or expired
        """
        try:
            payload = jwt.decode(
                token,
                self._secret_key,
                algorithms=[self._algorithm]
            )
            
            # Validate token type
            token_type = payload.get("type")
            if token_type != expected_type:
                return None
            
            # Parse and validate payload structure
            token_data = TokenPayload(**payload)
            
            return token_data
            
        except JWTError:
            # Invalid signature, expired token, or malformed token
            return None
        except ValidationError:
            # Invalid payload structure
            return None
        except Exception:
            # Any other unexpected errors
            return None
    
    def decode_token_unsafe(self, token: str) -> Optional[Dict[str, Any]]:
        """
        Decode a JWT token without verification (for debugging only).
        
        WARNING: This method does not verify the token signature or expiration.
        Use only for debugging or inspection purposes.
        
        Args:
            token: JWT token string to decode
        
        Returns:
            Decoded payload dictionary if decodable, None otherwise
        """
        try:
            return jwt.decode(
                token,
                self._secret_key,
                algorithms=[self._algorithm],
                options={"verify_signature": False, "verify_exp": False}
            )
        except Exception:
            return None
    
    def get_token_expiration(self, token: str) -> Optional[datetime]:
        """
        Get the expiration datetime of a token without full verification.
        
        Args:
            token: JWT token string
        
        Returns:
            Expiration datetime if decodable, None otherwise
        """
        payload = self.decode_token_unsafe(token)
        if payload and "exp" in payload:
            try:
                return datetime.fromtimestamp(payload["exp"], tz=timezone.utc)
            except Exception:
                return None
        return None
    
    def is_token_expired(self, token: str) -> bool:
        """
        Check if a token is expired without full verification.
        
        Args:
            token: JWT token string
        
        Returns:
            True if expired, False if not expired or cannot determine
        """
        expiration = self.get_token_expiration(token)
        if expiration:
            return datetime.now(timezone.utc) >= expiration
        return True


# Singleton instance
_default_jwt_service: Optional[JWTService] = None


def get_jwt_service(
    secret_key: str,
    algorithm: str = "HS256",
    access_token_expire_minutes: int = 15,
    refresh_token_expire_days: int = 7
) -> JWTService:
    """
    Get or create the default JWT service instance.
    
    Args:
        secret_key: Secret key for signing tokens
        algorithm: JWT algorithm (default: HS256)
        access_token_expire_minutes: Access token expiration in minutes (default: 15)
        refresh_token_expire_days: Refresh token expiration in days (default: 7)
    
    Returns:
        JWTService instance
    """
    global _default_jwt_service
    
    if _default_jwt_service is None:
        _default_jwt_service = JWTService(
            secret_key=secret_key,
            algorithm=algorithm,
            access_token_expire_minutes=access_token_expire_minutes,
            refresh_token_expire_days=refresh_token_expire_days
        )
    
    return _default_jwt_service
