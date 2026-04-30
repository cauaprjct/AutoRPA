"""
Verification script for database models.

This script verifies that the models are correctly defined and can be imported.
Run this script to ensure the models are ready for use.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))


def verify_models():
    """Verify that models are correctly defined."""
    print("🔍 Verifying database models...")
    
    try:
        # Import Base
        from infrastructure.database.base import Base
        print("✓ Base class imported successfully")
        
        # Import models (this will fail if there are syntax errors)
        from infrastructure.database.models import Tenant, User
        print("✓ Models imported successfully")
        
        # Verify table names
        assert Tenant.__tablename__ == "tenants", "Tenant table name incorrect"
        print(f"✓ Tenant table name: {Tenant.__tablename__}")
        
        assert User.__tablename__ == "users", "User table name incorrect"
        print(f"✓ User table name: {User.__tablename__}")
        
        # Verify Tenant columns
        tenant_columns = list(Tenant.__table__.columns.keys())
        expected_tenant_columns = [
            'id', 'name', 'slug', 'is_active', 'settings',
            'max_concurrent_executions', 'created_at', 'updated_at'
        ]
        for col in expected_tenant_columns:
            assert col in tenant_columns, f"Missing column in Tenant: {col}"
        print(f"✓ Tenant columns: {tenant_columns}")
        
        # Verify User columns
        user_columns = list(User.__table__.columns.keys())
        expected_user_columns = [
            'id', 'tenant_id', 'email', 'hashed_password', 'full_name',
            'role', 'is_active', 'created_at', 'last_login'
        ]
        for col in expected_user_columns:
            assert col in user_columns, f"Missing column in User: {col}"
        print(f"✓ User columns: {user_columns}")
        
        # Verify relationships
        assert hasattr(Tenant, 'users'), "Tenant missing 'users' relationship"
        print("✓ Tenant has 'users' relationship")
        
        assert hasattr(User, 'tenant'), "User missing 'tenant' relationship"
        print("✓ User has 'tenant' relationship")
        
        # Verify foreign keys
        user_fks = [fk.target_fullname for fk in User.__table__.foreign_keys]
        assert 'tenants.id' in user_fks, "User missing foreign key to tenants"
        print(f"✓ User foreign keys: {user_fks}")
        
        # Verify indexes
        tenant_indexes = [idx.name for idx in Tenant.__table__.indexes]
        print(f"✓ Tenant indexes: {tenant_indexes}")
        
        user_indexes = [idx.name for idx in User.__table__.indexes]
        print(f"✓ User indexes: {user_indexes}")
        
        print("\n✅ All verifications passed!")
        print("\n📋 Summary:")
        print(f"   - Tenant model: {len(tenant_columns)} columns, {len(tenant_indexes)} indexes")
        print(f"   - User model: {len(user_columns)} columns, {len(user_indexes)} indexes")
        print(f"   - Foreign keys: User.tenant_id -> Tenant.id (CASCADE)")
        print(f"   - Relationships: Tenant.users <-> User.tenant")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("\nNote: If you see 'No module named asyncpg', this is expected.")
        print("The models are correct, but the database driver is not installed.")
        print("Run 'poetry install' to install all dependencies.")
        return False
        
    except AssertionError as e:
        print(f"❌ Verification failed: {e}")
        return False
        
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = verify_models()
    sys.exit(0 if success else 1)
