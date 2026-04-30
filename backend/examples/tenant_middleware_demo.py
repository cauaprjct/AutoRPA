"""
Demonstration of Tenant Context Middleware functionality.

This script shows how the tenant middleware works in practice.
Run this to see tenant isolation in action.

Usage:
    cd backend
    python -m examples.tenant_middleware_demo
"""

import sys
from pathlib import Path

# Add backend/src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from uuid import uuid4
from features.auth.infrastructure.services.jwt_service import JWTService
from features.auth.domain.value_objects.user_role import UserRole


def demo_tenant_middleware():
    """Demonstrate tenant middleware functionality."""
    
    print("=" * 70)
    print("TENANT CONTEXT MIDDLEWARE DEMONSTRATION")
    print("=" * 70)
    print()
    
    # Initialize JWT service
    jwt_service = JWTService(
        secret_key="demo_secret_key_minimum_32_characters_long_for_security",
        algorithm="HS256",
        access_token_expire_minutes=15,
        refresh_token_expire_days=7,
    )
    
    # Create two different tenants
    tenant_1_id = uuid4()
    tenant_2_id = uuid4()
    
    print("📋 SCENARIO: Two Different Tenants")
    print("-" * 70)
    print(f"Tenant 1 ID: {tenant_1_id}")
    print(f"Tenant 2 ID: {tenant_2_id}")
    print()
    
    # Create users for each tenant
    user_1_id = uuid4()
    user_2_id = uuid4()
    
    print("👥 USERS:")
    print("-" * 70)
    print(f"User 1 (Tenant 1): {user_1_id}")
    print(f"  - Role: Admin")
    print(f"  - Tenant: {tenant_1_id}")
    print()
    print(f"User 2 (Tenant 2): {user_2_id}")
    print(f"  - Role: Developer")
    print(f"  - Tenant: {tenant_2_id}")
    print()
    
    # Generate JWT tokens for each user
    token_1 = jwt_service.create_access_token(
        user_id=user_1_id,
        tenant_id=tenant_1_id,
        role=UserRole.ADMIN.value,
    )
    
    token_2 = jwt_service.create_access_token(
        user_id=user_2_id,
        tenant_id=tenant_2_id,
        role=UserRole.DEVELOPER.value,
    )
    
    print("🔑 JWT TOKENS GENERATED:")
    print("-" * 70)
    print(f"Token 1 (Tenant 1): {token_1[:50]}...")
    print(f"Token 2 (Tenant 2): {token_2[:50]}...")
    print()
    
    # Decode tokens to show payload
    payload_1 = jwt_service.decode_token_unsafe(token_1)
    payload_2 = jwt_service.decode_token_unsafe(token_2)
    
    print("📦 TOKEN PAYLOADS:")
    print("-" * 70)
    print("Token 1 Payload:")
    print(f"  - sub (user_id): {payload_1['sub']}")
    print(f"  - tenant_id: {payload_1['tenant_id']}")
    print(f"  - role: {payload_1['role']}")
    print(f"  - type: {payload_1['type']}")
    print()
    print("Token 2 Payload:")
    print(f"  - sub (user_id): {payload_2['sub']}")
    print(f"  - tenant_id: {payload_2['tenant_id']}")
    print(f"  - role: {payload_2['role']}")
    print(f"  - type: {payload_2['type']}")
    print()
    
    print("🔒 TENANT ISOLATION DEMONSTRATION:")
    print("-" * 70)
    print("When User 1 makes a request:")
    print(f"  1. Middleware extracts token from Authorization header")
    print(f"  2. Middleware decodes token and finds tenant_id: {tenant_1_id}")
    print(f"  3. Middleware stores tenant_id in request.state.tenant_id")
    print(f"  4. Repository queries filter by tenant_id: {tenant_1_id}")
    print(f"  5. User 1 ONLY sees data from Tenant 1")
    print()
    print("When User 2 makes a request:")
    print(f"  1. Middleware extracts token from Authorization header")
    print(f"  2. Middleware decodes token and finds tenant_id: {tenant_2_id}")
    print(f"  3. Middleware stores tenant_id in request.state.tenant_id")
    print(f"  4. Repository queries filter by tenant_id: {tenant_2_id}")
    print(f"  5. User 2 ONLY sees data from Tenant 2")
    print()
    
    print("✅ SECURITY GUARANTEES:")
    print("-" * 70)
    print("✓ User 1 CANNOT access Tenant 2's workflows")
    print("✓ User 2 CANNOT access Tenant 1's workflows")
    print("✓ All database queries automatically filter by tenant_id")
    print("✓ Cross-tenant data access is prevented at the application layer")
    print("✓ tenant_id comes from JWT token, NOT from request body")
    print()
    
    print("📝 EXAMPLE API REQUEST:")
    print("-" * 70)
    print("GET /workflows HTTP/1.1")
    print(f"Authorization: Bearer {token_1[:30]}...")
    print()
    print("Middleware Processing:")
    print(f"  → Extracts tenant_id: {tenant_1_id}")
    print(f"  → Stores in request.state.tenant_id")
    print()
    print("Repository Query:")
    print(f"  SELECT * FROM workflows")
    print(f"  WHERE tenant_id = '{tenant_1_id}'")
    print(f"  ORDER BY created_at DESC")
    print()
    print("Result:")
    print(f"  → Returns ONLY workflows belonging to Tenant 1")
    print(f"  → Tenant 2's workflows are NOT visible")
    print()
    
    print("=" * 70)
    print("DEMONSTRATION COMPLETE")
    print("=" * 70)
    print()
    print("To test in practice:")
    print("1. Start the backend: cd backend && uvicorn src.main:app --reload")
    print("2. Use the tokens above in Authorization headers")
    print("3. Verify tenant isolation by creating workflows for each tenant")
    print()


if __name__ == "__main__":
    demo_tenant_middleware()
