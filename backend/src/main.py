"""
AutoRPA Studio Backend - Main Application Entry Point
"""

import logging
import time
from datetime import datetime, timezone
from typing import Any, Dict
from collections import defaultdict
from threading import Lock

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from .features.auth.presentation.routers import router as auth_router
from .features.workflows.presentation.routers.workflow_router import router as workflow_router
from .features.executions.presentation.routers.execution_router import router as execution_router
from .features.ai_agents.presentation.routers.agent_router import router as ai_agent_router
from .features.scheduling.presentation.routers import router as scheduling_router
from .features.documents.presentation.routers import router as documents_router
from .features.analytics.presentation.routers import router as analytics_router
from .features.integrations.presentation.routers import router as integrations_router
from .presentation.middleware import TenantContextMiddleware, RequestResponseLoggingMiddleware, RateLimitMiddleware
from .infrastructure.logging import setup_logging, get_logger
from .infrastructure.config.settings import settings

# Configure structured JSON logging based on environment
# DEBUG for development, INFO for production
# Requirements: 15.1, 15.2, 15.3
if settings.is_development:
    log_level = "DEBUG"
    json_format = False  # Use plain text in development for readability
else:
    log_level = settings.log_level
    json_format = True  # Use JSON in production for structured logging

setup_logging(
    log_level=log_level,
    log_to_file=settings.is_production,  # Log to file in production
    log_file_path="./logs/app.log",
    json_format=json_format,
)

logger = get_logger(__name__)


# Application metrics storage
class ApplicationMetrics:
    """
    Thread-safe metrics storage for application monitoring
    Requirements: 16.7
    """

    def __init__(self):
        self.start_time = time.time()
        self.total_requests = 0
        self.status_counts = defaultdict(int)  # 2xx, 4xx, 5xx
        self.response_times = []  # Store last 1000 response times
        self.lock = Lock()

    def record_request(self, status_code: int, duration_ms: int):
        """Record a request with its status code and duration"""
        with self.lock:
            self.total_requests += 1

            # Categorize status code
            if 200 <= status_code < 300:
                self.status_counts["2xx"] += 1
            elif 400 <= status_code < 500:
                self.status_counts["4xx"] += 1
            elif 500 <= status_code < 600:
                self.status_counts["5xx"] += 1

            # Store response time (keep last 1000)
            self.response_times.append(duration_ms)
            if len(self.response_times) > 1000:
                self.response_times.pop(0)

    def get_uptime_seconds(self) -> float:
        """Get application uptime in seconds"""
        return time.time() - self.start_time

    def get_average_response_time(self) -> float:
        """Get average response time in milliseconds"""
        with self.lock:
            if not self.response_times:
                return 0.0
            return sum(self.response_times) / len(self.response_times)

    def get_metrics(self) -> Dict[str, Any]:
        """Get all metrics as a dictionary"""
        with self.lock:
            return {
                "uptime_seconds": self.get_uptime_seconds(),
                "total_requests": self.total_requests,
                "requests_by_status": dict(self.status_counts),
                "average_response_time_ms": round(self.get_average_response_time(), 2),
            }

    def to_prometheus(self) -> str:
        """Export metrics in Prometheus text exposition format."""
        with self.lock:
            lines = [
                "# HELP autorpa_uptime_seconds Application uptime in seconds",
                "# TYPE autorpa_uptime_seconds gauge",
                f"autorpa_uptime_seconds {self.get_uptime_seconds()}",
                "# HELP autorpa_requests_total Total HTTP requests",
                "# TYPE autorpa_requests_total counter",
                f"autorpa_requests_total {self.total_requests}",
                "# HELP autorpa_requests_by_status Requests grouped by status class",
                "# TYPE autorpa_requests_by_status counter",
            ]
            for status_class, count in self.status_counts.items():
                lines.append(f'autorpa_requests_by_status{{class="{status_class}"}} {count}')
            lines.extend([
                "# HELP autorpa_response_time_avg_ms Average response time in ms (last 1000)",
                "# TYPE autorpa_response_time_avg_ms gauge",
                f"autorpa_response_time_avg_ms {round(self.get_average_response_time(), 2)}",
            ])
            return "\n".join(lines) + "\n"


# Initialize metrics
metrics = ApplicationMetrics()

app = FastAPI(
    title="AutoRPA Studio API",
    description="""
## AutoRPA Studio - Professional RPA Platform with AI Integration

AutoRPA Studio is a comprehensive Robotic Process Automation (RPA) platform that combines visual workflow building with AI-powered decision making.

### Key Features

* **Visual Workflow Builder**: Create automation workflows using drag-and-drop interface
* **AI-Powered Execution**: Intelligent decision-making during workflow execution using multimodal LLMs
* **Multi-Tenant Architecture**: Secure data isolation between organizations
* **Browser Automation**: Reliable web automation using Playwright
* **Document Intelligence**: Extract data from PDFs, Excel, and images
* **Real-time Monitoring**: Track execution progress with WebSocket updates
* **Role-Based Access Control**: Admin, Developer, and Viewer roles

### Authentication

All protected endpoints require a valid JWT access token in the Authorization header:

```
Authorization: Bearer <access_token>
```

Use the `/auth/login` endpoint to obtain access and refresh tokens.

### Multi-Tenancy

All API requests are automatically scoped to the authenticated user's tenant. Data isolation is enforced at the database level.

### Rate Limiting

API requests are rate-limited to ensure fair usage and system stability.

### Support

For issues or questions, please contact support or refer to the documentation.
    """,
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
    contact={
        "name": "AutoRPA Studio Support",
        "url": "https://github.com/autorpa-studio",
        "email": "support@autorpa-studio.com",
    },
    license_info={
        "name": "MIT License",
        "url": "https://opensource.org/licenses/MIT",
    },
    openapi_tags=[
        {
            "name": "Authentication",
            "description": "User authentication and authorization endpoints. Handles user registration, login, token refresh, and user profile retrieval.",
        },
        {
            "name": "Health",
            "description": "System health and monitoring endpoints. Check service status, database connectivity, and application metrics.",
        },
        {
            "name": "Analytics",
            "description": "Analytics and reporting endpoints. Provides insights into workflow executions, success rates, performance metrics, and failure analysis.",
        },
    ],
)


# Exception Handlers
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Handle validation errors with structured response
    Requirements: 15.1, 15.2
    """
    logger.error(
        "Validation error",
        extra={
            "action": "validation_error",
            "path": request.url.path,
            "errors": exc.errors(),
        },
    )

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": "Validation error",
            "errors": exc.errors(),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        },
    )


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    """
    Handle HTTP exceptions with structured response
    Requirements: 15.1, 15.2
    """
    logger.warning(
        f"HTTP {exc.status_code} error",
        extra={
            "action": "http_error",
            "path": request.url.path,
            "status_code": exc.status_code,
            "detail": exc.detail,
        },
    )

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": exc.detail,
            "status_code": exc.status_code,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        },
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """
    Handle unexpected exceptions with structured response
    Requirements: 15.1, 15.2, 15.6
    """
    logger.exception(
        "Unexpected error",
        extra={
            "action": "unexpected_error",
            "path": request.url.path,
        },
        exc_info=exc,
    )

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "Internal server error",
            "timestamp": datetime.now(timezone.utc).isoformat(),
        },
    )


# Logging Middleware - REMOVED (now using dedicated RequestResponseLoggingMiddleware)
# The inline logging middleware has been replaced with a dedicated middleware class
# in presentation/middleware/logging_middleware.py for better organization and reusability


# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request/Response Logging Middleware - logs all requests and responses with sanitization
# This must be added BEFORE tenant middleware to ensure proper logging order
app.add_middleware(
    RequestResponseLoggingMiddleware,
    log_request_body=False,  # Don't log request bodies for security
    log_response_body=False,  # Don't log response bodies for performance
    metrics_recorder=metrics,  # Pass metrics recorder for request tracking
)

# Rate limiting — protects against brute force and abuse
# Auth endpoints: 10 req/min, others: 60 req/min
app.add_middleware(
    RateLimitMiddleware,
    default_limit=60,
    default_window_seconds=60,
    auth_limit=10,
    auth_window_seconds=60,
)

# Tenant Context Middleware - extracts tenant_id from JWT and injects into request state
app.add_middleware(TenantContextMiddleware)

# Include routers
app.include_router(auth_router)
app.include_router(workflow_router)
app.include_router(execution_router)
app.include_router(ai_agent_router)
app.include_router(scheduling_router)
app.include_router(documents_router)
app.include_router(analytics_router)
app.include_router(integrations_router)


# WebSocket endpoint for real-time execution monitoring
from .presentation.websockets.execution_ws import websocket_execution_endpoint

app.add_websocket_route("/ws/executions/{execution_id}", websocket_execution_endpoint)


@app.get("/")
async def root():
    """
    Root endpoint - API information.

    Returns basic information about the AutoRPA Studio API including version and status.
    This endpoint does not require authentication.

    Returns:
        dict: API information with message, version, and status

    Example Response:
        ```json
        {
            "message": "AutoRPA Studio API",
            "version": "0.1.0",
            "status": "running"
        }
        ```
    """
    return {"message": "AutoRPA Studio API", "version": "0.1.0", "status": "running"}


@app.get(
    "/health",
    tags=["Health"],
    summary="Health check endpoint",
    description="Verifies the health status of the application and its dependencies including database and Redis connectivity.",
    responses={
        200: {
            "description": "Service is healthy - all dependencies are operational",
            "content": {
                "application/json": {
                    "example": {
                        "status": "healthy",
                        "database": "connected",
                        "redis": "connected",
                        "timestamp": "2024-01-15T10:30:00.000Z",
                    }
                }
            },
        },
        503: {
            "description": "Service is unhealthy - one or more dependencies are down",
            "content": {
                "application/json": {
                    "example": {
                        "status": "unhealthy",
                        "database": "error: connection refused",
                        "redis": "connected",
                        "timestamp": "2024-01-15T10:30:00.000Z",
                    }
                }
            },
        },
    },
)
async def health_check():
    """
    Health check endpoint.

    Verifies database and Redis connectivity to ensure the application is functioning properly.
    This endpoint is typically used by load balancers, orchestrators (Kubernetes), and monitoring systems.

    The endpoint performs the following checks:
    - **Database**: Executes a simple SELECT 1 query to verify PostgreSQL connectivity
    - **Redis**: Sends a PING command to verify Redis connectivity

    Returns:
        JSONResponse: Health status with HTTP 200 if healthy, 503 if unhealthy

    Response Fields:
        - status (str): Overall health status ("healthy" or "unhealthy")
        - database (str): Database connection status ("connected" or error message)
        - redis (str): Redis connection status ("connected" or error message)
        - timestamp (str): ISO 8601 timestamp of the health check

    Requirements: 16.7, 16.10
    """
    from sqlalchemy import text
    from .infrastructure.database.connection import engine
    import redis.asyncio as redis
    from .infrastructure.config.settings import settings

    health_status = {
        "status": "healthy",
        "database": "unknown",
        "redis": "disabled",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }

    is_healthy = True

    # Check database connectivity
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        health_status["database"] = "connected"
        logger.info("Health check: Database connection successful")
    except Exception as e:
        health_status["database"] = f"error: {str(e)}"
        health_status["status"] = "unhealthy"
        is_healthy = False
        logger.error(
            "Health check: Database connection failed", extra={"error": str(e)}, exc_info=e
        )

    # Check Redis connectivity (optional)
    if settings.redis_enabled and settings.redis_url:
        try:
            redis_client = redis.from_url(str(settings.redis_url), decode_responses=True)
            await redis_client.ping()
            await redis_client.close()
            health_status["redis"] = "connected"
            logger.info("Health check: Redis connection successful")
        except Exception as e:
            health_status["redis"] = f"error: {str(e)}"
            health_status["status"] = "unhealthy"
            is_healthy = False
            logger.error(
                "Health check: Redis connection failed", extra={"error": str(e)}, exc_info=e
            )
    else:
        health_status["redis"] = "disabled"

    # Return 503 if unhealthy, 200 if healthy
    status_code = status.HTTP_200_OK if is_healthy else status.HTTP_503_SERVICE_UNAVAILABLE

    return JSONResponse(status_code=status_code, content=health_status)


@app.on_event("shutdown")
async def shutdown_event() -> None:
    """Gracefully shutdown execution queue and release resources."""
    from src.features.executions.infrastructure.queue import execution_queue as _eq
    if _eq._queue_instance is not None and _eq._queue_instance._started:
        logger.info("Shutting down execution queue on application shutdown...")
        await _eq._queue_instance.shutdown()


@app.get(
    "/metrics/prometheus",
    tags=["Health"],
    summary="Prometheus-compatible metrics",
    description="Exposes application metrics in Prometheus text exposition format for scraping.",
    response_class=JSONResponse,
)
async def prometheus_metrics():
    """Prometheus metrics endpoint."""
    from fastapi.responses import PlainTextResponse
    return PlainTextResponse(
        metrics.to_prometheus(),
        media_type="text/plain; version=0.0.4; charset=utf-8",
    )


@app.get(
    "/metrics",
    tags=["Health"],
    summary="Application metrics endpoint",
    description="Returns application performance metrics including uptime, request statistics, and response times.",
    responses={
        200: {
            "description": "Current application metrics",
            "content": {
                "application/json": {
                    "example": {
                        "uptime_seconds": 3600.5,
                        "uptime_formatted": "1h 0m 0s",
                        "total_requests": 1523,
                        "requests_by_status": {"2xx": 1450, "4xx": 68, "5xx": 5},
                        "average_response_time_ms": 45.23,
                        "timestamp": "2024-01-15T10:30:00.000Z",
                    }
                }
            },
        }
    },
)
async def get_metrics():
    """
    Metrics endpoint.

    Returns comprehensive application metrics for monitoring and observability.
    This endpoint provides insights into application performance and health over time.

    Metrics include:
    - **Uptime**: Time since application started (seconds and human-readable format)
    - **Request Count**: Total number of requests processed
    - **Status Distribution**: Breakdown of responses by status code category (2xx, 4xx, 5xx)
    - **Response Time**: Average response time in milliseconds (based on last 1000 requests)

    The metrics are collected in-memory and reset when the application restarts.
    For production environments, consider integrating with Prometheus or similar monitoring tools.

    Returns:
        dict: Application metrics with timestamp

    Response Fields:
        - uptime_seconds (float): Application uptime in seconds
        - uptime_formatted (str): Human-readable uptime (e.g., "1h 30m 45s")
        - total_requests (int): Total number of requests processed
        - requests_by_status (dict): Request count by status category
        - average_response_time_ms (float): Average response time in milliseconds
        - timestamp (str): ISO 8601 timestamp of metrics collection

    Requirements: 16.7
    """
    metrics_data = metrics.get_metrics()

    # Add timestamp
    metrics_data["timestamp"] = datetime.now(timezone.utc).isoformat()

    # Format uptime as human-readable
    uptime_seconds = metrics_data["uptime_seconds"]
    hours = int(uptime_seconds // 3600)
    minutes = int((uptime_seconds % 3600) // 60)
    seconds = int(uptime_seconds % 60)
    metrics_data["uptime_formatted"] = f"{hours}h {minutes}m {seconds}s"

    logger.info(
        "Metrics requested",
        extra={
            "action": "metrics_requested",
            "total_requests": metrics_data["total_requests"],
            "uptime_seconds": metrics_data["uptime_seconds"],
        },
    )

    return metrics_data


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
