"""Scheduled Job entity for cron-based workflow execution."""
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Optional
from uuid import UUID, uuid4


class JobStatus(str, Enum):
    """Status of a scheduled job."""
    ACTIVE = "active"
    PAUSED = "paused"
    DISABLED = "disabled"
    COMPLETED = "completed"  # For one-time jobs


class TriggerType(str, Enum):
    """Type of job trigger."""
    CRON = "cron"           # Standard cron expression
    INTERVAL = "interval"   # Every X minutes/hours/days
    DATE = "date"          # One-time at specific datetime


@dataclass
class ScheduledJob:
    """
    Entity representing a scheduled workflow execution.
    
    Supports cron expressions, intervals, and one-time execution.
    """
    id: UUID = field(default_factory=uuid4)
    workflow_id: UUID = field(default_factory=uuid4)
    tenant_id: str = ""
    created_by: str = ""
    
    name: str = ""
    description: str = ""
    
    # Trigger configuration
    trigger_type: TriggerType = TriggerType.CRON
    cron_expression: str = ""  # e.g., "0 9 * * MON" (9 AM every Monday)
    interval_minutes: Optional[int] = None  # For interval triggers
    next_run_time: Optional[datetime] = None
    
    status: JobStatus = JobStatus.ACTIVE
    
    # Execution limits
    max_executions: Optional[int] = None  # None = unlimited
    execution_count: int = 0
    
    # Metadata
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    last_execution_at: Optional[datetime] = None
    last_execution_id: Optional[UUID] = None
    
    def record_execution(self, execution_id: UUID) -> None:
        """Record a successful execution."""
        now = datetime.now(timezone.utc)
        self.last_execution_at = now
        self.last_execution_id = execution_id
        self.execution_count += 1
        self.updated_at = now
        
        # Check if job should be completed (one-time) or disabled
        if self.trigger_type == TriggerType.DATE:
            self.status = JobStatus.COMPLETED
        elif self.max_executions and self.execution_count >= self.max_executions:
            self.status = JobStatus.DISABLED
    
    def pause(self) -> None:
        """Pause the job."""
        self.status = JobStatus.PAUSED
        self.updated_at = datetime.now(timezone.utc)
    
    def resume(self) -> None:
        """Resume the job."""
        self.status = JobStatus.ACTIVE
        self.updated_at = datetime.now(timezone.utc)
    
    def disable(self) -> None:
        """Disable the job permanently."""
        self.status = JobStatus.DISABLED
        self.updated_at = datetime.now(timezone.utc)
    
    @classmethod
    def create(
        cls,
        workflow_id: UUID,
        tenant_id: str,
        created_by: str,
        name: str,
        trigger_type: TriggerType,
        cron_expression: str = "",
        interval_minutes: Optional[int] = None,
        description: str = "",
        max_executions: Optional[int] = None,
    ) -> "ScheduledJob":
        """Factory method to create a new scheduled job."""
        return cls(
            workflow_id=workflow_id,
            tenant_id=tenant_id,
            created_by=created_by,
            name=name,
            description=description,
            trigger_type=trigger_type,
            cron_expression=cron_expression,
            interval_minutes=interval_minutes,
            max_executions=max_executions,
        )
