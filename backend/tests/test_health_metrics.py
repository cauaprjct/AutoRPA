"""
Tests for health check and metrics endpoints
Requirements: 16.7
"""
import pytest
from httpx import AsyncClient
from fastapi import status
import time


@pytest.mark.asyncio
async def test_health_check_success(async_client: AsyncClient):
    """Test health check returns 200 when services are up"""
    response = await async_client.get("/health")
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    
    assert data["status"] == "healthy"
    assert data["database"] == "connected"
    assert data["redis"] == "connected"
    assert "timestamp" in data


@pytest.mark.asyncio
async def test_health_check_includes_timestamp(async_client: AsyncClient):
    """Test health check includes ISO format timestamp"""
    response = await async_client.get("/health")
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    
    assert "timestamp" in data
    # Verify it's a valid ISO format timestamp
    from datetime import datetime
    datetime.fromisoformat(data["timestamp"].replace('Z', '+00:00'))


@pytest.mark.asyncio
async def test_metrics_endpoint_returns_uptime(async_client: AsyncClient):
    """Test metrics endpoint returns uptime"""
    response = await async_client.get("/metrics")
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    
    assert "uptime_seconds" in data
    assert "uptime_formatted" in data
    assert data["uptime_seconds"] >= 0
    assert isinstance(data["uptime_formatted"], str)


@pytest.mark.asyncio
async def test_metrics_endpoint_returns_request_count(async_client: AsyncClient):
    """Test metrics endpoint returns total request count"""
    # Make a few requests
    await async_client.get("/")
    await async_client.get("/")
    
    response = await async_client.get("/metrics")
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    
    assert "total_requests" in data
    assert data["total_requests"] > 0


@pytest.mark.asyncio
async def test_metrics_endpoint_returns_status_counts(async_client: AsyncClient):
    """Test metrics endpoint returns request counts by status code"""
    # Make requests with different status codes
    await async_client.get("/")  # 200
    await async_client.get("/nonexistent")  # 404
    
    response = await async_client.get("/metrics")
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    
    assert "requests_by_status" in data
    assert "2xx" in data["requests_by_status"]
    assert "4xx" in data["requests_by_status"]


@pytest.mark.asyncio
async def test_metrics_endpoint_returns_average_response_time(async_client: AsyncClient):
    """Test metrics endpoint returns average response time"""
    # Make a few requests
    await async_client.get("/")
    await async_client.get("/")
    
    response = await async_client.get("/metrics")
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    
    assert "average_response_time_ms" in data
    assert data["average_response_time_ms"] >= 0


@pytest.mark.asyncio
async def test_metrics_endpoint_includes_timestamp(async_client: AsyncClient):
    """Test metrics endpoint includes ISO format timestamp"""
    response = await async_client.get("/metrics")
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    
    assert "timestamp" in data
    # Verify it's a valid ISO format timestamp
    from datetime import datetime
    datetime.fromisoformat(data["timestamp"].replace('Z', '+00:00'))


@pytest.mark.asyncio
async def test_metrics_increment_with_multiple_requests(async_client: AsyncClient):
    """Test that metrics increment correctly with multiple requests"""
    # Get initial metrics
    response1 = await async_client.get("/metrics")
    data1 = response1.json()
    initial_count = data1["total_requests"]
    
    # Make some requests
    await async_client.get("/")
    await async_client.get("/")
    await async_client.get("/")
    
    # Get updated metrics
    response2 = await async_client.get("/metrics")
    data2 = response2.json()
    final_count = data2["total_requests"]
    
    # Should have increased by at least 3 (the requests we made)
    assert final_count > initial_count


@pytest.mark.asyncio
async def test_uptime_formatted_has_correct_format(async_client: AsyncClient):
    """Test uptime_formatted has the expected format"""
    response = await async_client.get("/metrics")
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    
    uptime_formatted = data["uptime_formatted"]
    # Should be in format like "0h 0m 5s"
    assert "h" in uptime_formatted
    assert "m" in uptime_formatted
    assert "s" in uptime_formatted
