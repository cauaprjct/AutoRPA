"""Analytics API router."""
from datetime import date, timedelta
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from .....infrastructure.database.connection import get_db_session
from .....infrastructure.logging import get_logger
from ....auth.presentation.dependencies import get_current_user, get_tenant_id
from ....auth.domain.entities.user import User
from ...infrastructure.repositories import AnalyticsRepositoryImpl
from ..schemas import (
    ExecutionsByDayResponse,
    ExecutionsByDayItem,
    SuccessRateResponse,
    AverageDurationResponse,
    AverageDurationItem,
    TopWorkflowsResponse,
    TopWorkflowItem,
    FailuresByNodeTypeResponse,
    FailuresByNodeTypeItem,
)

logger = get_logger(__name__)

router = APIRouter(
    prefix="/analytics",
    tags=["Analytics"],
    dependencies=[Depends(get_current_user)],
)


@router.get(
    "/executions-by-day",
    response_model=ExecutionsByDayResponse,
    summary="Get executions grouped by day",
    description="Returns execution counts grouped by day for the specified period.",
)
async def get_executions_by_day(
    start_date: date = Query(..., description="Start date (YYYY-MM-DD)"),
    end_date: date = Query(..., description="End date (YYYY-MM-DD)"),
    workflow_id: Optional[UUID] = Query(None, description="Filter by workflow ID"),
    tenant_id: UUID = Depends(get_tenant_id),
    session: AsyncSession = Depends(get_db_session),
):
    """
    Get executions grouped by day.

    Returns daily execution counts including total, completed, failed, and cancelled.
    Useful for trend analysis and monitoring execution patterns over time.
    """
    logger.info(
        "Fetching executions by day",
        extra={
            "tenant_id": str(tenant_id),
            "start_date": str(start_date),
            "end_date": str(end_date),
            "workflow_id": str(workflow_id) if workflow_id else None,
        },
    )

    repo = AnalyticsRepositoryImpl(session)
    metrics = await repo.get_executions_by_day(
        tenant_id=tenant_id,
        start_date=start_date,
        end_date=end_date,
        workflow_id=workflow_id,
    )

    return ExecutionsByDayResponse(
        data=[
            ExecutionsByDayItem(
                date=m.date,
                total=m.total,
                completed=m.completed,
                failed=m.failed,
                cancelled=m.cancelled,
            )
            for m in metrics
        ],
        start_date=start_date,
        end_date=end_date,
        workflow_id=workflow_id,
    )


@router.get(
    "/success-rate",
    response_model=SuccessRateResponse,
    summary="Get success rate metrics",
    description="Returns overall success rate and execution status breakdown.",
)
async def get_success_rate(
    start_date: date = Query(..., description="Start date (YYYY-MM-DD)"),
    end_date: date = Query(..., description="End date (YYYY-MM-DD)"),
    workflow_id: Optional[UUID] = Query(None, description="Filter by workflow ID"),
    tenant_id: UUID = Depends(get_tenant_id),
    session: AsyncSession = Depends(get_db_session),
):
    """
    Get success rate metrics.

    Returns aggregated metrics including total executions, completed, failed,
    cancelled counts, and overall success rate percentage.
    """
    logger.info(
        "Fetching success rate",
        extra={
            "tenant_id": str(tenant_id),
            "start_date": str(start_date),
            "end_date": str(end_date),
            "workflow_id": str(workflow_id) if workflow_id else None,
        },
    )

    repo = AnalyticsRepositoryImpl(session)
    metric = await repo.get_success_rate(
        tenant_id=tenant_id,
        start_date=start_date,
        end_date=end_date,
        workflow_id=workflow_id,
    )

    return SuccessRateResponse(
        total_executions=metric.total_executions,
        completed=metric.completed,
        failed=metric.failed,
        cancelled=metric.cancelled,
        success_rate=metric.success_rate,
        start_date=start_date,
        end_date=end_date,
        workflow_id=workflow_id,
    )


@router.get(
    "/average-duration",
    response_model=AverageDurationResponse,
    summary="Get average execution duration",
    description="Returns average, min, and max execution duration by workflow.",
)
async def get_average_duration(
    start_date: date = Query(..., description="Start date (YYYY-MM-DD)"),
    end_date: date = Query(..., description="End date (YYYY-MM-DD)"),
    workflow_id: Optional[UUID] = Query(None, description="Filter by workflow ID"),
    tenant_id: UUID = Depends(get_tenant_id),
    session: AsyncSession = Depends(get_db_session),
):
    """
    Get average execution duration.

    Returns duration statistics (average, min, max) for each workflow,
    helping identify performance bottlenecks and optimization opportunities.
    """
    logger.info(
        "Fetching average duration",
        extra={
            "tenant_id": str(tenant_id),
            "start_date": str(start_date),
            "end_date": str(end_date),
            "workflow_id": str(workflow_id) if workflow_id else None,
        },
    )

    repo = AnalyticsRepositoryImpl(session)
    metrics = await repo.get_average_duration(
        tenant_id=tenant_id,
        start_date=start_date,
        end_date=end_date,
        workflow_id=workflow_id,
    )

    return AverageDurationResponse(
        data=[
            AverageDurationItem(
                workflow_id=m.workflow_id,
                workflow_name=m.workflow_name,
                avg_duration_seconds=m.avg_duration_seconds,
                min_duration_seconds=m.min_duration_seconds,
                max_duration_seconds=m.max_duration_seconds,
                total_executions=m.total_executions,
            )
            for m in metrics
        ],
        start_date=start_date,
        end_date=end_date,
        workflow_id=workflow_id,
    )


@router.get(
    "/top-workflows",
    response_model=TopWorkflowsResponse,
    summary="Get top executed workflows",
    description="Returns the most frequently executed workflows with success metrics.",
)
async def get_top_workflows(
    start_date: date = Query(..., description="Start date (YYYY-MM-DD)"),
    end_date: date = Query(..., description="End date (YYYY-MM-DD)"),
    limit: int = Query(10, ge=1, le=50, description="Number of workflows to return"),
    tenant_id: UUID = Depends(get_tenant_id),
    session: AsyncSession = Depends(get_db_session),
):
    """
    Get top executed workflows.

    Returns the most frequently executed workflows ranked by execution count,
    including success and failure metrics for each workflow.
    """
    logger.info(
        "Fetching top workflows",
        extra={
            "tenant_id": str(tenant_id),
            "start_date": str(start_date),
            "end_date": str(end_date),
            "limit": limit,
        },
    )

    repo = AnalyticsRepositoryImpl(session)
    metrics = await repo.get_top_workflows(
        tenant_id=tenant_id,
        start_date=start_date,
        end_date=end_date,
        limit=limit,
    )

    return TopWorkflowsResponse(
        data=[
            TopWorkflowItem(
                workflow_id=m.workflow_id,
                workflow_name=m.workflow_name,
                execution_count=m.execution_count,
                success_count=m.success_count,
                failure_count=m.failure_count,
                success_rate=m.success_rate,
            )
            for m in metrics
        ],
        start_date=start_date,
        end_date=end_date,
        limit=limit,
    )


@router.get(
    "/failures-by-node-type",
    response_model=FailuresByNodeTypeResponse,
    summary="Get failures grouped by node type",
    description="Returns failure counts and rates grouped by node type.",
)
async def get_failures_by_node_type(
    start_date: date = Query(..., description="Start date (YYYY-MM-DD)"),
    end_date: date = Query(..., description="End date (YYYY-MM-DD)"),
    workflow_id: Optional[UUID] = Query(None, description="Filter by workflow ID"),
    tenant_id: UUID = Depends(get_tenant_id),
    session: AsyncSession = Depends(get_db_session),
):
    """
    Get failures grouped by node type.

    Returns failure statistics by node type, helping identify which types
    of nodes are most prone to errors and need attention.
    """
    logger.info(
        "Fetching failures by node type",
        extra={
            "tenant_id": str(tenant_id),
            "start_date": str(start_date),
            "end_date": str(end_date),
            "workflow_id": str(workflow_id) if workflow_id else None,
        },
    )

    repo = AnalyticsRepositoryImpl(session)
    metrics = await repo.get_failures_by_node_type(
        tenant_id=tenant_id,
        start_date=start_date,
        end_date=end_date,
        workflow_id=workflow_id,
    )

    return FailuresByNodeTypeResponse(
        data=[
            FailuresByNodeTypeItem(
                node_type=m.node_type,
                failure_count=m.failure_count,
                total_steps=m.total_steps,
                failure_rate=m.failure_rate,
            )
            for m in metrics
        ],
        start_date=start_date,
        end_date=end_date,
        workflow_id=workflow_id,
    )


@router.get(
    "/quick-stats",
    summary="Get quick analytics stats",
    description="Returns quick stats for common time periods (7d, 30d).",
)
async def get_quick_stats(
    period: str = Query("7d", regex="^(7d|30d|90d)$", description="Time period"),
    tenant_id: UUID = Depends(get_tenant_id),
    session: AsyncSession = Depends(get_db_session),
):
    """
    Get quick analytics stats for common periods.

    Convenience endpoint that returns pre-calculated stats for 7, 30, or 90 days.
    """
    period_days = {"7d": 7, "30d": 30, "90d": 90}
    days = period_days[period]

    end_date = date.today()
    start_date = end_date - timedelta(days=days)

    repo = AnalyticsRepositoryImpl(session)

    success_rate = await repo.get_success_rate(
        tenant_id=tenant_id,
        start_date=start_date,
        end_date=end_date,
    )

    top_workflows = await repo.get_top_workflows(
        tenant_id=tenant_id,
        start_date=start_date,
        end_date=end_date,
        limit=5,
    )

    return {
        "period": period,
        "start_date": start_date,
        "end_date": end_date,
        "success_rate": {
            "total_executions": success_rate.total_executions,
            "completed": success_rate.completed,
            "failed": success_rate.failed,
            "success_rate": success_rate.success_rate,
        },
        "top_workflows": [
            {
                "workflow_id": str(w.workflow_id),
                "workflow_name": w.workflow_name,
                "execution_count": w.execution_count,
                "success_rate": w.success_rate,
            }
            for w in top_workflows
        ],
    }
