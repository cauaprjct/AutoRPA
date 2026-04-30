"""
Password hashing service using bcrypt.

This module provides secure password hashing and verification using bcrypt
with a configurable salt factor (default: 12 rounds).
"""

import bcrypt
from typing import Optional


class PasswordService:
    """Service for password hashing and verification using bcrypt."""
    
    def __init__(self, salt_rounds: int = 12):
        """
        Initialize password service with bcrypt.
        
        Args:
            salt_rounds: Number of bcrypt rounds (default: 12, minimum: 12)
        
        Raises:
            ValueError: If salt_rounds is less than 12
        """
        if salt_rounds < 12:
            raise ValueError("Salt rounds must be at least 12 for security")
        
        self._salt_rounds = salt_rounds
    
    def hash_password(self, plain_password: str) -> str:
        """
        Hash a plain text password using bcrypt.
        
        Args:
            plain_password: The plain text password to hash
        
        Returns:
            The hashed password string
        
        Raises:
            ValueError: If plain_password is empty or too long
        """
        if not plain_password:
            raise ValueError("Password cannot be empty")
        
        # Encode password to bytes for bcrypt (max 72 bytes)
        password_bytes = plain_password.encode('utf-8')
        if len(password_bytes) > 72:
            raise ValueError("Password cannot be longer than 72 bytes")
        
        # Generate salt and hash password
        salt = bcrypt.gensalt(rounds=self._salt_rounds)
        hashed = bcrypt.hashpw(password_bytes, salt)
        
        # Return as string
        return hashed.decode('utf-8')
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """
        Verify a plain text password against a hashed password.
        
        Args:
            plain_password: The plain text password to verify
            hashed_password: The hashed password to compare against
        
        Returns:
            True if the password matches, False otherwise
        """
        if not plain_password or not hashed_password:
            return False
        
        try:
            # Encode password and hash to bytes
            password_bytes = plain_password.encode('utf-8')
            hashed_bytes = hashed_password.encode('utf-8')
            
            # Verify password
            return bcrypt.checkpw(password_bytes, hashed_bytes)
        except Exception:
            # Invalid hash format or other verification errors
            return False
    
    def needs_rehash(self, hashed_password: str) -> bool:
        """
        Check if a hashed password needs to be rehashed.
        
        This checks if the hash was created with different parameters
        than the current configuration.
        
        Args:
            hashed_password: The hashed password to check
        
        Returns:
            True if the password needs rehashing, False otherwise
        """
        try:
            # Extract the cost factor from the hash
            # Bcrypt hash format: $2b$rounds$salt+hash
            parts = hashed_password.split('$')
            if len(parts) < 4:
                return True
            
            current_rounds = int(parts[2])
            return current_rounds != self._salt_rounds
        except Exception:
            return True


# Singleton instance with default configuration
_default_password_service: Optional[PasswordService] = None


def get_password_service(salt_rounds: int = 12) -> PasswordService:
    """
    Get or create the default password service instance.
    
    Args:
        salt_rounds: Number of bcrypt rounds (default: 12)
    
    Returns:
        PasswordService instance
    """
    global _default_password_service
    
    if _default_password_service is None:
        _default_password_service = PasswordService(salt_rounds=salt_rounds)
    
    return _default_password_service
