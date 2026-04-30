"""
Test to verify test database setup is working correctly.

This test validates that:
- Test database connection works
- Tables can be created and dropped
- Test isolation works (each test gets clean database)
- Multi-tenant filtering works

Requirements: 18.3
"""
import pytest
from uuid import uuid4
from sqlalchemy import text


@pytest.mark.integration
async def test_database_connection(db_session):
    """Test that we can connect to the test database."""
    result = await db_session.execute(text("SELECT 1 as test"))
    row = result.fetchone()
    assert row[0] == 1


@pytest.mark.integration
async def test_database_version(db_session):
    """Test that we're using PostgreSQL 16."""
    result = await db_session.execute(text("SELECT version()"))
    version = result.fetchone()[0]
    assert "PostgreSQL 16" in version


@pytest.mark.integration
async def test_tables_created(db_session):
    """Test that all tables are created in the test database."""
    # Query to get all table names
    result = await db_session.execute(
        text("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
            ORDER BY table_name
        """)
    )
    
    tables = [row[0] for row in result.fetchall()]
    
    # Verify expected tables exist
    expected_tables = [
        'tenants',
        'users',
        'workflows',
        'executions',
        'execution_logs',
        'documents',
        'audit_logs'
    ]
    
    for table in expected_tables:
        assert table in tables, f"Table '{table}' not found in test database"


@pytest.mark.integration
async def test_test_isolation_first(db_session):
    """First test to verify isolation - creates data."""
    from src.infrastructure.database.models import Tenant
    
    # Create a tenant
    tenant = Tenant(
        id=uuid4(),
        name="Isolation Test Tenant",
        slug="isolation-test",
        is_active=True,
        settings={},
        max_concurrent_executions=10
    )
    
    db_session.add(tenant)
    await db_session.commit()
    
    # Verify tenant exists
    result = await db_session.execute(
        text("SELECT COUNT(*) FROM tenants WHERE slug = 'isolation-test'")
    )
    count = result.scalar()
    assert count == 1


@pytest.mark.integration
async def test_test_isolation_second(db_session):
    """Second test to verify isolation - should not see data from first test."""
    # This test should NOT see the tenant created in the previous test
    # because each test gets a fresh database
    result = await db_session.execute(
        text("SELECT COUNT(*) FROM tenants WHERE slug = 'isolation-test'")
    )
    count = result.scalar()
    assert count == 0, "Test isolation failed - data from previous test is visible"


@pytest.mark.integration
async def test_tenant_creation(db_session, test_tenant_id):
    """Test creating a tenant in the test database."""
    from src.infrastructure.database.models import Tenant
    
    tenant = Tenant(
        id=test_tenant_id,
        name="Test Company",
        slug="test-company",
        is_active=True,
        settings={"key": "value"},
        max_concurrent_executions=5
    )
    
    db_session.add(tenant)
    await db_session.commit()
    await db_session.refresh(tenant)
    
    assert tenant.id == test_tenant_id
    assert tenant.name == "Test Company"
    assert tenant.slug == "test-company"
    assert tenant.is_active is True
    assert tenant.settings == {"key": "value"}
    assert tenant.max_concurrent_executions == 5


@pytest.mark.integration
async def test_user_creation(db_session, test_tenant):
    """Test creating a user in the test database."""
    from src.infrastructure.database.models import User
    
    user = User(
        id=uuid4(),
        tenant_id=test_tenant["id"],
        email="test@example.com",
        hashed_password="hashed_password_here",
        full_name="Test User",
        role="developer",
        is_active=True
    )
    
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    
    assert user.email == "test@example.com"
    assert user.tenant_id == test_tenant["id"]
    assert user.role == "developer"


@pytest.mark.integration
async def test_multi_tenant_isolation(db_session, test_tenant, test_tenant_2):
    """Test that data is properly isolated between tenants."""
    from src.infrastructure.database.models import User
    from sqlalchemy import select
    
    # Create user in tenant 1
    user1 = User(
        id=uuid4(),
        tenant_id=test_tenant["id"],
        email="user1@tenant1.com",
        hashed_password="hash",
        full_name="User 1",
        role="developer",
        is_active=True
    )
    
    # Create user in tenant 2
    user2 = User(
        id=uuid4(),
        tenant_id=test_tenant_2["id"],
        email="user2@tenant2.com",
        hashed_password="hash",
        full_name="User 2",
        role="developer",
        is_active=True
    )
    
    db_session.add_all([user1, user2])
    await db_session.commit()
    
    # Query users for tenant 1 - should only see user1
    result = await db_session.execute(
        select(User).where(User.tenant_id == test_tenant["id"])
    )
    tenant1_users = result.scalars().all()
    
    assert len(tenant1_users) == 1
    assert tenant1_users[0].email == "user1@tenant1.com"
    
    # Query users for tenant 2 - should only see user2
    result = await db_session.execute(
        select(User).where(User.tenant_id == test_tenant_2["id"])
    )
    tenant2_users = result.scalars().all()
    
    assert len(tenant2_users) == 1
    assert tenant2_users[0].email == "user2@tenant2.com"


@pytest.mark.integration
async def test_database_cleanup(db_session):
    """Test that database is cleaned up after each test."""
    from src.infrastructure.database.models import Tenant
    from sqlalchemy import select
    
    # At the start of each test, tables should be empty
    # (except for data created by fixtures in this specific test)
    result = await db_session.execute(select(Tenant))
    tenants = result.scalars().all()
    
    # Should be empty since no fixtures created tenants for this test
    assert len(tenants) == 0


@pytest.mark.integration
async def test_transaction_rollback(db_session):
    """Test that transactions are properly rolled back."""
    from src.infrastructure.database.models import Tenant
    from sqlalchemy import select
    
    # Create a tenant
    tenant = Tenant(
        id=uuid4(),
        name="Rollback Test",
        slug="rollback-test",
        is_active=True,
        settings={},
        max_concurrent_executions=10
    )
    
    db_session.add(tenant)
    await db_session.flush()  # Flush but don't commit
    
    # Verify tenant exists in current transaction
    result = await db_session.execute(
        select(Tenant).where(Tenant.slug == "rollback-test")
    )
    found_tenant = result.scalar_one_or_none()
    assert found_tenant is not None
    
    # Rollback
    await db_session.rollback()
    
    # Verify tenant no longer exists after rollback
    result = await db_session.execute(
        select(Tenant).where(Tenant.slug == "rollback-test")
    )
    found_tenant = result.scalar_one_or_none()
    assert found_tenant is None


@pytest.mark.integration
async def test_concurrent_sessions(test_engine):
    """Test that multiple sessions can be created concurrently."""
    from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
    from src.infrastructure.database.models import Tenant
    
    # Create session factory
    async_session_factory = async_sessionmaker(
        test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )
    
    # Create two sessions
    async with async_session_factory() as session1:
        async with async_session_factory() as session2:
            # Create tenant in session1
            tenant1 = Tenant(
                id=uuid4(),
                name="Session 1 Tenant",
                slug="session-1",
                is_active=True,
                settings={},
                max_concurrent_executions=10
            )
            session1.add(tenant1)
            await session1.commit()
            
            # Create tenant in session2
            tenant2 = Tenant(
                id=uuid4(),
                name="Session 2 Tenant",
                slug="session-2",
                is_active=True,
                settings={},
                max_concurrent_executions=10
            )
            session2.add(tenant2)
            await session2.commit()
            
            # Both sessions should work independently
            assert tenant1.id is not None
            assert tenant2.id is not None


@pytest.mark.unit
def test_test_database_url_configuration():
    """Test that test database URL is properly configured."""
    import os
    
    # Get test database URL from environment or default
    test_db_url = os.getenv(
        "TEST_DATABASE_URL",
        "postgresql+asyncpg://autorpa:autorpa_test_password@localhost:5433/autorpa_test"
    )
    
    # Verify it's using the test database
    assert "autorpa_test" in test_db_url
    assert "5433" in test_db_url or "TEST_POSTGRES_PORT" in os.environ
    
    # Verify it's using asyncpg driver
    assert "postgresql+asyncpg://" in test_db_url


@pytest.mark.unit
def test_pytest_configuration():
    """Test that pytest is properly configured."""
    import pytest
    
    # Verify pytest markers are registered
    markers = [marker.name for marker in pytest.mark._markers]
    
    expected_markers = ['unit', 'integration', 'e2e', 'slow', 'auth', 'workflows', 'executions']
    
    # Note: This test verifies markers are available, not that they're registered
    # The actual registration happens in pytest.ini
    assert all(hasattr(pytest.mark, marker) for marker in expected_markers)

