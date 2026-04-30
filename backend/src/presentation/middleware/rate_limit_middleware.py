"""Rate limiting middleware using sliding window per client IP."""
import time
from collections import defaultdict, deque
from typing import Deque, Dict
from threading import Lock

from fastapi import Request, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Sliding-window rate limiting per client IP and route prefix.

    Defaults:
        - Auth endpoints (/auth/login, /auth/register, /auth/refresh): 10 req/min
        - All other endpoints: 60 req/min

    Returns 429 Too Many Requests when limit is exceeded.
    Uses in-memory storage (per-process). For multi-instance deployments,
    pair with Redis-backed limiter or rely on Nginx rate limiting.
    """

    def __init__(
        self,
        app,
        default_limit: int = 60,
        default_window_seconds: int = 60,
        auth_limit: int = 10,
        auth_window_seconds: int = 60,
    ):
        super().__init__(app)
        self.default_limit = default_limit
        self.default_window = default_window_seconds
        self.auth_limit = auth_limit
        self.auth_window = auth_window_seconds
        self._buckets: Dict[str, Deque[float]] = defaultdict(deque)
        self._lock = Lock()

    def _get_client_ip(self, request: Request) -> str:
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            return forwarded.split(",")[0].strip()
        return request.client.host if request.client else "unknown"

    def _get_limit_for_path(self, path: str) -> tuple[int, int, str]:
        if path.startswith("/auth/login") or path.startswith("/auth/register") or path.startswith("/auth/refresh"):
            return self.auth_limit, self.auth_window, "auth"
        return self.default_limit, self.default_window, "default"

    def _check_rate_limit(self, key: str, limit: int, window: int) -> tuple[bool, int]:
        now = time.time()
        cutoff = now - window
        with self._lock:
            bucket = self._buckets[key]
            while bucket and bucket[0] < cutoff:
                bucket.popleft()
            if len(bucket) >= limit:
                retry_after = int(bucket[0] + window - now) + 1
                return False, retry_after
            bucket.append(now)
            return True, 0

    async def dispatch(self, request: Request, call_next):
        # Skip rate limiting for health/metrics endpoints
        if request.url.path in ("/health", "/metrics", "/metrics/prometheus", "/"):
            return await call_next(request)

        # Skip for WebSocket upgrades (handled separately)
        if request.url.path.startswith("/ws/"):
            return await call_next(request)

        client_ip = self._get_client_ip(request)
        limit, window, scope = self._get_limit_for_path(request.url.path)
        key = f"{scope}:{client_ip}"

        allowed, retry_after = self._check_rate_limit(key, limit, window)
        if not allowed:
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={
                    "detail": f"Rate limit exceeded. Try again in {retry_after} seconds.",
                    "scope": scope,
                    "limit": limit,
                    "window_seconds": window,
                },
                headers={"Retry-After": str(retry_after)},
            )

        response = await call_next(request)
        return response
