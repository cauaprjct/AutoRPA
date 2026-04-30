"""
Check if all prerequisites for database initialization are met.

This script verifies:
1. Python version
2. Required packages installed
3. .env file exists
4. DATABASE_URL is configured
5. PostgreSQL is accessible
"""

import sys
import os
from pathlib import Path


def check_python_version():
    """Check if Python version is 3.12+"""
    version = sys.version_info
    print(f"🐍 Python version: {version.major}.{version.minor}.{version.micro}")
    
    if version.major == 3 and version.minor >= 12:
        print("   ✅ Python version is compatible")
        return True
    else:
        print(f"   ❌ Python 3.12+ required, found {version.major}.{version.minor}")
        return False


def check_env_file():
    """Check if .env file exists"""
    backend_dir = Path(__file__).resolve().parent.parent
    env_file = backend_dir / ".env"
    
    print(f"📄 .env file: {env_file}")
    
    if env_file.exists():
        print("   ✅ .env file exists")
        return True, env_file
    else:
        print("   ❌ .env file not found")
        print(f"   Create it by copying .env.example:")
        print(f"   cp {backend_dir}/.env.example {env_file}")
        return False, None


def check_database_url(env_file):
    """Check if DATABASE_URL is configured"""
    if not env_file:
        return False, None
    
    try:
        from dotenv import load_dotenv
        load_dotenv(env_file)
    except ImportError:
        print("⚠️  python-dotenv not installed, checking environment variables")
    
    database_url = os.getenv("DATABASE_URL")
    
    print(f"🔗 DATABASE_URL: ", end="")
    
    if database_url:
        # Hide password in output
        if "@" in database_url:
            parts = database_url.split("@")
            safe_url = parts[0].split(":")[0] + ":***@" + parts[1]
        else:
            safe_url = database_url
        print(safe_url)
        print("   ✅ DATABASE_URL is configured")
        return True, database_url
    else:
        print("(not set)")
        print("   ❌ DATABASE_URL not found in .env")
        return False, None


def check_required_packages():
    """Check if required packages are installed"""
    required_packages = [
        ("sqlalchemy", "SQLAlchemy"),
        ("alembic", "Alembic"),
        ("asyncpg", "asyncpg"),
        ("bcrypt", "bcrypt"),
    ]
    
    print("📦 Required packages:")
    all_installed = True
    
    for package_name, display_name in required_packages:
        try:
            __import__(package_name)
            print(f"   ✅ {display_name}")
        except ImportError:
            print(f"   ❌ {display_name} not installed")
            all_installed = False
    
    if not all_installed:
        print("\n   Install dependencies with: poetry install")
    
    return all_installed


def check_database_connection(database_url):
    """Check if database is accessible"""
    if not database_url:
        return False
    
    print("🔌 Database connection: ", end="")
    
    try:
        import asyncio
        from sqlalchemy.ext.asyncio import create_async_engine
        from sqlalchemy import text
        
        async def test_connection():
            engine = create_async_engine(database_url, echo=False)
            try:
                async with engine.connect() as conn:
                    result = await conn.execute(text("SELECT 1"))
                    result.scalar()
                return True
            except Exception as e:
                return False, str(e)
            finally:
                await engine.dispose()
        
        result = asyncio.run(test_connection())
        
        if result is True:
            print("✅ Connected successfully")
            return True
        else:
            print("❌ Connection failed")
            if isinstance(result, tuple):
                print(f"   Error: {result[1]}")
            return False
            
    except Exception as e:
        print(f"❌ Error testing connection")
        print(f"   {str(e)}")
        return False


def main():
    """Run all prerequisite checks"""
    print("="*60)
    print("🔍 AutoRPA Studio - Prerequisites Check")
    print("="*60)
    print()
    
    checks = []
    
    # Check Python version
    checks.append(("Python version", check_python_version()))
    print()
    
    # Check .env file
    env_exists, env_file = check_env_file()
    checks.append((".env file", env_exists))
    print()
    
    # Check DATABASE_URL
    db_url_ok, database_url = check_database_url(env_file)
    checks.append(("DATABASE_URL", db_url_ok))
    print()
    
    # Check required packages
    packages_ok = check_required_packages()
    checks.append(("Required packages", packages_ok))
    print()
    
    # Check database connection (only if previous checks passed)
    if db_url_ok and packages_ok:
        db_conn_ok = check_database_connection(database_url)
        checks.append(("Database connection", db_conn_ok))
        print()
    else:
        print("⏭️  Skipping database connection check (prerequisites not met)")
        print()
    
    # Summary
    print("="*60)
    print("📊 Summary")
    print("="*60)
    
    all_passed = True
    for check_name, passed in checks:
        status = "✅" if passed else "❌"
        print(f"{status} {check_name}")
        if not passed:
            all_passed = False
    
    print()
    
    if all_passed:
        print("="*60)
        print("✅ All prerequisites met!")
        print("="*60)
        print()
        print("You can now initialize the database:")
        print("  make db-init")
        print("  or")
        print("  poetry run python scripts/init_db.py")
        print()
        return 0
    else:
        print("="*60)
        print("❌ Some prerequisites are missing")
        print("="*60)
        print()
        print("Please fix the issues above and try again.")
        print()
        print("Common solutions:")
        print("  1. Install Poetry: https://python-poetry.org/docs/#installation")
        print("  2. Install dependencies: poetry install")
        print("  3. Create .env file: cp .env.example .env")
        print("  4. Install PostgreSQL: https://www.postgresql.org/download/")
        print("  5. Create database: createdb autorpa_db")
        print()
        return 1


if __name__ == "__main__":
    sys.exit(main())
