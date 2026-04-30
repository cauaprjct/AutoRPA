"""
Simple verification script that checks model syntax without database connection.
"""

import ast
import sys
from pathlib import Path


def verify_python_syntax(file_path):
    """Verify Python file has valid syntax."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            code = f.read()
        ast.parse(code)
        return True, None
    except SyntaxError as e:
        return False, str(e)


def main():
    print("🔍 Verifying database models syntax...")
    
    # Check models.py
    models_path = Path(__file__).parent / "src" / "infrastructure" / "database" / "models.py"
    success, error = verify_python_syntax(models_path)
    
    if success:
        print(f"✓ {models_path.name} - Valid Python syntax")
    else:
        print(f"❌ {models_path.name} - Syntax error: {error}")
        return False
    
    # Check migration file
    migration_path = Path(__file__).parent / "alembic" / "versions" / "001_create_tenants_and_users_tables.py"
    success, error = verify_python_syntax(migration_path)
    
    if success:
        print(f"✓ {migration_path.name} - Valid Python syntax")
    else:
        print(f"❌ {migration_path.name} - Syntax error: {error}")
        return False
    
    # Check that models contain expected classes
    with open(models_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    if 'class Tenant(Base):' in content:
        print("✓ Tenant model class found")
    else:
        print("❌ Tenant model class not found")
        return False
    
    if 'class User(Base):' in content:
        print("✓ User model class found")
    else:
        print("❌ User model class not found")
        return False
    
    # Check migration contains expected operations
    with open(migration_path, 'r', encoding='utf-8') as f:
        migration_content = f.read()
    
    if "op.create_table" in migration_content and "'tenants'" in migration_content:
        print("✓ Migration creates tenants table")
    else:
        print("❌ Migration missing tenants table creation")
        return False
    
    if "op.create_table" in migration_content and "'users'" in migration_content:
        print("✓ Migration creates users table")
    else:
        print("❌ Migration missing users table creation")
        return False
    
    if "ForeignKeyConstraint" in migration_content:
        print("✓ Migration includes foreign key constraints")
    else:
        print("❌ Migration missing foreign key constraints")
        return False
    
    if "op.create_index" in migration_content:
        print("✓ Migration creates indexes")
    else:
        print("❌ Migration missing index creation")
        return False
    
    print("\n✅ All syntax verifications passed!")
    print("\n📋 Files verified:")
    print(f"   - {models_path.relative_to(Path.cwd())}")
    print(f"   - {migration_path.relative_to(Path.cwd())}")
    print("\n📝 Next steps:")
    print("   1. Install dependencies: poetry install")
    print("   2. Configure database: Update .env with DATABASE_URL")
    print("   3. Run migration: poetry run alembic upgrade head")
    
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
