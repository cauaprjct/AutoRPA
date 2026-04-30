"""
JSON Formatter for Structured Logging

Provides a custom JSON formatter that outputs logs in structured JSON format
with automatic inclusion of context fields (tenant_id, user_id, request_id)
and sanitization of sensitive data.

Requirements: 15.1, 15.2, 15.10
"""

import json
import logging
import traceback
from datetime import datetime, timezone
from typing import Any, Dict, Set


class JSONFormatter(logging.Formatter):
    """
    Custom JSON formatter for structured logging.
    
    This formatter converts log records into JSON format with:
    - Standard fields: timestamp, level, logger, message
    - Context fields: tenant_id, user_id, request_id (if present)
    - Exception information with full stack trace
    - Automatic sanitization of sensitive data
    
    Requirements: 15.1, 15.2, 15.10
    """
    
    # Sensitive field patterns to sanitize
    SENSITIVE_KEYS: Set[str] = {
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
        "hashed_password",
    }
    
    def __init__(
        self,
        include_timestamp: bool = True,
        include_level: bool = True,
        include_logger: bool = True,
        sanitize_sensitive: bool = True,
    ):
        """
        Initialize JSON formatter.
        
        Args:
            include_timestamp: Include timestamp in log output
            include_level: Include log level in log output
            include_logger: Include logger name in log output
            sanitize_sensitive: Sanitize sensitive data from logs
        """
        super().__init__()
        self.include_timestamp = include_timestamp
        self.include_level = include_level
        self.include_logger = include_logger
        self.sanitize_sensitive = sanitize_sensitive
    
    def format(self, record: logging.LogRecord) -> str:
        """
        Format log record as JSON string.
        
        Args:
            record: Log record to format
        
        Returns:
            JSON-formatted log string
        """
        # Build base log data
        log_data: Dict[str, Any] = {}
        
        # Add standard fields
        if self.include_timestamp:
            log_data["timestamp"] = datetime.now(timezone.utc).isoformat() + "Z"
        
        if self.include_level:
            log_data["level"] = record.levelname
        
        if self.include_logger:
            log_data["logger"] = record.name
        
        # Add message
        log_data["message"] = record.getMessage()
        
        # Add source location (file, line, function)
        log_data["source"] = {
            "file": record.pathname,
            "line": record.lineno,
            "function": record.funcName,
        }
        
        # Add context fields from extra attributes
        context_fields = [
            "tenant_id",
            "user_id",
            "request_id",
            "action",
            "resource_id",
            "resource_type",
            "method",
            "path",
            "status_code",
            "duration_ms",
            "client_host",
            "user_agent",
        ]
        
        for field in context_fields:
            if hasattr(record, field):
                value = getattr(record, field)
                if value is not None:
                    log_data[field] = value
        
        # Add any additional extra fields
        if hasattr(record, "__dict__"):
            for key, value in record.__dict__.items():
                # Skip internal fields and already processed fields
                if (
                    not key.startswith("_")
                    and key not in log_data
                    and key not in ["name", "msg", "args", "created", "filename", 
                                   "funcName", "levelname", "levelno", "lineno", 
                                   "module", "msecs", "pathname", "process", 
                                   "processName", "relativeCreated", "thread", 
                                   "threadName", "exc_info", "exc_text", "stack_info",
                                   "getMessage", "message"]
                ):
                    log_data[key] = value
        
        # Add exception information if present
        if record.exc_info:
            log_data["exception"] = {
                "type": record.exc_info[0].__name__ if record.exc_info[0] else None,
                "message": str(record.exc_info[1]) if record.exc_info[1] else None,
                "traceback": self._format_exception(record.exc_info),
            }
        
        # Add stack info if present
        if record.stack_info:
            log_data["stack_info"] = record.stack_info
        
        # Sanitize sensitive data if enabled
        if self.sanitize_sensitive:
            log_data = self._sanitize_data(log_data)
        
        # Convert to JSON string
        try:
            return json.dumps(log_data, default=str, ensure_ascii=False)
        except (TypeError, ValueError) as e:
            # Fallback to simple format if JSON serialization fails
            return json.dumps({
                "timestamp": datetime.now(timezone.utc).isoformat() + "Z",
                "level": "ERROR",
                "logger": "JSONFormatter",
                "message": f"Failed to serialize log record: {str(e)}",
                "original_message": str(record.getMessage()),
            })
    
    def _format_exception(self, exc_info: tuple) -> str:
        """
        Format exception information as string.
        
        Args:
            exc_info: Exception info tuple (type, value, traceback)
        
        Returns:
            Formatted exception string with traceback
        """
        if not exc_info:
            return ""
        
        try:
            return "".join(traceback.format_exception(*exc_info))
        except Exception:
            return str(exc_info)
    
    def _sanitize_data(self, data: Any) -> Any:
        """
        Recursively sanitize sensitive data from logs.
        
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
        elif isinstance(data, tuple):
            return tuple(self._sanitize_data(item) for item in data)
        else:
            return data
    
    def _sanitize_value(self, key: str, value: Any) -> Any:
        """
        Sanitize a single key-value pair.
        
        Args:
            key: Dictionary key
            value: Dictionary value
        
        Returns:
            Sanitized value or "***REDACTED***" if key is sensitive
        """
        # Check if key matches any sensitive pattern
        key_lower = key.lower()
        is_sensitive_key = any(
            sensitive_key in key_lower 
            for sensitive_key in self.SENSITIVE_KEYS
        )
        
        # If key is sensitive AND value is a leaf (not dict/list), redact it
        if is_sensitive_key and not isinstance(value, (dict, list, tuple)):
            return "***REDACTED***"
        
        # Recursively sanitize nested structures
        return self._sanitize_data(value)


class ContextFilter(logging.Filter):
    """
    Logging filter that adds context information to log records.
    
    This filter can be used to add default context fields (like tenant_id, user_id)
    to all log records from a specific logger.
    """
    
    def __init__(
        self,
        tenant_id: str | None = None,
        user_id: str | None = None,
        request_id: str | None = None,
    ):
        """
        Initialize context filter.
        
        Args:
            tenant_id: Default tenant ID to add to all logs
            user_id: Default user ID to add to all logs
            request_id: Default request ID to add to all logs
        """
        super().__init__()
        self.tenant_id = tenant_id
        self.user_id = user_id
        self.request_id = request_id
    
    def filter(self, record: logging.LogRecord) -> bool:
        """
        Add context fields to log record.
        
        Args:
            record: Log record to modify
        
        Returns:
            True to allow the record to be logged
        """
        # Add context fields if not already present
        if self.tenant_id and not hasattr(record, "tenant_id"):
            record.tenant_id = self.tenant_id
        
        if self.user_id and not hasattr(record, "user_id"):
            record.user_id = self.user_id
        
        if self.request_id and not hasattr(record, "request_id"):
            record.request_id = self.request_id
        
        return True
