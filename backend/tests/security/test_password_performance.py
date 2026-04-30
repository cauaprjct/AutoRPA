"""
Performance validation tests for password hashing.

Tests Requirement 1.9 (password hashing with bcrypt, salt factor 12, <500ms performance).
Task 10.5 - Performance and security validation
"""

import pytest
import time
from statistics import mean, stdev

from src.features.auth.infrastructure.services.password_service import PasswordService


class TestPasswordHashingPerformance:
    """Test password hashing performance requirements."""
    
    def test_password_hashing_completes_under_500ms(self):
        """
        Test that password hashing completes in under 500ms (Requirement 1.9).
        
        This is a critical security performance requirement to ensure:
        - User registration doesn't timeout
        - Login attempts are reasonably fast
        - System remains responsive under load
        """
        # Arrange
        password_service = PasswordService(salt_rounds=12)
        test_password = "SecurePassword123!@#"
        
        # Act - Measure hashing time
        start_time = time.time()
        hashed_password = password_service.hash_password(test_password)
        end_time = time.time()
        
        duration_ms = (end_time - start_time) * 1000
        
        # Assert
        assert hashed_password is not None
        assert duration_ms < 500, (
            f"Password hashing took {duration_ms:.2f}ms, "
            f"which exceeds the 500ms requirement"
        )
        
        print(f"✓ Password hashing completed in {duration_ms:.2f}ms (requirement: <500ms)")
    
    def test_password_verification_completes_under_500ms(self):
        """Test that password verification completes in under 500ms."""
        # Arrange
        password_service = PasswordService(salt_rounds=12)
        test_password = "SecurePassword123!@#"
        hashed_password = password_service.hash_password(test_password)
        
        # Act - Measure verification time
        start_time = time.time()
        is_valid = password_service.verify_password(test_password, hashed_password)
        end_time = time.time()
        
        duration_ms = (end_time - start_time) * 1000
        
        # Assert
        assert is_valid is True
        assert duration_ms < 500, (
            f"Password verification took {duration_ms:.2f}ms, "
            f"which exceeds the 500ms requirement"
        )
        
        print(f"✓ Password verification completed in {duration_ms:.2f}ms (requirement: <500ms)")
    
    def test_password_hashing_average_performance(self):
        """
        Test average password hashing performance over multiple iterations.
        
        This test ensures consistent performance, not just a single lucky run.
        """
        # Arrange
        password_service = PasswordService(salt_rounds=12)
        test_passwords = [
            "Password1!",
            "SecurePass123@",
            "MyP@ssw0rd",
            "Test1234!@#$",
            "ComplexPassword!2024"
        ]
        durations = []
        
        # Act - Hash multiple passwords and measure time
        for password in test_passwords:
            start_time = time.time()
            password_service.hash_password(password)
            end_time = time.time()
            
            duration_ms = (end_time - start_time) * 1000
            durations.append(duration_ms)
        
        # Calculate statistics
        avg_duration = mean(durations)
        max_duration = max(durations)
        min_duration = min(durations)
        std_duration = stdev(durations) if len(durations) > 1 else 0
        
        # Assert
        assert avg_duration < 500, (
            f"Average password hashing time {avg_duration:.2f}ms exceeds 500ms requirement"
        )
        assert max_duration < 500, (
            f"Maximum password hashing time {max_duration:.2f}ms exceeds 500ms requirement"
        )
        
        print(f"✓ Password hashing performance statistics:")
        print(f"  - Average: {avg_duration:.2f}ms")
        print(f"  - Min: {min_duration:.2f}ms")
        print(f"  - Max: {max_duration:.2f}ms")
        print(f"  - Std Dev: {std_duration:.2f}ms")
    
    def test_bcrypt_salt_rounds_12_enforced(self):
        """Test that bcrypt salt rounds minimum of 12 is enforced (Requirement 1.9)."""
        # Act & Assert - Salt rounds less than 12 should raise ValueError
        with pytest.raises(ValueError, match="Salt rounds must be at least 12"):
            PasswordService(salt_rounds=10)
        
        with pytest.raises(ValueError, match="Salt rounds must be at least 12"):
            PasswordService(salt_rounds=8)
        
        # Valid salt rounds should work
        password_service = PasswordService(salt_rounds=12)
        assert password_service is not None
        
        password_service = PasswordService(salt_rounds=14)
        assert password_service is not None
    
    def test_password_hashing_with_different_salt_rounds(self):
        """
        Test password hashing performance with different salt rounds.
        
        This test documents the performance impact of different salt factors.
        Note: Higher salt rounds = more secure but slower.
        """
        test_password = "TestPassword123!"
        salt_rounds_to_test = [12, 13, 14]
        
        results = {}
        
        for rounds in salt_rounds_to_test:
            password_service = PasswordService(salt_rounds=rounds)
            
            start_time = time.time()
            password_service.hash_password(test_password)
            end_time = time.time()
            
            duration_ms = (end_time - start_time) * 1000
            results[rounds] = duration_ms
        
        # Print results for documentation
        print(f"\n✓ Password hashing performance by salt rounds:")
        for rounds, duration in results.items():
            print(f"  - {rounds} rounds: {duration:.2f}ms")
        
        # Assert - 12 rounds (minimum) should be under 500ms
        assert results[12] < 500, (
            f"Minimum salt rounds (12) took {results[12]:.2f}ms, exceeds 500ms"
        )


class TestPasswordHashingSecurity:
    """Test password hashing security features."""
    
    def test_same_password_produces_different_hashes(self):
        """Test that hashing the same password twice produces different hashes (salt)."""
        # Arrange
        password_service = PasswordService(salt_rounds=12)
        test_password = "SamePassword123!"
        
        # Act
        hash1 = password_service.hash_password(test_password)
        hash2 = password_service.hash_password(test_password)
        
        # Assert
        assert hash1 != hash2, "Same password should produce different hashes (unique salt)"
        
        # Both hashes should verify correctly
        assert password_service.verify_password(test_password, hash1)
        assert password_service.verify_password(test_password, hash2)
    
    def test_password_hash_format_is_bcrypt(self):
        """Test that password hashes follow bcrypt format."""
        # Arrange
        password_service = PasswordService(salt_rounds=12)
        test_password = "TestPassword123!"
        
        # Act
        hashed = password_service.hash_password(test_password)
        
        # Assert - Bcrypt hash format: $2b$rounds$salt+hash
        assert hashed.startswith("$2b$"), "Hash should use bcrypt $2b$ format"
        assert "$12$" in hashed, "Hash should contain salt rounds (12)"
        assert len(hashed) == 60, "Bcrypt hash should be 60 characters"
    
    def test_incorrect_password_rejected(self):
        """Test that incorrect passwords are rejected."""
        # Arrange
        password_service = PasswordService(salt_rounds=12)
        correct_password = "CorrectPassword123!"
        wrong_password = "WrongPassword456!"
        
        hashed = password_service.hash_password(correct_password)
        
        # Act & Assert
        assert password_service.verify_password(correct_password, hashed) is True
        assert password_service.verify_password(wrong_password, hashed) is False
    
    def test_empty_password_rejected(self):
        """Test that empty passwords are rejected."""
        # Arrange
        password_service = PasswordService(salt_rounds=12)
        
        # Act & Assert
        with pytest.raises(ValueError, match="Password cannot be empty"):
            password_service.hash_password("")
        
        # Verification with empty password should return False
        assert password_service.verify_password("", "some_hash") is False
    
    def test_password_max_length_72_bytes(self):
        """Test that passwords longer than 72 bytes are rejected (bcrypt limitation)."""
        # Arrange
        password_service = PasswordService(salt_rounds=12)
        
        # Create password longer than 72 bytes
        long_password = "a" * 73
        
        # Act & Assert
        with pytest.raises(ValueError, match="Password cannot be longer than 72 bytes"):
            password_service.hash_password(long_password)
    
    def test_password_verification_with_invalid_hash(self):
        """Test that verification with invalid hash returns False."""
        # Arrange
        password_service = PasswordService(salt_rounds=12)
        test_password = "TestPassword123!"
        
        # Act & Assert - Various invalid hashes
        assert password_service.verify_password(test_password, "") is False
        assert password_service.verify_password(test_password, "invalid_hash") is False
        assert password_service.verify_password(test_password, "$2b$12$invalid") is False


class TestPasswordHashingEdgeCases:
    """Test edge cases for password hashing."""
    
    def test_password_with_special_characters(self):
        """Test hashing passwords with special characters."""
        # Arrange
        password_service = PasswordService(salt_rounds=12)
        special_passwords = [
            "P@ssw0rd!",
            "Test#123$%^",
            "Пароль123",  # Cyrillic
            "密码123",  # Chinese
            "🔒Password123",  # Emoji
        ]
        
        # Act & Assert
        for password in special_passwords:
            start_time = time.time()
            hashed = password_service.hash_password(password)
            duration_ms = (end_time := time.time() - start_time) * 1000
            
            assert hashed is not None
            assert password_service.verify_password(password, hashed)
            assert duration_ms < 500, f"Hashing '{password}' took {duration_ms:.2f}ms"
    
    def test_password_at_72_byte_boundary(self):
        """Test password exactly at 72-byte limit."""
        # Arrange
        password_service = PasswordService(salt_rounds=12)
        
        # Create password exactly 72 bytes (ASCII characters)
        password_72_bytes = "a" * 72
        
        # Act
        start_time = time.time()
        hashed = password_service.hash_password(password_72_bytes)
        duration_ms = (time.time() - start_time) * 1000
        
        # Assert
        assert hashed is not None
        assert password_service.verify_password(password_72_bytes, hashed)
        assert duration_ms < 500
    
    def test_concurrent_password_hashing_performance(self):
        """
        Test password hashing performance under concurrent load.
        
        This simulates multiple users registering/logging in simultaneously.
        """
        import concurrent.futures
        
        # Arrange
        password_service = PasswordService(salt_rounds=12)
        test_passwords = [f"Password{i}!" for i in range(10)]
        
        def hash_password(password):
            start = time.time()
            hashed = password_service.hash_password(password)
            duration = (time.time() - start) * 1000
            return duration, hashed
        
        # Act - Hash passwords concurrently
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            futures = [executor.submit(hash_password, pwd) for pwd in test_passwords]
            results = [future.result() for future in concurrent.futures.as_completed(futures)]
        
        # Assert
        durations = [r[0] for r in results]
        avg_duration = mean(durations)
        max_duration = max(durations)
        
        assert max_duration < 500, (
            f"Maximum concurrent hashing time {max_duration:.2f}ms exceeds 500ms"
        )
        
        print(f"\n✓ Concurrent password hashing performance:")
        print(f"  - Average: {avg_duration:.2f}ms")
        print(f"  - Max: {max_duration:.2f}ms")
        print(f"  - Concurrent operations: {len(test_passwords)}")
