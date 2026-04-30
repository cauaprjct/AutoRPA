"""
Seed script to populate initial data in the database.

This script creates:
1. A default tenant (organization)
2. A default admin user for that tenant

The script is idempotent - it checks if data exists before inserting.
"""

import asyncio
import os
import sys
from pathlib import Path

# Add the src directory to the path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select
import bcrypt

from infrastructure.database.models import Tenant, User, Workflow
from infrastructure.database.base import Base
from uuid import uuid4
import json


# Configuration
DEFAULT_TENANT_NAME = "Default Organization"
DEFAULT_TENANT_SLUG = "default"
DEFAULT_ADMIN_EMAIL = "admin@autorpa.com"
DEFAULT_ADMIN_PASSWORD = "admin123"
DEFAULT_ADMIN_FULL_NAME = "Admin User"
BCRYPT_SALT_ROUNDS = 12


def hash_password(password: str) -> str:
    """Hash password using bcrypt with salt factor 12."""
    salt = bcrypt.gensalt(rounds=BCRYPT_SALT_ROUNDS)
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')


async def seed_database():
    """Seed the database with initial data."""
    
    # Get database URL from environment
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        print("❌ ERROR: DATABASE_URL environment variable not set")
        print("Please set DATABASE_URL in your .env file")
        sys.exit(1)
    
    print(f"🔗 Connecting to database: {database_url.split('@')[1] if '@' in database_url else database_url}")
    
    # Create async engine
    engine = create_async_engine(database_url, echo=True)
    
    # Create async session factory
    async_session = sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )
    
    try:
        async with async_session() as session:
            # Check if default tenant already exists
            result = await session.execute(
                select(Tenant).where(Tenant.slug == DEFAULT_TENANT_SLUG)
            )
            existing_tenant = result.scalar_one_or_none()
            
            if existing_tenant:
                print(f"✅ Tenant '{DEFAULT_TENANT_NAME}' already exists (ID: {existing_tenant.id})")
                tenant = existing_tenant
            else:
                # Create default tenant
                tenant = Tenant(
                    name=DEFAULT_TENANT_NAME,
                    slug=DEFAULT_TENANT_SLUG,
                    is_active=True,
                    settings={},
                    max_concurrent_executions=10
                )
                session.add(tenant)
                await session.flush()  # Flush to get the tenant ID
                print(f"✅ Created tenant '{DEFAULT_TENANT_NAME}' (ID: {tenant.id})")
            
            # Check if default admin user already exists
            result = await session.execute(
                select(User).where(User.email == DEFAULT_ADMIN_EMAIL)
            )
            existing_user = result.scalar_one_or_none()
            
            if existing_user:
                print(f"✅ Admin user '{DEFAULT_ADMIN_EMAIL}' already exists (ID: {existing_user.id})")
            else:
                # Hash the password
                hashed_password = hash_password(DEFAULT_ADMIN_PASSWORD)
                
                # Create default admin user
                admin_user = User(
                    tenant_id=tenant.id,
                    email=DEFAULT_ADMIN_EMAIL,
                    hashed_password=hashed_password,
                    full_name=DEFAULT_ADMIN_FULL_NAME,
                    role="admin",
                    is_active=True
                )
                session.add(admin_user)
                print(f"✅ Created admin user '{DEFAULT_ADMIN_EMAIL}' (ID: {admin_user.id})")
                print(f"   Password: {DEFAULT_ADMIN_PASSWORD}")
            
            # Check if sample workflows already exist
            result = await session.execute(
                select(Workflow).where(Workflow.tenant_id == tenant.id).limit(1)
            )
            existing_workflow = result.scalar_one_or_none()
            
            if not existing_workflow:
                # Create sample workflow: Google Search Demo
                demo_workflow = Workflow(
                    id=uuid4(),
                    tenant_id=tenant.id,
                    name="Google Search Demo",
                    description="Opens Google, types a query, clicks search, and extracts results.",
                    nodes=[
                        {"id": "start", "type": "start", "position": {"x": 250, "y": 50}, "data": {"label": "Start", "url": "https://www.google.com"}},
                        {"id": "click-search", "type": "click", "position": {"x": 250, "y": 150}, "data": {"label": "Accept cookies", "selector": "button[aria-label*='Accept']"}},
                        {"id": "type-query", "type": "type", "position": {"x": 250, "y": 250}, "data": {"label": "Type query", "selector": "textarea[name='q']", "text": "AutoRPA Studio"}},
                        {"id": "submit", "type": "click", "position": {"x": 250, "y": 350}, "data": {"label": "Submit search", "selector": "input[type='submit']"}},
                        {"id": "extract-results", "type": "extract", "position": {"x": 250, "y": 450}, "data": {"label": "Extract result titles", "selector": "h3", "attribute": "textContent"}},
                        {"id": "end", "type": "end", "position": {"x": 250, "y": 550}, "data": {"label": "End"}},
                    ],
                    edges=[
                        {"id": "e1", "source": "start", "target": "click-search"},
                        {"id": "e2", "source": "click-search", "target": "type-query"},
                        {"id": "e3", "source": "type-query", "target": "submit"},
                        {"id": "e4", "source": "submit", "target": "extract-results"},
                        {"id": "e5", "source": "extract-results", "target": "end"},
                    ],
                    is_active=True,
                    created_by=existing_user.id if existing_user else None,
                )
                session.add(demo_workflow)
                
                # Create sample workflow: Login Form Automation
                login_workflow = Workflow(
                    id=uuid4(),
                    tenant_id=tenant.id,
                    name="Login Form Automation",
                    description="Navigates to a login page, fills credentials, and clicks login.",
                    nodes=[
                        {"id": "start", "type": "start", "position": {"x": 250, "y": 50}, "data": {"label": "Start", "url": "https://example.com/login"}},
                        {"id": "type-email", "type": "type", "position": {"x": 250, "y": 150}, "data": {"label": "Type email", "selector": "input[type='email']", "text": "user@example.com"}},
                        {"id": "type-password", "type": "type", "position": {"x": 250, "y": 250}, "data": {"label": "Type password", "selector": "input[type='password']", "text": "password123"}},
                        {"id": "click-login", "type": "click", "position": {"x": 250, "y": 350}, "data": {"label": "Click login", "selector": "button[type='submit']"}},
                        {"id": "end", "type": "end", "position": {"x": 250, "y": 450}, "data": {"label": "End"}},
                    ],
                    edges=[
                        {"id": "e1", "source": "start", "target": "type-email"},
                        {"id": "e2", "source": "type-email", "target": "type-password"},
                        {"id": "e3", "source": "type-password", "target": "click-login"},
                        {"id": "e4", "source": "click-login", "target": "end"},
                    ],
                    is_active=True,
                    created_by=existing_user.id if existing_user else None,
                )
                session.add(login_workflow)
                
                await session.flush()
                print(f"✅ Created sample workflows: '{demo_workflow.name}', '{login_workflow.name}'")
            else:
                print("✅ Sample workflows already exist")
            
            # Commit the transaction
            await session.commit()
            
            print("\n" + "="*60)
            print("✅ Database seeding completed successfully!")
            print("="*60)
            print(f"\nDefault credentials:")
            print(f"  Email:    {DEFAULT_ADMIN_EMAIL}")
            print(f"  Password: {DEFAULT_ADMIN_PASSWORD}")
            print(f"  Tenant:   {DEFAULT_TENANT_NAME} ({DEFAULT_TENANT_SLUG})")
            print("\n⚠️  IMPORTANT: Change the default password in production!")
            print("="*60)
            
    except Exception as e:
        print(f"\n❌ ERROR: Failed to seed database")
        print(f"Error details: {str(e)}")
        sys.exit(1)
    finally:
        await engine.dispose()


if __name__ == "__main__":
    print("="*60)
    print("🌱 AutoRPA Studio - Database Seeding Script")
    print("="*60)
    print()
    
    # Load environment variables from .env file
    try:
        from dotenv import load_dotenv
        env_path = Path(__file__).resolve().parent.parent / ".env"
        if env_path.exists():
            load_dotenv(env_path)
            print(f"✅ Loaded environment variables from {env_path}")
        else:
            print(f"⚠️  Warning: .env file not found at {env_path}")
            print("   Using environment variables from system")
    except ImportError:
        print("⚠️  Warning: python-dotenv not installed")
        print("   Using environment variables from system")
    
    print()
    
    # Run the seed function
    asyncio.run(seed_database())
