"""
Logging infrastructure module for structured JSON logging.

This module provides:
- JSON formatter for structured logs
- Context-aware logging with tenant_id, user_id, request_id
- Environment-based log level configuration
- Sensitive data sanitization

Requirements: 15.1, 15.2, 15.3, 15.10
"""

from .formatter import JSONFormatter
from .config import setup_logging, get_logger

__all__ = [
    "JSONFormatter",
    "setup_logging",
    "get_logger",
]
