"""Analytics API schemas."""
from .analytics_schemas import (
    ExecutionsByDayResponse,
    SuccessRateResponse,
    AverageDurationResponse,
    TopWorkflowsResponse,
    FailuresByNodeTypeResponse,
    AnalyticsQueryParams,
)

__all__ = [
    "ExecutionsByDayResponse",
    "SuccessRateResponse",
    "AverageDurationResponse",
    "TopWorkflowsResponse",
    "FailuresByNodeTypeResponse",
    "AnalyticsQueryParams",
]
