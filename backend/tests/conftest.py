"""
Pytest configuration and shared fixtures for AutoRPA Studio backend tests.

This module provides:
- Database fixtures with test database creation/cleanup
- Authenticated client fixtures for API tests
- Sample data fixtures for testing
- Async support configuration

Requirements: 18.3
"""
import os
import pytest
from typing import AsyncGenerator, Dict, Any
from uuid import uuid4, UUID
from datetime import datetime, timezone
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, AsyncEngine, create_async_engine, async_sessionmaker
from sqlalchemy.pool import NullPool

# Test database URL - use separate test database
# Default uses port 5433 to avoid conflicts with development database
TEST_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql+asyncpg://autorpa:autorpa_test_password@localhost:5433/autorpa_test"
)


# ============================================================================
# Database Fixtures
# ============================================================================

@pytest.fixture(scope="session")
def test_database_url() -> str:
    """
    Provide test database URL.
    
    Returns:
        Test database connection string
    """
    return TEST_DATABASE_URL


@pytest.fixture(scope="function")
async def test_engine(test_database_url: str) -> AsyncGenerator[AsyncEngine, None]:
    """
    Create test database engine for each test function.
    
    Uses NullPool to avoid connection pool issues in tests.
    
    Args:
        test_database_url: Test database connection string
    
    Yields:
        AsyncEngine instance for test database
    """
    engine = create_async_engine(
        test_database_url,
        echo=False,
        poolclass=NullPool,  # Disable connection pooling for tests
        pool_pre_ping=True,
    )
    
    yield engine
    
    # Cleanup: dispose engine
    await engine.dispose()


@pytest.fixture(scope="function")
async def db_session(test_engine: AsyncEngine) -> AsyncGenerator[AsyncSession, None]:
    """
    Create a fresh database session for each test with automatic cleanup.
    
    This fixture:
    - Creates all tables before the test
    - Provides an async session for database operations
    - Rolls back all changes after the test (test isolation)
    - Drops all tables after the test
    
    Multi-tenant isolation is maintained through tenant_id filtering in queries.
    
    Args:
        test_engine: Test database engine
    
    Yields:
        AsyncSession for database operations
    
    Requirements: 18.3
    """
    from src.infrastructure.database.base import Base
    
    # Create all tables
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # Create session factory
    async_session_factory = async_sessionmaker(
        test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autocommit=False,
        autoflush=False,
    )
    
    # Create and yield session
    async with async_session_factory() as session:
        try:
            yield session
            # Rollback to ensure test isolation
            await session.rollback()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
    
    # Drop all tables after test for clean state
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


# ============================================================================
# API Client Fixtures
# ============================================================================

@pytest.fixture
async def async_client() -> AsyncGenerator[AsyncClient, None]:
    """
    Create async HTTP client for testing API endpoints without authentication.
    
    Yields:
        AsyncClient for making HTTP requests to the API
    
    Requirements: 18.3
    """
    from src.main import app
    
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test"
    ) as client:
        yield client


@pytest.fixture
async def authenticated_client(
    async_client: AsyncClient,
    test_user: Dict[str, Any],
    test_access_token: str
) -> AsyncGenerator[AsyncClient, None]:
    """
    Create async HTTP client with JWT authentication for testing protected endpoints.
    
    This fixture provides a client with:
    - Valid JWT access token in Authorization header
    - Associated test user and tenant
    
    Args:
        async_client: Base async HTTP client
        test_user: Test user data
        test_access_token: Valid JWT access token
    
    Yields:
        AsyncClient with authentication headers
    
    Requirements: 18.3
    """
    # Set authorization header with JWT token
    async_client.headers["Authorization"] = f"Bearer {test_access_token}"
    
    yield async_client
    
    # Cleanup: remove authorization header
    async_client.headers.pop("Authorization", None)


# ============================================================================
# Authentication Fixtures
# ============================================================================

@pytest.fixture
def test_tenant_id() -> UUID:
    """
    Provide a consistent test tenant ID.
    
    Returns:
        UUID for test tenant
    """
    return uuid4()


@pytest.fixture
def test_user_id() -> UUID:
    """
    Provide a consistent test user ID.
    
    Returns:
        UUID for test user
    """
    return uuid4()


@pytest.fixture
def test_user(test_user_id: UUID, test_tenant_id: UUID) -> Dict[str, Any]:
    """
    Provide test user data.
    
    Args:
        test_user_id: Test user UUID
        test_tenant_id: Test tenant UUID
    
    Returns:
        Dictionary with test user information
    """
    return {
        "id": test_user_id,
        "tenant_id": test_tenant_id,
        "email": "test@example.com",
        "full_name": "Test User",
        "role": "admin",
        "is_active": True,
        "created_at": datetime.now(timezone.utc),
        "last_login": None
    }


@pytest.fixture
def test_access_token(test_user_id: UUID, test_tenant_id: UUID) -> str:
    """
    Generate a valid JWT access token for testing.
    
    Args:
        test_user_id: Test user UUID
        test_tenant_id: Test tenant UUID
    
    Returns:
        Valid JWT access token string
    
    Requirements: 18.3
    """
    from src.features.auth.infrastructure.services.jwt_service import JWTService
    
    # Use test JWT secret (same as in .env for consistency)
    jwt_service = JWTService(
        secret_key="test-secret-key-min-32-chars-long-for-testing-purposes",
        algorithm="HS256",
        access_token_expire_minutes=15,
        refresh_token_expire_days=7
    )
    
    return jwt_service.create_access_token(
        user_id=test_user_id,
        tenant_id=test_tenant_id,
        role="admin"
    )


@pytest.fixture
def test_refresh_token(test_user_id: UUID, test_tenant_id: UUID) -> str:
    """
    Generate a valid JWT refresh token for testing.
    
    Args:
        test_user_id: Test user UUID
        test_tenant_id: Test tenant UUID
    
    Returns:
        Valid JWT refresh token string
    """
    from src.features.auth.infrastructure.services.jwt_service import JWTService
    
    jwt_service = JWTService(
        secret_key="test-secret-key-min-32-chars-long-for-testing-purposes",
        algorithm="HS256",
        access_token_expire_minutes=15,
        refresh_token_expire_days=7
    )
    
    return jwt_service.create_refresh_token(
        user_id=test_user_id,
        tenant_id=test_tenant_id,
        role="admin"
    )


# ============================================================================
# Database-Persisted Fixtures (with actual DB records)
# ============================================================================

@pytest.fixture
async def test_tenant(db_session: AsyncSession, test_tenant_id: UUID) -> Dict[str, Any]:
    """
    Create a test tenant in the database.
    
    Args:
        db_session: Database session
        test_tenant_id: Test tenant UUID
    
    Returns:
        Dictionary with tenant information
    
    Requirements: 18.3
    """
    from src.infrastructure.database.models import Tenant
    
    tenant = Tenant(
        id=test_tenant_id,
        name="Test Company",
        slug="test-company",
        is_active=True,
        settings={},
        max_concurrent_executions=10
    )
    
    db_session.add(tenant)
    await db_session.commit()
    await db_session.refresh(tenant)
    
    return {
        "id": tenant.id,
        "name": tenant.name,
        "slug": tenant.slug,
        "is_active": tenant.is_active,
        "settings": tenant.settings,
        "max_concurrent_executions": tenant.max_concurrent_executions,
        "created_at": tenant.created_at,
        "updated_at": tenant.updated_at
    }


@pytest.fixture
async def test_tenant_2(db_session: AsyncSession) -> Dict[str, Any]:
    """
    Create a second test tenant for multi-tenant isolation tests.
    
    Args:
        db_session: Database session
    
    Returns:
        Dictionary with tenant information
    """
    from src.infrastructure.database.models import Tenant
    
    tenant_id = uuid4()
    tenant = Tenant(
        id=tenant_id,
        name="Test Company 2",
        slug="test-company-2",
        is_active=True,
        settings={},
        max_concurrent_executions=10
    )
    
    db_session.add(tenant)
    await db_session.commit()
    await db_session.refresh(tenant)
    
    return {
        "id": tenant.id,
        "name": tenant.name,
        "slug": tenant.slug,
        "is_active": tenant.is_active,
        "settings": tenant.settings,
        "max_concurrent_executions": tenant.max_concurrent_executions,
        "created_at": tenant.created_at,
        "updated_at": tenant.updated_at
    }


@pytest.fixture
async def test_user_db(
    db_session: AsyncSession,
    test_user_id: UUID,
    test_tenant: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Create a test user (admin role) in the database.
    
    Args:
        db_session: Database session
        test_user_id: Test user UUID
        test_tenant: Test tenant data
    
    Returns:
        Dictionary with user information
    
    Requirements: 18.3
    """
    from src.infrastructure.database.models import User
    from passlib.context import CryptContext
    
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    hashed_password = pwd_context.hash("TestPassword123!")
    
    user = User(
        id=test_user_id,
        tenant_id=test_tenant["id"],
        email="admin@example.com",
        hashed_password=hashed_password,
        full_name="Admin User",
        role="admin",
        is_active=True
    )
    
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    
    return {
        "id": user.id,
        "tenant_id": user.tenant_id,
        "email": user.email,
        "hashed_password": user.hashed_password,
        "full_name": user.full_name,
        "role": user.role,
        "is_active": user.is_active,
        "created_at": user.created_at,
        "last_login": user.last_login,
        "password": "TestPassword123!"  # Plain password for testing login
    }


@pytest.fixture
async def test_developer_user(
    db_session: AsyncSession,
    test_tenant: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Create a test user with developer role in the database.
    
    Args:
        db_session: Database session
        test_tenant: Test tenant data
    
    Returns:
        Dictionary with user information
    """
    from src.infrastructure.database.models import User
    from passlib.context import CryptContext
    
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    hashed_password = pwd_context.hash("DevPassword123!")
    
    user = User(
        id=uuid4(),
        tenant_id=test_tenant["id"],
        email="developer@example.com",
        hashed_password=hashed_password,
        full_name="Developer User",
        role="developer",
        is_active=True
    )
    
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    
    return {
        "id": user.id,
        "tenant_id": user.tenant_id,
        "email": user.email,
        "hashed_password": user.hashed_password,
        "full_name": user.full_name,
        "role": user.role,
        "is_active": user.is_active,
        "created_at": user.created_at,
        "last_login": user.last_login,
        "password": "DevPassword123!"
    }


@pytest.fixture
async def test_viewer_user(
    db_session: AsyncSession,
    test_tenant: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Create a test user with viewer role in the database.
    
    Args:
        db_session: Database session
        test_tenant: Test tenant data
    
    Returns:
        Dictionary with user information
    """
    from src.infrastructure.database.models import User
    from passlib.context import CryptContext
    
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    hashed_password = pwd_context.hash("ViewerPassword123!")
    
    user = User(
        id=uuid4(),
        tenant_id=test_tenant["id"],
        email="viewer@example.com",
        hashed_password=hashed_password,
        full_name="Viewer User",
        role="viewer",
        is_active=True
    )
    
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    
    return {
        "id": user.id,
        "tenant_id": user.tenant_id,
        "email": user.email,
        "hashed_password": user.hashed_password,
        "full_name": user.full_name,
        "role": user.role,
        "is_active": user.is_active,
        "created_at": user.created_at,
        "last_login": user.last_login,
        "password": "ViewerPassword123!"
    }


# ============================================================================
# Sample Data Fixtures
# ============================================================================

@pytest.fixture
def sample_user_data() -> Dict[str, Any]:
    """
    Provide sample user data for registration/creation tests.
    
    Returns:
        Dictionary with sample user data
    """
    return {
        "email": "newuser@example.com",
        "password": "SecurePassword123!",
        "full_name": "New Test User",
        "role": "developer"
    }


@pytest.fixture
def sample_tenant_data() -> Dict[str, Any]:
    """
    Provide sample tenant data for tenant creation tests.
    
    Returns:
        Dictionary with sample tenant data
    """
    return {
        "name": "Test Company",
        "slug": "test-company",
        "is_active": True,
        "settings": {},
        "max_concurrent_executions": 10
    }


@pytest.fixture
def sample_workflow_data() -> Dict[str, Any]:
    """
    Provide sample workflow data for workflow creation tests.
    
    Returns:
        Dictionary with sample workflow structure
    """
    return {
        "name": "Test Workflow",
        "description": "A test workflow for automated testing",
        "nodes": [
            {
                "id": str(uuid4()),
                "type": "start",
                "properties": {},
                "position": {"x": 0, "y": 0}
            },
            {
                "id": str(uuid4()),
                "type": "click",
                "properties": {
                    "selector": "#submit-button",
                    "wait_for": 5000
                },
                "position": {"x": 200, "y": 0}
            },
            {
                "id": str(uuid4()),
                "type": "end",
                "properties": {},
                "position": {"x": 400, "y": 0}
            }
        ],
        "edges": [
            {
                "id": str(uuid4()),
                "source": "node-1",
                "target": "node-2"
            },
            {
                "id": str(uuid4()),
                "source": "node-2",
                "target": "node-3"
            }
        ]
    }


@pytest.fixture
def sample_execution_data(test_user_id: UUID, test_tenant_id: UUID) -> Dict[str, Any]:
    """
    Provide sample execution data for execution tests.
    
    Args:
        test_user_id: Test user UUID
        test_tenant_id: Test tenant UUID
    
    Returns:
        Dictionary with sample execution data
    """
    return {
        "workflow_id": uuid4(),
        "tenant_id": test_tenant_id,
        "started_by": test_user_id,
        "status": "queued",
        "context": {
            "input_data": {"key": "value"}
        }
    }


@pytest.fixture
def sample_document_data() -> Dict[str, Any]:
    """
    Provide sample document data for document intelligence tests.
    
    Returns:
        Dictionary with sample document metadata
    """
    return {
        "filename": "test_invoice.pdf",
        "file_type": "application/pdf",
        "file_size": 1024 * 100,  # 100 KB
        "status": "pending"
    }
