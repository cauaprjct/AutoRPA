"""
Logging Configuration Module

Provides centralized logging configuration with:
- Environment-based log level configuration (DEBUG for dev, INFO for prod)
- JSON formatter for structured logs
- Console and file handlers
- Context-aware logging

Requirements: 15.1, 15.2, 15.3, 15.10
"""

import logging
import sys
from pathlib import Path
from typing import Optional

from .formatter import JSONFormatter, ContextFilter


# Global flag to track if logging has been configured
_logging_configured = False


def setup_logging(
    log_level: str = "INFO",
    log_to_file: bool = False,
    log_file_path: Optional[str] = None,
    json_format: bool = True,
) -> None:
    """
    Setup structured JSON logging for the application.
    
    This function configures the root logger with:
    - JSON formatter for structured logs (or plain text for development)
    - Console handler for stdout
    - Optional file handler for persistent logs
    - Environment-based log level (DEBUG for development, INFO for production)
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_to_file: Whether to log to file in addition to console
        log_file_path: Path to log file (default: ./logs/app.log)
        json_format: Whether to use JSON format (True) or plain text (False)
    
    Requirements: 15.1, 15.2, 15.3
    """
    global _logging_configured
    
    # Only configure logging once
    if _logging_configured:
        return
    
    # Validate log level
    log_level_upper = log_level.upper()
    valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
    if log_level_upper not in valid_levels:
        log_level_upper = "INFO"
    
    # Get numeric log level
    numeric_level = getattr(logging, log_level_upper)
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(numeric_level)
    
    # Remove existing handlers to avoid duplicates
    root_logger.handlers.clear()
    
    # Create formatter
    if json_format:
        formatter = JSONFormatter(
            include_timestamp=True,
            include_level=True,
            include_logger=True,
            sanitize_sensitive=True,
        )
    else:
        # Plain text formatter for development
        formatter = logging.Formatter(
            fmt="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
    
    # Add console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(numeric_level)
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)
    
    # Add file handler if requested
    if log_to_file:
        if log_file_path is None:
            log_file_path = "./logs/app.log"
        
        # Create logs directory if it doesn't exist
        log_file = Path(log_file_path)
        log_file.parent.mkdir(parents=True, exist_ok=True)
        
        file_handler = logging.FileHandler(log_file_path, encoding="utf-8")
        file_handler.setLevel(numeric_level)
        file_handler.setFormatter(formatter)
        root_logger.addHandler(file_handler)
    
    # Configure third-party loggers
    _configure_third_party_loggers(numeric_level, formatter)
    
    # Mark logging as configured
    _logging_configured = True
    
    # Log configuration complete
    logger = logging.getLogger(__name__)
    logger.info(
        "Logging configured",
        extra={
            "action": "logging_configured",
            "log_level": log_level_upper,
            "json_format": json_format,
            "log_to_file": log_to_file,
        }
    )


def _configure_third_party_loggers(
    log_level: int,
    formatter: logging.Formatter,
) -> None:
    """
    Configure third-party library loggers.
    
    This function configures loggers for common third-party libraries
    to use the same formatter and log level as the application.
    
    Args:
        log_level: Numeric log level
        formatter: Log formatter to use
    """
    # Configure uvicorn loggers
    for logger_name in ["uvicorn", "uvicorn.access", "uvicorn.error"]:
        logger = logging.getLogger(logger_name)
        logger.handlers.clear()
        
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(formatter)
        handler.setLevel(log_level)
        
        logger.addHandler(handler)
        logger.setLevel(log_level)
        logger.propagate = False
    
    # Configure SQLAlchemy logger (reduce verbosity)
    sqlalchemy_logger = logging.getLogger("sqlalchemy")
    sqlalchemy_logger.setLevel(logging.WARNING)
    
    # Configure httpx logger (reduce verbosity)
    httpx_logger = logging.getLogger("httpx")
    httpx_logger.setLevel(logging.WARNING)
    
    # Configure playwright logger (reduce verbosity)
    playwright_logger = logging.getLogger("playwright")
    playwright_logger.setLevel(logging.WARNING)


def get_logger(
    name: str,
    tenant_id: Optional[str] = None,
    user_id: Optional[str] = None,
    request_id: Optional[str] = None,
) -> logging.Logger:
    """
    Get a logger with optional context information.
    
    This function returns a logger that automatically includes context fields
    (tenant_id, user_id, request_id) in all log messages.
    
    Args:
        name: Logger name (typically __name__)
        tenant_id: Tenant ID to include in all logs
        user_id: User ID to include in all logs
        request_id: Request ID to include in all logs
    
    Returns:
        Configured logger instance
    
    Example:
        ```python
        logger = get_logger(__name__, tenant_id="tenant-123", user_id="user-456")
        logger.info("User action", extra={"action": "create_workflow"})
        # Output: {"timestamp": "...", "level": "INFO", "tenant_id": "tenant-123", 
        #          "user_id": "user-456", "message": "User action", "action": "create_workflow"}
        ```
    
    Requirements: 15.1, 15.2
    """
    logger = logging.getLogger(name)
    
    # Add context filter if context is provided
    if tenant_id or user_id or request_id:
        context_filter = ContextFilter(
            tenant_id=tenant_id,
            user_id=user_id,
            request_id=request_id,
        )
        logger.addFilter(context_filter)
    
    return logger


def configure_logging_from_settings() -> None:
    """
    Configure logging using application settings.
    
    This function reads configuration from the Settings object and
    configures logging accordingly. It should be called during application
    startup.
    
    Requirements: 15.1, 15.2, 15.3
    """
    from ..config.settings import settings
    
    # Determine log level based on environment
    # DEBUG for development, INFO for production
    if settings.is_development:
        log_level = "DEBUG"
    else:
        log_level = settings.log_level
    
    # Use JSON format in production, plain text in development (optional)
    json_format = not settings.is_development
    
    # Setup logging
    setup_logging(
        log_level=log_level,
        log_to_file=settings.is_production,  # Log to file in production
        log_file_path="./logs/app.log",
        json_format=json_format,
    )


def log_with_context(
    logger: logging.Logger,
    level: int,
    message: str,
    tenant_id: Optional[str] = None,
    user_id: Optional[str] = None,
    request_id: Optional[str] = None,
    **kwargs,
) -> None:
    """
    Log a message with context information.
    
    This is a convenience function for logging with context fields.
    
    Args:
        logger: Logger instance
        level: Log level (logging.DEBUG, logging.INFO, etc.)
        message: Log message
        tenant_id: Tenant ID
        user_id: User ID
        request_id: Request ID
        **kwargs: Additional fields to include in log
    
    Example:
        ```python
        logger = logging.getLogger(__name__)
        log_with_context(
            logger,
            logging.INFO,
            "Workflow created",
            tenant_id="tenant-123",
            user_id="user-456",
            action="create_workflow",
            workflow_id="workflow-789",
        )
        ```
    
    Requirements: 15.1, 15.2
    """
    extra = kwargs.copy()
    
    if tenant_id:
        extra["tenant_id"] = tenant_id
    if user_id:
        extra["user_id"] = user_id
    if request_id:
        extra["request_id"] = request_id
    
    logger.log(level, message, extra=extra)
