/**
 * Execution API service
 *
 * Provides CRUD operations for workflow executions.
 */

import apiClient from './client';

export interface ExecutionStep {
  id: string;
  node_id: string;
  node_type: string;
  status: 'pending' | 'running' | 'completed' | 'failed';
  input_data: Record<string, unknown>;
  output_data: Record<string, unknown>;
  error_message?: string;
  screenshot_url?: string;
  started_at?: string;
  completed_at?: string;
  order_index: number;
  created_at: string;
}

export interface Execution {
  id: string;
  workflow_id: string;
  tenant_id: string;
  status: 'pending' | 'running' | 'completed' | 'failed' | 'cancelled';
  started_at?: string;
  completed_at?: string;
  error_message?: string;
  output_data: Record<string, unknown>;
  created_by?: string;
  created_at: string;
  updated_at: string;
  steps: ExecutionStep[];
}

export interface ExecutionListItem {
  id: string;
  workflow_id: string;
  status: string;
  started_at?: string;
  completed_at?: string;
  created_at: string;
  updated_at: string;
  step_count: number;
  completed_steps: number;
}

export async function createExecution(workflowId: string): Promise<Execution> {
  const response = await apiClient.post('/executions', { workflow_id: workflowId });
  return response.data;
}

export async function listExecutions(workflowId?: string): Promise<ExecutionListItem[]> {
  const params = workflowId ? { workflow_id: workflowId } : {};
  const response = await apiClient.get('/executions', { params });
  return response.data;
}

export async function getExecution(id: string): Promise<Execution> {
  const response = await apiClient.get(`/executions/${id}`);
  return response.data;
}

export async function runExecution(id: string): Promise<{ message: string; execution_id: string }> {
  const response = await apiClient.post(`/executions/${id}/run`);
  return response.data;
}

export async function cancelExecution(id: string): Promise<{ message: string }> {
  const response = await apiClient.post(`/executions/${id}/cancel`);
  return response.data;
}
