"""Presentation layer middleware."""

from .auth_middleware import (
    get_current_user,
    require_role,
    require_permission,
    CurrentUser,
    AdminUser,
    DeveloperUser,
)
from .tenant_middleware import (
    TenantContextMiddleware,
    get_tenant_id_from_request,
    require_tenant_context,
    TenantAwareSession,
    create_tenant_filter,
    get_tenant_aware_session,
)
from .logging_middleware import (
    RequestResponseLoggingMiddleware,
    create_logging_middleware,
)
from .rate_limit_middleware import RateLimitMiddleware

__all__ = [
    # Auth middleware
    "get_current_user",
    "require_role",
    "require_permission",
    "CurrentUser",
    "AdminUser",
    "DeveloperUser",
    # Tenant middleware
    "TenantContextMiddleware",
    "get_tenant_id_from_request",
    "require_tenant_context",
    "TenantAwareSession",
    "create_tenant_filter",
    "get_tenant_aware_session",
    # Logging middleware
    "RequestResponseLoggingMiddleware",
    "create_logging_middleware",
    # Rate limiting
    "RateLimitMiddleware",
]
