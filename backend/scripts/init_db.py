"""
Initialize database script.

This script:
1. Runs Alembic migrations to create tables
2. Seeds the database with initial data

Usage:
    poetry run python scripts/init_db.py
"""

import asyncio
import os
import subprocess
import sys
from pathlib import Path


def run_command(command: list[str], cwd: Path = None) -> int:
    """Run a shell command and return the exit code."""
    print(f"🔧 Running: {' '.join(command)}")
    result = subprocess.run(command, cwd=cwd)
    return result.returncode


async def main():
    """Initialize the database."""
    print("="*60)
    print("🚀 AutoRPA Studio - Database Initialization")
    print("="*60)
    print()
    
    # Get the backend directory
    backend_dir = Path(__file__).resolve().parent.parent
    
    # Check if .env file exists
    env_file = backend_dir / ".env"
    if not env_file.exists():
        print("❌ ERROR: .env file not found")
        print(f"   Expected location: {env_file}")
        print()
        print("Please create a .env file:")
        print("  1. Copy .env.example to .env")
        print("  2. Update DATABASE_URL and other settings")
        print()
        sys.exit(1)
    
    print(f"✅ Found .env file at {env_file}")
    print()
    
    # Step 1: Run Alembic migrations
    print("="*60)
    print("Step 1: Running database migrations")
    print("="*60)
    print()
    
    exit_code = run_command(["alembic", "upgrade", "head"], cwd=backend_dir)
    
    if exit_code != 0:
        print()
        print("❌ ERROR: Migration failed")
        print("   Please check the error messages above")
        print()
        print("Common issues:")
        print("  - PostgreSQL is not running")
        print("  - DATABASE_URL is incorrect in .env")
        print("  - Database does not exist")
        print()
        sys.exit(1)
    
    print()
    print("✅ Migrations completed successfully")
    print()
    
    # Step 2: Seed the database
    print("="*60)
    print("Step 2: Seeding database with initial data")
    print("="*60)
    print()
    
    exit_code = run_command(
        [sys.executable, "scripts/seed_data.py"],
        cwd=backend_dir
    )
    
    if exit_code != 0:
        print()
        print("❌ ERROR: Seeding failed")
        print("   Please check the error messages above")
        print()
        sys.exit(1)
    
    print()
    print("="*60)
    print("✅ Database initialization completed successfully!")
    print("="*60)
    print()
    print("Next steps:")
    print("  1. Start the backend server:")
    print("     poetry run uvicorn src.main:app --reload")
    print()
    print("  2. Access the API documentation:")
    print("     http://localhost:8000/docs")
    print()
    print("  3. Login with default credentials:")
    print("     Email: admin@autorpa.local")
    print("     Password: admin123")
    print()


if __name__ == "__main__":
    asyncio.run(main())
