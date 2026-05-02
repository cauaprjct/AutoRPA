"""Execution Queue - In-memory async queue with concurrency control."""
import asyncio
import logging
from dataclasses import dataclass
from typing import Optional
from uuid import UUID

from ...infrastructure.services.playwright_executor import PlaywrightExecutor
from ...domain.repositories.execution_repository import ExecutionRepository
from ...domain.entities.execution import ExecutionRun
from .....infrastructure.config.settings import settings
from ....ai_agents.infrastructure.services.ai_agent_service import AIAgentService

logger = logging.getLogger(__name__)


@dataclass
class ExecutionJob:
    """Job to execute a workflow run."""
    execution: ExecutionRun
    workflow_data: dict
    retry_count: int = 0
    max_retries: int = 3


class ExecutionQueue:
    """
    In-memory execution queue with concurrency control and retry logic.

    Uses asyncio.Queue for job buffering and asyncio.Semaphore for
    limiting concurrent executions. Provides graceful shutdown and
    automatic retry with exponential backoff.
    """

    def __init__(self, execution_repository: ExecutionRepository, ai_service: Optional[AIAgentService] = None):
        self._repository = execution_repository
        self._queue: asyncio.Queue[ExecutionJob] = asyncio.Queue()
        self._semaphore = asyncio.Semaphore(settings.max_concurrent_executions)
        self._shutdown_event = asyncio.Event()
        self._workers: list[asyncio.Task] = []
        self._executor = PlaywrightExecutor(execution_repository, ai_service=ai_service)
        self._started = False

    async def start(self, num_workers: int = 2) -> None:
        """Start background worker tasks to process jobs."""
        if self._started:
            return
        self._started = True
        self._shutdown_event.clear()
        for i in range(num_workers):
            task = asyncio.create_task(
                self._worker_loop(f"worker-{i}"),
                name=f"execution-worker-{i}"
            )
            self._workers.append(task)
        logger.info(f"Execution queue started with {num_workers} workers")

    async def shutdown(self, timeout: float = 30.0) -> None:
        """Gracefully shutdown the queue and cancel pending workers."""
        logger.info("Shutting down execution queue...")
        self._shutdown_event.set()

        # Cancel all worker tasks
        for worker in self._workers:
            worker.cancel()

        # Wait for workers to finish with timeout
        if self._workers:
            done, pending = await asyncio.wait(
                self._workers,
                timeout=timeout,
                return_when=asyncio.ALL_COMPLETED,
            )
            for task in pending:
                task.cancel()
                try:
                    await task
                except asyncio.CancelledError:
                    pass

        self._workers.clear()
        self._started = False
        logger.info("Execution queue shutdown complete")

    async def submit(self, execution: ExecutionRun, workflow_data: dict) -> None:
        """Submit a job to the queue."""
        job = ExecutionJob(execution=execution, workflow_data=workflow_data)
        await self._queue.put(job)
        logger.info(
            f"Execution {execution.id} submitted to queue",
            extra={"execution_id": str(execution.id)},
        )

    async def _worker_loop(self, worker_name: str) -> None:
        """Worker loop that continuously processes jobs from the queue."""
        logger.info(f"Worker {worker_name} started")
        while not self._shutdown_event.is_set():
            try:
                # Wait for job with timeout to check shutdown periodically
                job = await asyncio.wait_for(
                    self._queue.get(),
                    timeout=1.0,
                )
            except asyncio.TimeoutError:
                continue

            try:
                await self._process_job(job)
            except Exception as e:
                logger.exception(f"Worker {worker_name} failed to process job", exc_info=e)
            finally:
                self._queue.task_done()

        logger.info(f"Worker {worker_name} stopped")

    async def _process_job(self, job: ExecutionJob) -> None:
        """Process a single execution job with concurrency control and retry."""
        async with self._semaphore:
            execution_id = str(job.execution.id)
            logger.info(
                f"Processing execution {execution_id} (attempt {job.retry_count + 1}/{job.max_retries + 1})"
            )

            try:
                await asyncio.wait_for(
                    self._executor.execute(job.execution, job.workflow_data),
                    timeout=settings.execution_timeout_seconds,
                )
                logger.info(f"Execution {execution_id} completed successfully")
            except asyncio.TimeoutError:
                logger.error(f"Execution {execution_id} timed out after {settings.execution_timeout_seconds}s")
                job.execution.fail(f"Execution timed out after {settings.execution_timeout_seconds} seconds")
                await self._repository.update(job.execution)
                await self._retry_or_fail(job)
            except Exception as e:
                logger.exception(f"Execution {execution_id} failed", exc_info=e)
                await self._retry_or_fail(job)

    async def _retry_or_fail(self, job: ExecutionJob) -> None:
        """Retry the job with exponential backoff or mark as permanently failed."""
        if job.retry_count < job.max_retries:
            job.retry_count += 1
            backoff = 2 ** job.retry_count  # Exponential backoff: 2s, 4s, 8s
            logger.info(
                f"Retrying execution {job.execution.id} in {backoff}s (attempt {job.retry_count + 1}/{job.max_retries + 1})"
            )
            await asyncio.sleep(backoff)
            await self._queue.put(job)
        else:
            logger.error(
                f"Execution {job.execution.id} permanently failed after {job.max_retries + 1} attempts"
            )
            if job.execution.status not in ("completed", "failed", "cancelled"):
                job.execution.fail("Execution failed after maximum retries")
                await self._repository.update(job.execution)


# Singleton instance (initialized on first use)
_queue_instance: Optional[ExecutionQueue] = None


def get_execution_queue(execution_repository: ExecutionRepository, ai_service: Optional[AIAgentService] = None) -> ExecutionQueue:
    """Get or create the singleton execution queue instance."""
    global _queue_instance
    if _queue_instance is None:
        _queue_instance = ExecutionQueue(execution_repository, ai_service=ai_service)
    return _queue_instance
