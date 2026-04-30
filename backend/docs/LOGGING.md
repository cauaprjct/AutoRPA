# Logging Documentation

## Overview

AutoRPA Studio uses structured JSON logging for all application logs. This provides:
- **Structured data**: Logs are in JSON format for easy parsing and analysis
- **Context awareness**: Automatic inclusion of tenant_id, user_id, request_id
- **Environment-based configuration**: DEBUG for development, INFO for production
- **Sensitive data sanitization**: Automatic redaction of passwords, tokens, secrets
- **Centralized configuration**: Single source of truth for logging setup

## Requirements

This logging system fulfills the following requirements:
- **15.1**: Structured JSON logging
- **15.2**: Context fields (tenant_id, user_id, request_id)
- **15.3**: Environment-based log levels
- **15.10**: Sensitive data sanitization

## Configuration

### Environment Variables

Configure logging via environment variables in `.env`:

```bash
# Environment (affects default log level)
ENVIRONMENT=development  # or staging, production

# Log Level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
LOG_LEVEL=INFO
```

### Log Levels by Environment

- **Development**: `DEBUG` (most verbose, includes all debug information)
- **Staging**: `INFO` (standard operational information)
- **Production**: `INFO` (standard operational information)

You can override the default by setting `LOG_LEVEL` explicitly.

## Log Format

### JSON Format (Production)

In production, logs are output in JSON format:

```json
{
  "timestamp": "2024-01-15T10:30:45.123456Z",
  "level": "INFO",
  "logger": "src.features.workflows.application.use_cases.create_workflow",
  "message": "Workflow created successfully",
  "source": {
    "file": "/app/src/features/workflows/application/use_cases/create_workflow.py",
    "line": 45,
    "function": "execute"
  },
  "tenant_id": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
  "request_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "action": "create_workflow",
  "workflow_id": "9f8e7d6c-5b4a-3210-fedc-ba9876543210"
}
```

### Plain Text Format (Development)

In development, logs use plain text for readability:

```
2024-01-15 10:30:45 - src.features.workflows - INFO - Workflow created successfully
```

## Usage

### Basic Logging

```python
import logging

logger = logging.getLogger(__name__)

# Simple log message
logger.info("User logged in")

# Log with extra context
logger.info(
    "Workflow created",
    extra={
        "action": "create_workflow",
        "workflow_id": "workflow-123",
        "workflow_name": "Invoice Processing"
    }
)

# Log with exception
try:
    # Some operation
    pass
except Exception as e:
    logger.error(
        "Failed to create workflow",
        extra={"action": "create_workflow_failed"},
        exc_info=e
    )
```

### Context-Aware Logging

Use the `get_logger` function to create a logger with automatic context:

```python
from infrastructure.logging import get_logger

# Create logger with context
logger = get_logger(
    __name__,
    tenant_id="tenant-123",
    user_id="user-456",
    request_id="req-789"
)

# All logs from this logger will include the context
logger.info("Processing workflow")
# Output includes: tenant_id="tenant-123", user_id="user-456", request_id="req-789"
```

### Logging in Use Cases

```python
from infrastructure.logging import get_logger

class CreateWorkflowUseCase:
    def __init__(self, workflow_repository):
        self.workflow_repository = workflow_repository
        self.logger = get_logger(__name__)
    
    async def execute(self, dto, user_id, tenant_id):
        # Log with context
        self.logger.info(
            "Creating workflow",
            extra={
                "action": "create_workflow_start",
                "tenant_id": tenant_id,
                "user_id": user_id,
                "workflow_name": dto.name,
            }
        )
        
        try:
            workflow = await self.workflow_repository.create(...)
            
            self.logger.info(
                "Workflow created successfully",
                extra={
                    "action": "create_workflow_success",
                    "tenant_id": tenant_id,
                    "user_id": user_id,
                    "workflow_id": str(workflow.id),
                }
            )
            
            return workflow
        
        except Exception as e:
            self.logger.error(
                "Failed to create workflow",
                extra={
                    "action": "create_workflow_failed",
                    "tenant_id": tenant_id,
                    "user_id": user_id,
                    "error": str(e),
                },
                exc_info=e
            )
            raise
```

### Logging in API Endpoints

Request/response logging is handled automatically by middleware. You only need to log business logic:

```python
from fastapi import APIRouter, Depends
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/workflows")
async def create_workflow(
    data: CreateWorkflowRequest,
    current_user: User = Depends(get_current_user),
):
    logger.info(
        "Workflow creation requested",
        extra={
            "action": "workflow_creation_requested",
            "tenant_id": str(current_user.tenant_id),
            "user_id": str(current_user.id),
            "workflow_name": data.name,
        }
    )
    
    # Business logic...
    
    return response
```

## Context Fields

The following context fields are automatically included when available:

### Standard Fields
- `timestamp`: ISO 8601 timestamp with timezone
- `level`: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
- `logger`: Logger name (typically module path)
- `message`: Log message
- `source`: Source location (file, line, function)

### Context Fields
- `tenant_id`: Tenant identifier (from JWT token)
- `user_id`: User identifier (from JWT token)
- `request_id`: Unique request identifier (generated per request)

### Action Fields
- `action`: Action being performed (e.g., "create_workflow", "login_success")
- `resource_id`: ID of resource being acted upon
- `resource_type`: Type of resource (e.g., "workflow", "execution")

### HTTP Fields (from middleware)
- `method`: HTTP method (GET, POST, etc.)
- `path`: Request path
- `status_code`: Response status code
- `duration_ms`: Request duration in milliseconds
- `client_host`: Client IP address
- `user_agent`: Client user agent

### Exception Fields
- `exception.type`: Exception class name
- `exception.message`: Exception message
- `exception.traceback`: Full stack trace

## Sensitive Data Sanitization

The logging system automatically sanitizes sensitive data to prevent leaking credentials:

### Sanitized Fields

Any field containing these keywords will be redacted:
- `password`
- `token`
- `secret`
- `authorization`
- `api_key`
- `access_token`
- `refresh_token`
- `jwt`
- `bearer`
- `credential`
- `private_key`
- `client_secret`
- `hashed_password`

### Example

```python
logger.info(
    "User authenticated",
    extra={
        "user_id": "user-123",
        "password": "secret123",  # Will be redacted
        "access_token": "eyJ...",  # Will be redacted
    }
)

# Output:
# {
#   "user_id": "user-123",
#   "password": "***REDACTED***",
#   "access_token": "***REDACTED***"
# }
```

## Log Levels

### DEBUG
- Most verbose level
- Includes detailed debugging information
- Use for development and troubleshooting
- **Example**: Variable values, function entry/exit, detailed state

```python
logger.debug(
    "Processing node",
    extra={
        "node_id": "node-123",
        "node_type": "click",
        "properties": {...}
    }
)
```

### INFO
- Standard operational information
- Use for normal application flow
- **Example**: User actions, workflow execution, API requests

```python
logger.info(
    "Workflow execution started",
    extra={
        "execution_id": "exec-123",
        "workflow_id": "workflow-456"
    }
)
```

### WARNING
- Potentially harmful situations
- Application can continue but something unexpected happened
- **Example**: Deprecated API usage, fallback behavior, retry attempts

```python
logger.warning(
    "Node execution failed, retrying",
    extra={
        "node_id": "node-123",
        "retry_count": 1,
        "max_retries": 3
    }
)
```

### ERROR
- Error events that might still allow the application to continue
- **Example**: Failed operations, caught exceptions, validation errors

```python
logger.error(
    "Failed to execute workflow",
    extra={
        "execution_id": "exec-123",
        "error": str(e)
    },
    exc_info=e
)
```

### CRITICAL
- Very severe error events that might cause the application to abort
- **Example**: Database connection lost, critical service unavailable

```python
logger.critical(
    "Database connection lost",
    extra={
        "database_url": "postgresql://...",
        "error": str(e)
    },
    exc_info=e
)
```

## Best Practices

### 1. Use Structured Logging

Always use the `extra` parameter for structured data:

```python
# ✅ Good
logger.info(
    "Workflow created",
    extra={
        "action": "create_workflow",
        "workflow_id": "workflow-123",
        "tenant_id": "tenant-456"
    }
)

# ❌ Bad
logger.info(f"Workflow workflow-123 created for tenant tenant-456")
```

### 2. Include Action Field

Always include an `action` field to categorize log entries:

```python
logger.info(
    "User logged in",
    extra={
        "action": "login_success",
        "user_id": "user-123"
    }
)
```

### 3. Log Exceptions with Context

Always include `exc_info` when logging exceptions:

```python
try:
    # Some operation
    pass
except Exception as e:
    logger.error(
        "Operation failed",
        extra={
            "action": "operation_failed",
            "resource_id": "resource-123"
        },
        exc_info=e  # Include full stack trace
    )
```

### 4. Use Appropriate Log Levels

- `DEBUG`: Detailed information for debugging
- `INFO`: Normal operational events
- `WARNING`: Unexpected but handled situations
- `ERROR`: Errors that need attention
- `CRITICAL`: System-critical failures

### 5. Don't Log Sensitive Data

The system sanitizes known sensitive fields, but be cautious:

```python
# ✅ Good
logger.info(
    "User authenticated",
    extra={
        "user_id": "user-123",
        "email": "user@example.com"
    }
)

# ❌ Bad - even though it will be sanitized, avoid logging sensitive data
logger.info(
    "User authenticated",
    extra={
        "user_id": "user-123",
        "password": "secret123"  # Will be redacted but shouldn't be logged
    }
)
```

### 6. Include Context in Long Operations

For long-running operations, log start and end:

```python
logger.info(
    "Workflow execution started",
    extra={
        "action": "execution_start",
        "execution_id": "exec-123"
    }
)

# ... execution logic ...

logger.info(
    "Workflow execution completed",
    extra={
        "action": "execution_complete",
        "execution_id": "exec-123",
        "duration_ms": 5000,
        "status": "success"
    }
)
```

## Querying Logs

### JSON Logs (Production)

Since logs are in JSON format, you can use tools like `jq` to query them:

```bash
# Find all ERROR logs
cat logs/app.log | jq 'select(.level == "ERROR")'

# Find logs for specific tenant
cat logs/app.log | jq 'select(.tenant_id == "tenant-123")'

# Find logs for specific action
cat logs/app.log | jq 'select(.action == "create_workflow")'

# Find logs with exceptions
cat logs/app.log | jq 'select(.exception != null)'

# Count logs by level
cat logs/app.log | jq -r '.level' | sort | uniq -c
```

### Log Aggregation

For production environments, consider using log aggregation tools:
- **ELK Stack** (Elasticsearch, Logstash, Kibana)
- **Grafana Loki**
- **CloudWatch Logs** (AWS)
- **Stackdriver** (GCP)

## Troubleshooting

### Logs Not Appearing

1. Check log level configuration:
   ```bash
   echo $LOG_LEVEL
   ```

2. Verify logging is configured:
   ```python
   import logging
   logger = logging.getLogger(__name__)
   logger.info("Test log")
   ```

3. Check if handlers are configured:
   ```python
   import logging
   root_logger = logging.getLogger()
   print(root_logger.handlers)
   ```

### Logs Missing Context Fields

Context fields (tenant_id, user_id, request_id) are added by middleware. Ensure:
1. Request goes through authentication middleware
2. Request goes through tenant context middleware
3. You're using the `extra` parameter in log calls

### Performance Issues

If logging impacts performance:
1. Reduce log level (INFO instead of DEBUG)
2. Disable request body logging
3. Use asynchronous log handlers
4. Implement log sampling for high-volume endpoints

## Examples

### Complete Use Case Example

```python
from infrastructure.logging import get_logger
from domain.entities.workflow import Workflow
from application.dtos.workflow_dto import CreateWorkflowDTO

class CreateWorkflowUseCase:
    def __init__(self, workflow_repository):
        self.workflow_repository = workflow_repository
        self.logger = get_logger(__name__)
    
    async def execute(
        self,
        dto: CreateWorkflowDTO,
        user_id: str,
        tenant_id: str
    ) -> Workflow:
        # Log operation start
        self.logger.info(
            "Creating workflow",
            extra={
                "action": "create_workflow_start",
                "tenant_id": tenant_id,
                "user_id": user_id,
                "workflow_name": dto.name,
                "node_count": len(dto.nodes),
            }
        )
        
        try:
            # Validate workflow
            self.logger.debug(
                "Validating workflow structure",
                extra={
                    "action": "validate_workflow",
                    "tenant_id": tenant_id,
                    "workflow_name": dto.name,
                }
            )
            
            # Create workflow entity
            workflow = Workflow(...)
            errors = workflow.validate()
            
            if errors:
                self.logger.warning(
                    "Workflow validation failed",
                    extra={
                        "action": "validation_failed",
                        "tenant_id": tenant_id,
                        "user_id": user_id,
                        "errors": errors,
                    }
                )
                raise ValidationError(errors)
            
            # Persist workflow
            workflow = await self.workflow_repository.create(workflow)
            
            # Log success
            self.logger.info(
                "Workflow created successfully",
                extra={
                    "action": "create_workflow_success",
                    "tenant_id": tenant_id,
                    "user_id": user_id,
                    "workflow_id": str(workflow.id),
                    "workflow_name": workflow.name,
                }
            )
            
            return workflow
        
        except ValidationError as e:
            # Validation errors are expected, log as warning
            self.logger.warning(
                "Workflow validation failed",
                extra={
                    "action": "create_workflow_validation_failed",
                    "tenant_id": tenant_id,
                    "user_id": user_id,
                    "errors": str(e),
                }
            )
            raise
        
        except Exception as e:
            # Unexpected errors, log as error with full trace
            self.logger.error(
                "Failed to create workflow",
                extra={
                    "action": "create_workflow_failed",
                    "tenant_id": tenant_id,
                    "user_id": user_id,
                    "error_type": type(e).__name__,
                    "error_message": str(e),
                },
                exc_info=e
            )
            raise
```

## Summary

The AutoRPA Studio logging system provides:
- ✅ Structured JSON logging for easy parsing
- ✅ Automatic context inclusion (tenant_id, user_id, request_id)
- ✅ Environment-based log levels (DEBUG for dev, INFO for prod)
- ✅ Sensitive data sanitization
- ✅ Request/response logging via middleware
- ✅ Exception tracking with full stack traces
- ✅ Centralized configuration

For questions or issues, refer to the source code in `backend/src/infrastructure/logging/`.
