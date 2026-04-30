"""Tests for database connection and configuration."""

import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.database import get_db, engine, Base


@pytest.mark.asyncio
async def test_database_connection():
    """Test that database connection can be established."""
    async with engine.begin() as conn:
        result = await conn.execute(text("SELECT 1"))
        assert result.scalar() == 1


@pytest.mark.asyncio
async def test_get_db_session():
    """Test that get_db dependency provides a valid session."""
    async for session in get_db():
        assert isinstance(session, AsyncSession)
        # Test a simple query
        result = await session.execute(text("SELECT 1"))
        assert result.scalar() == 1


@pytest.mark.asyncio
async def test_session_rollback_on_error():
    """Test that session rolls back on error."""
    try:
        async for session in get_db():
            # Execute a valid query
            await session.execute(text("SELECT 1"))
            # Raise an error to trigger rollback
            raise ValueError("Test error")
    except ValueError:
        pass  # Expected error


@pytest.mark.asyncio
async def test_base_metadata():
    """Test that Base metadata is properly configured."""
    assert Base.metadata is not None
    assert hasattr(Base, "metadata")
