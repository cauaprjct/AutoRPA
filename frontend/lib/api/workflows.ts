/**
 * Workflow API service
 *
 * Provides CRUD operations for workflows using the configured axios client.
 */

import apiClient from './client';

export interface WorkflowNode {
  id: string;
  type: string;
  position: { x: number; y: number };
  data: Record<string, unknown>;
}

export interface WorkflowEdge {
  id: string;
  source: string;
  target: string;
  sourceHandle?: string;
  targetHandle?: string;
}

export interface Workflow {
  id: string;
  tenant_id: string;
  name: string;
  description?: string;
  status: 'draft' | 'active' | 'archived';
  is_active: boolean;
  nodes: WorkflowNode[];
  edges: WorkflowEdge[];
  created_by?: string;
  created_at: string;
  updated_at: string;
}

export interface CreateWorkflowRequest {
  name: string;
  description?: string;
  nodes: WorkflowNode[];
  edges: WorkflowEdge[];
}

export interface UpdateWorkflowRequest {
  name?: string;
  description?: string;
  nodes?: WorkflowNode[];
  edges?: WorkflowEdge[];
  status?: 'draft' | 'active' | 'archived';
}

export interface WorkflowListResponse {
  items: Workflow[];
  total: number;
}

/**
 * Create a new workflow
 */
export const createWorkflow = async (
  data: CreateWorkflowRequest
): Promise<Workflow> => {
  const response = await apiClient.post<Workflow>('/workflows', data);
  return response.data;
};

/**
 * List all workflows for current tenant
 */
export const listWorkflows = async (): Promise<WorkflowListResponse> => {
  const response = await apiClient.get<WorkflowListResponse>('/workflows');
  return response.data;
};

/**
 * Get a workflow by ID
 */
export const getWorkflow = async (id: string): Promise<Workflow> => {
  const response = await apiClient.get<Workflow>(`/workflows/${id}`);
  return response.data;
};

/**
 * Update an existing workflow
 */
export const updateWorkflow = async (
  id: string,
  data: UpdateWorkflowRequest
): Promise<Workflow> => {
  const response = await apiClient.patch<Workflow>(`/workflows/${id}`, data);
  return response.data;
};

/**
 * Delete a workflow
 */
export const deleteWorkflow = async (id: string): Promise<void> => {
  await apiClient.delete(`/workflows/${id}`);
};
