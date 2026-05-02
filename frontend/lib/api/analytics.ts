/**
 * Analytics API Client
 */

import { apiClient } from "./client";

export interface ExecutionsByDayItem {
  date: string;
  total: number;
  completed: number;
  failed: number;
  cancelled: number;
}

export interface ExecutionsByDayResponse {
  data: ExecutionsByDayItem[];
  start_date: string;
  end_date: string;
  workflow_id?: string;
}

export interface SuccessRateResponse {
  total_executions: number;
  completed: number;
  failed: number;
  cancelled: number;
  success_rate: number;
  start_date: string;
  end_date: string;
  workflow_id?: string;
}

export interface AverageDurationItem {
  workflow_id?: string;
  workflow_name?: string;
  avg_duration_seconds: number;
  min_duration_seconds: number;
  max_duration_seconds: number;
  total_executions: number;
}

export interface AverageDurationResponse {
  data: AverageDurationItem[];
  start_date: string;
  end_date: string;
  workflow_id?: string;
}

export interface TopWorkflowItem {
  workflow_id: string;
  workflow_name: string;
  execution_count: number;
  success_count: number;
  failure_count: number;
  success_rate: number;
}

export interface TopWorkflowsResponse {
  data: TopWorkflowItem[];
  start_date: string;
  end_date: string;
  limit: number;
}

export interface FailuresByNodeTypeItem {
  node_type: string;
  failure_count: number;
  total_steps: number;
  failure_rate: number;
}

export interface FailuresByNodeTypeResponse {
  data: FailuresByNodeTypeItem[];
  start_date: string;
  end_date: string;
  workflow_id?: string;
}

export interface QuickStatsResponse {
  period: string;
  start_date: string;
  end_date: string;
  success_rate: {
    total_executions: number;
    completed: number;
    failed: number;
    success_rate: number;
  };
  top_workflows: Array<{
    workflow_id: string;
    workflow_name: string;
    execution_count: number;
    success_rate: number;
  }>;
}

export interface AnalyticsQueryParams {
  start_date: string;
  end_date: string;
  workflow_id?: string;
}

/**
 * Get executions grouped by day
 */
export async function getExecutionsByDay(
  params: AnalyticsQueryParams
): Promise<ExecutionsByDayResponse> {
  const searchParams = new URLSearchParams({
    start_date: params.start_date,
    end_date: params.end_date,
  });
  if (params.workflow_id) {
    searchParams.append("workflow_id", params.workflow_id);
  }

  const response = await apiClient.get<ExecutionsByDayResponse>(
    `/analytics/executions-by-day?${searchParams.toString()}`
  );
  return response.data;
}

/**
 * Get success rate metrics
 */
export async function getSuccessRate(
  params: AnalyticsQueryParams
): Promise<SuccessRateResponse> {
  const searchParams = new URLSearchParams({
    start_date: params.start_date,
    end_date: params.end_date,
  });
  if (params.workflow_id) {
    searchParams.append("workflow_id", params.workflow_id);
  }

  const response = await apiClient.get<SuccessRateResponse>(
    `/analytics/success-rate?${searchParams.toString()}`
  );
  return response.data;
}

/**
 * Get average execution duration
 */
export async function getAverageDuration(
  params: AnalyticsQueryParams
): Promise<AverageDurationResponse> {
  const searchParams = new URLSearchParams({
    start_date: params.start_date,
    end_date: params.end_date,
  });
  if (params.workflow_id) {
    searchParams.append("workflow_id", params.workflow_id);
  }

  const response = await apiClient.get<AverageDurationResponse>(
    `/analytics/average-duration?${searchParams.toString()}`
  );
  return response.data;
}

/**
 * Get top executed workflows
 */
export async function getTopWorkflows(
  params: AnalyticsQueryParams & { limit?: number }
): Promise<TopWorkflowsResponse> {
  const searchParams = new URLSearchParams({
    start_date: params.start_date,
    end_date: params.end_date,
  });
  if (params.limit) {
    searchParams.append("limit", params.limit.toString());
  }

  const response = await apiClient.get<TopWorkflowsResponse>(
    `/analytics/top-workflows?${searchParams.toString()}`
  );
  return response.data;
}

/**
 * Get failures grouped by node type
 */
export async function getFailuresByNodeType(
  params: AnalyticsQueryParams
): Promise<FailuresByNodeTypeResponse> {
  const searchParams = new URLSearchParams({
    start_date: params.start_date,
    end_date: params.end_date,
  });
  if (params.workflow_id) {
    searchParams.append("workflow_id", params.workflow_id);
  }

  const response = await apiClient.get<FailuresByNodeTypeResponse>(
    `/analytics/failures-by-node-type?${searchParams.toString()}`
  );
  return response.data;
}

/**
 * Get quick stats for common periods
 */
export async function getQuickStats(
  period: "7d" | "30d" | "90d" = "7d"
): Promise<QuickStatsResponse> {
  const response = await apiClient.get<QuickStatsResponse>(
    `/analytics/quick-stats?period=${period}`
  );
  return response.data;
}
