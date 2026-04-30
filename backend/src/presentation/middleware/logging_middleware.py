"""
Request/Response Logging Middleware

This middleware logs all incoming requests and outgoing responses with:
- Request details: method, path, user_id, tenant_id
- Response details: status code, duration
- Automatic sanitization of sensitive data (passwords, tokens)
- Metrics recording for monitoring

Requirements: 15.1, 15.2, 15.10
"""

import logging
import json
import time
import uuid
import re
from typing import Callable, Set, Any, Dict, Optional
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp


logger = logging.getLogger(__name__)


class RequestResponseLoggingMiddleware(BaseHTTPMiddleware):
    """
    Middleware for logging all HTTP requests and responses.
    
    Features:
    - Logs incoming requests with method, path, user_id, tenant_id
    - Logs outgoing responses with status code and duration
    - Sanitizes sensitive data from logs (passwords, tokens, secrets)
    - Adds unique request_id to each request for tracing
    - Extracts user and tenant context from request state
    - Records metrics for monitoring
    
    Requirements: 15.1, 15.2, 15.10
    """
    
    # Sensitive field patterns to sanitize
    SENSITIVE_PATTERNS: Set[str] = {
        "password",
        "token",
        "secret",
        "authorization",
        "api_key",
        "apikey",
        "access_token",
        "refresh_token",
        "jwt",
        "bearer",
        "credential",
        "private_key",
        "client_secret",
    }
    
    # Paths to exclude from detailed logging (e.g., health checks)
    EXCLUDED_PATHS: Set[str] = {
        "/health",
        "/metrics",
        "/docs",
        "/redoc",
        "/openapi.json",
    }
    
    def __init__(
        self,
        app: ASGIApp,
        log_request_body: bool = False,
        log_response_body: bool = False,
        metrics_recorder: Optional[Any] = None,
    ):
        """
        Initialize logging middleware.
        
        Args:
            app: ASGI application
            log_request_body: Whether to log request body (default: False for security)
            log_response_body: Whether to log response body (default: False for performance)
            metrics_recorder: Optional metrics recorder instance for recording request metrics
        """
        super().__init__(app)
        self.log_request_body = log_request_body
        self.log_response_body = log_response_body
        self.metrics_recorder = metrics_recorder
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """
        Process request and log request/response details.
        
        Args:
            request: Incoming HTTP request
            call_next: Next middleware/handler in chain
        
        Returns:
            HTTP response
        """
        # Generate unique request ID for tracing
        request_id = str(uuid.uuid4())
        request.state.request_id = request_id
        
        # Skip detailed logging for excluded paths
        if request.url.path in self.EXCLUDED_PATHS:
            return await call_next(request)
        
        # Extract user and tenant context from request state (set by auth middleware)
        user_id = self._get_user_id(request)
        tenant_id = self._get_tenant_id(request)
        
        # Log incoming request
        await self._log_request(request, request_id, user_id, tenant_id)
        
        # Process request and measure duration
        start_time = time.time()
        
        try:
            response = await call_next(request)
        except Exception as e:
            # Log exception and re-raise
            duration_ms = int((time.time() - start_time) * 1000)
            self._log_exception(request, request_id, user_id, tenant_id, duration_ms, e)
            raise
        
        duration_ms = int((time.time() - start_time) * 1000)
        
        # Record metrics if metrics recorder is available
        if self.metrics_recorder:
            self.metrics_recorder.record_request(response.status_code, duration_ms)
        
        # Log outgoing response
        self._log_response(request, response, request_id, user_id, tenant_id, duration_ms)
        
        # Add request ID to response headers for client-side tracing
        response.headers["X-Request-ID"] = request_id
        
        return response
    
    async def _log_request(
        self,
        request: Request,
        request_id: str,
        user_id: str | None,
        tenant_id: str | None,
    ) -> None:
        """
        Log incoming request details.
        
        Args:
            request: HTTP request
            request_id: Unique request identifier
            user_id: Authenticated user ID (if available)
            tenant_id: Tenant ID (if available)
        """
        # Build log context
        log_context = {
            "action": "request_received",
            "method": request.method,
            "path": request.url.path,
            "request_id": request_id,
            "client_host": request.client.host if request.client else None,
            "user_agent": request.headers.get("user-agent"),
        }
        
        # Add user and tenant context if available
        if user_id:
            log_context["user_id"] = user_id
        if tenant_id:
            log_context["tenant_id"] = tenant_id
        
        # Add query parameters (sanitized)
        if request.query_params:
            log_context["query_params"] = self._sanitize_data(dict(request.query_params))
        
        # Optionally log request body (sanitized)
        if self.log_request_body:
            try:
                body = await request.body()
                if body:
                    # Restore the body for downstream handlers
                    # Starlette caches body in _body after first read
                    request._body = body
                    # Attempt to decode as JSON for better logging
                    try:
                        body_json = json.loads(body)
                        log_context["request_body"] = self._sanitize_data(body_json)
                    except (json.JSONDecodeError, UnicodeDecodeError):
                        log_context["request_body"] = "<binary or non-JSON data>"
            except Exception:
                pass  # Skip body logging if it fails
        
        logger.info(
            f"→ {request.method} {request.url.path}",
            extra=log_context
        )
    
    def _log_response(
        self,
        request: Request,
        response: Response,
        request_id: str,
        user_id: str | None,
        tenant_id: str | None,
        duration_ms: int,
    ) -> None:
        """
        Log outgoing response details.
        
        Args:
            request: HTTP request
            response: HTTP response
            request_id: Unique request identifier
            user_id: Authenticated user ID (if available)
            tenant_id: Tenant ID (if available)
            duration_ms: Request processing duration in milliseconds
        """
        # Build log context
        log_context = {
            "action": "request_completed",
            "method": request.method,
            "path": request.url.path,
            "status_code": response.status_code,
            "duration_ms": duration_ms,
            "request_id": request_id,
        }
        
        # Add user and tenant context if available
        if user_id:
            log_context["user_id"] = user_id
        if tenant_id:
            log_context["tenant_id"] = tenant_id
        
        # Determine log level based on status code
        if response.status_code >= 500:
            log_level = logging.ERROR
            log_message = f"✗ {request.method} {request.url.path} - {response.status_code} ({duration_ms}ms)"
        elif response.status_code >= 400:
            log_level = logging.WARNING
            log_message = f"⚠ {request.method} {request.url.path} - {response.status_code} ({duration_ms}ms)"
        else:
            log_level = logging.INFO
            log_message = f"✓ {request.method} {request.url.path} - {response.status_code} ({duration_ms}ms)"
        
        logger.log(
            log_level,
            log_message,
            extra=log_context
        )
    
    def _log_exception(
        self,
        request: Request,
        request_id: str,
        user_id: str | None,
        tenant_id: str | None,
        duration_ms: int,
        exception: Exception,
    ) -> None:
        """
        Log exception that occurred during request processing.
        
        Args:
            request: HTTP request
            request_id: Unique request identifier
            user_id: Authenticated user ID (if available)
            tenant_id: Tenant ID (if available)
            duration_ms: Request processing duration before exception
            exception: Exception that occurred
        """
        log_context = {
            "action": "request_exception",
            "method": request.method,
            "path": request.url.path,
            "request_id": request_id,
            "duration_ms": duration_ms,
            "exception_type": type(exception).__name__,
            "exception_message": str(exception),
        }
        
        if user_id:
            log_context["user_id"] = user_id
        if tenant_id:
            log_context["tenant_id"] = tenant_id
        
        logger.error(
            f"✗ {request.method} {request.url.path} - Exception: {type(exception).__name__}",
            extra=log_context,
            exc_info=exception
        )
    
    def _get_user_id(self, request: Request) -> str | None:
        """
        Extract user_id from request state.
        
        Args:
            request: HTTP request
        
        Returns:
            User ID string or None if not authenticated
        """
        # Check if user object is in request state (set by auth middleware)
        if hasattr(request.state, "user"):
            user = request.state.user
            if hasattr(user, "id"):
                return str(user.id)
        
        # Fallback: check for user_id directly in state
        if hasattr(request.state, "user_id"):
            return str(request.state.user_id)
        
        return None
    
    def _get_tenant_id(self, request: Request) -> str | None:
        """
        Extract tenant_id from request state.
        
        Args:
            request: HTTP request
        
        Returns:
            Tenant ID string or None if not available
        """
        # Check if tenant_id is in request state (set by tenant middleware)
        if hasattr(request.state, "tenant_id"):
            return str(request.state.tenant_id)
        
        # Fallback: check if user has tenant_id
        if hasattr(request.state, "user"):
            user = request.state.user
            if hasattr(user, "tenant_id"):
                return str(user.tenant_id)
        
        return None
    
    def _sanitize_data(self, data: Any) -> Any:
        """
        Recursively sanitize sensitive data from dictionaries, lists, and strings.
        
        This method replaces sensitive values with "***REDACTED***" to prevent
        passwords, tokens, and secrets from appearing in logs.
        
        Args:
            data: Data to sanitize (dict, list, str, or other)
        
        Returns:
            Sanitized data with sensitive values redacted
        
        Requirements: 15.10
        """
        if isinstance(data, dict):
            return {
                key: self._sanitize_value(key, value)
                for key, value in data.items()
            }
        elif isinstance(data, list):
            return [self._sanitize_data(item) for item in data]
        elif isinstance(data, str):
            return self._sanitize_string(data)
        else:
            return data
    
    def _sanitize_value(self, key: str, value: Any) -> Any:
        """
        Sanitize a single key-value pair.
        
        Args:
            key: Dictionary key
            value: Dictionary value
        
        Returns:
            Sanitized value or "***REDACTED***" if key is sensitive and value is a leaf (not dict/list)
        """
        # Check if key matches any sensitive pattern
        key_lower = key.lower()
        is_sensitive_key = any(pattern in key_lower for pattern in self.SENSITIVE_PATTERNS)
        
        # If key is sensitive AND value is a leaf (string, number, etc.), redact it
        # If key is sensitive but value is a container (dict, list), recurse into it
        if is_sensitive_key and not isinstance(value, (dict, list)):
            return "***REDACTED***"
        
        # Recursively sanitize nested structures (even if key is sensitive but value is container)
        return self._sanitize_data(value)
    
    def _sanitize_string(self, text: str) -> str:
        """
        Sanitize sensitive patterns from strings.
        
        This handles cases where sensitive data might appear in string values
        (e.g., "Bearer token123" in headers).
        
        Args:
            text: String to sanitize
        
        Returns:
            Sanitized string with sensitive patterns redacted
        """
        # Redact Bearer tokens
        text = re.sub(
            r'Bearer\s+[A-Za-z0-9\-._~+/]+=*',
            'Bearer ***REDACTED***',
            text,
            flags=re.IGNORECASE
        )
        
        # Redact JWT tokens (three base64 segments separated by dots)
        text = re.sub(
            r'eyJ[A-Za-z0-9\-._~+/]+=*\.eyJ[A-Za-z0-9\-._~+/]+=*\.[A-Za-z0-9\-._~+/]+=*',
            '***REDACTED_JWT***',
            text
        )
        
        # Redact API keys (common patterns)
        text = re.sub(
            r'[A-Za-z0-9]{32,}',  # Long alphanumeric strings (likely API keys)
            '***REDACTED_KEY***',
            text
        )
        
        return text


def create_logging_middleware(
    log_request_body: bool = False,
    log_response_body: bool = False,
    metrics_recorder: Optional[Any] = None,
) -> RequestResponseLoggingMiddleware:
    """
    Factory function to create logging middleware with custom configuration.
    
    Args:
        log_request_body: Whether to log request bodies (default: False for security)
        log_response_body: Whether to log response bodies (default: False for performance)
        metrics_recorder: Optional metrics recorder instance for recording request metrics
    
    Returns:
        Configured RequestResponseLoggingMiddleware instance
    
    Example:
        ```python
        from fastapi import FastAPI
        from presentation.middleware.logging_middleware import create_logging_middleware
        
        app = FastAPI()
        
        # Add logging middleware
        app.add_middleware(
            RequestResponseLoggingMiddleware,
            log_request_body=False,  # Don't log request bodies for security
            log_response_body=False,  # Don't log response bodies for performance
            metrics_recorder=metrics,  # Optional metrics recorder
        )
        ```
    """
    return RequestResponseLoggingMiddleware(
        app=None,  # Will be set by FastAPI
        log_request_body=log_request_body,
        log_response_body=log_response_body,
        metrics_recorder=metrics_recorder,
    )
