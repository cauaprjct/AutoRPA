"""APScheduler-based job scheduling service."""
import logging
from typing import Optional, Callable
from uuid import UUID
from datetime import datetime, timezone

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.triggers.date import DateTrigger
from apscheduler.jobstores.memory import MemoryJobStore

from ...domain.entities.scheduled_job import ScheduledJob, TriggerType, JobStatus
from ...domain.repositories.scheduled_job_repository import ScheduledJobRepository

logger = logging.getLogger(__name__)

# Global scheduler instance
_scheduler_instance: Optional[JobSchedulerService] = None


class JobSchedulerService:
    """
    Service for managing scheduled jobs using APScheduler.
    
    Handles cron, interval, and date-based triggers.
    """
    
    def __init__(self, job_repository: ScheduledJobRepository):
        self._repository = job_repository
        self._scheduler = AsyncIOScheduler()
        self._execution_callback: Optional[Callable[[UUID, UUID], None]] = None
        self._started = False
    
    def set_execution_callback(self, callback: Callable[[UUID, UUID], None]) -> None:
        """Set the callback function for job execution."""
        self._execution_callback = callback
    
    async def start(self) -> None:
        """Start the scheduler and load active jobs."""
        if self._started:
            return
        
        self._scheduler.start()
        self._started = True
        
        # Load and schedule all active jobs
        jobs = await self._repository.list_active()
        for job in jobs:
            self._schedule_job(job)
        
        logger.info(f"Scheduler started with {len(jobs)} active jobs")
    
    async def shutdown(self) -> None:
        """Shutdown the scheduler."""
        if not self._started:
            return
        
        self._scheduler.shutdown(wait=False)
        self._started = False
        logger.info("Scheduler shutdown")
    
    async def add_job(self, job: ScheduledJob) -> None:
        """Add a new job to the scheduler."""
        await self._repository.create(job)
        
        if job.status == JobStatus.ACTIVE:
            self._schedule_job(job)
    
    async def update_job(self, job: ScheduledJob) -> None:
        """Update an existing job in the scheduler."""
        await self._repository.update(job)
        
        # Remove old schedule
        self._remove_job_schedule(job.id)
        
        # Re-add if active
        if job.status == JobStatus.ACTIVE:
            self._schedule_job(job)
    
    async def remove_job(self, job_id: UUID) -> None:
        """Remove a job from the scheduler."""
        self._remove_job_schedule(job_id)
        await self._repository.delete(job_id)
    
    def _schedule_job(self, job: ScheduledJob) -> None:
        """Schedule a job with APScheduler."""
        job_id = str(job.id)
        
        try:
            if job.trigger_type == TriggerType.CRON and job.cron_expression:
                # Parse cron expression (5 fields: min hour day month dow)
                parts = job.cron_expression.split()
                if len(parts) == 5:
                    trigger = CronTrigger(
                        minute=parts[0],
                        hour=parts[1],
                        day=parts[2],
                        month=parts[3],
                        day_of_week=parts[4],
                    )
                else:
                    logger.error(f"Invalid cron expression for job {job_id}: {job.cron_expression}")
                    return
            
            elif job.trigger_type == TriggerType.INTERVAL and job.interval_minutes:
                trigger = IntervalTrigger(minutes=job.interval_minutes)
            
            elif job.trigger_type == TriggerType.DATE and job.next_run_time:
                trigger = DateTrigger(run_date=job.next_run_time)
            
            else:
                logger.error(f"Invalid trigger configuration for job {job_id}")
                return
            
            self._scheduler.add_job(
                func=self._execute_job,
                trigger=trigger,
                id=job_id,
                args=[job.id, job.workflow_id],
                replace_existing=True,
                max_instances=1,
            )
            logger.info(f"Scheduled job {job_id} ({job.name}) with {job.trigger_type.value} trigger")
        
        except Exception as e:
            logger.exception(f"Failed to schedule job {job_id}: {e}")
    
    def _remove_job_schedule(self, job_id: UUID) -> None:
        """Remove a job schedule from APScheduler."""
        try:
            self._scheduler.remove_job(str(job_id))
        except Exception:
            pass  # Job may not exist
    
    async def _execute_job(self, job_id: UUID, workflow_id: UUID) -> None:
        """Execute a scheduled job."""
        logger.info(f"Executing scheduled job {job_id} for workflow {workflow_id}")
        
        # Get job to check if still active
        job = await self._repository.get_by_id(job_id)
        if not job or job.status != JobStatus.ACTIVE:
            logger.warning(f"Job {job_id} is not active, skipping execution")
            return
        
        # Execute via callback
        if self._execution_callback:
            try:
                await self._execution_callback(job_id, workflow_id)
                
                # Record execution
                # Note: execution_id will be set by the callback
                job.execution_count += 1
                job.last_execution_at = datetime.now(timezone.utc)
                await self._repository.update(job)
                
                # Check if job should be disabled
                if job.max_executions and job.execution_count >= job.max_executions:
                    job.disable()
                    await self._repository.update(job)
                    self._remove_job_schedule(job_id)
                    logger.info(f"Job {job_id} reached max executions and was disabled")
                
            except Exception as e:
                logger.exception(f"Job {job_id} execution failed: {e}")
        else:
            logger.warning(f"No execution callback set for job {job_id}")


def get_job_scheduler(
    job_repository: Optional[ScheduledJobRepository] = None,
) -> JobSchedulerService:
    """Get or create the singleton scheduler service."""
    global _scheduler_instance
    if _scheduler_instance is None:
        if job_repository is None:
            raise ValueError("Job repository required for first initialization")
        _scheduler_instance = JobSchedulerService(job_repository)
    return _scheduler_instance
