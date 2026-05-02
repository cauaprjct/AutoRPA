/**
 * Scheduling API service
 */
import apiClient from './client';

export interface ScheduledJob {
  id: string;
  workflow_id: string;
  name: string;
  description: string;
  trigger_type: 'cron' | 'interval' | 'date';
  cron_expression: string;
  interval_minutes?: number;
  status: 'active' | 'paused' | 'disabled' | 'completed';
  max_executions?: number;
  execution_count: number;
  created_at: string;
  updated_at: string;
  last_execution_at?: string;
  last_execution_id?: string;
}

export interface CreateScheduledJobRequest {
  workflow_id: string;
  name: string;
  description?: string;
  trigger_type: 'cron' | 'interval' | 'date';
  cron_expression?: string;
  interval_minutes?: number;
  max_executions?: number;
}

export interface UpdateScheduledJobRequest {
  name?: string;
  description?: string;
  cron_expression?: string;
  interval_minutes?: number;
  status?: 'active' | 'paused' | 'disabled';
  max_executions?: number;
}

export interface ScheduledJobListResponse {
  items: ScheduledJob[];
  total: number;
}

export async function createScheduledJob(
  data: CreateScheduledJobRequest
): Promise<ScheduledJob> {
  const response = await apiClient.post('/scheduling', data);
  return response.data;
}

export async function listScheduledJobs(
  params?: { status?: string; workflow_id?: string }
): Promise<ScheduledJobListResponse> {
  const response = await apiClient.get('/scheduling', { params });
  return response.data;
}

export async function getScheduledJob(id: string): Promise<ScheduledJob> {
  const response = await apiClient.get(`/scheduling/${id}`);
  return response.data;
}

export async function updateScheduledJob(
  id: string,
  data: UpdateScheduledJobRequest
): Promise<ScheduledJob> {
  const response = await apiClient.patch(`/scheduling/${id}`, data);
  return response.data;
}

export async function deleteScheduledJob(id: string): Promise<void> {
  await apiClient.delete(`/scheduling/${id}`);
}

// Helper to describe cron expressions
export function describeCron(expression: string): string {
  if (!expression) return 'No schedule set';
  const parts = expression.split(' ');
  if (parts.length !== 5) return expression;
  
  const [minute, hour, day, month, dow] = parts;
  
  if (minute === '0' && hour === '0' && day === '*' && month === '*' && dow === '*') {
    return 'Daily at midnight';
  }
  if (minute === '0' && hour === '9' && day === '*' && month === '*' && dow === '*') {
    return 'Daily at 9:00 AM';
  }
  if (minute === '0' && hour === '9' && day === '*' && month === '*' && dow === 'MON') {
    return 'Every Monday at 9:00 AM';
  }
  if (minute === '0' && hour === '*' && day === '*' && month === '*' && dow === '*') {
    return 'Every hour';
  }
  
  return expression;
}

// Predefined cron patterns
export const CRON_PRESETS = [
  { label: 'Every hour', value: '0 * * * *' },
  { label: 'Every 6 hours', value: '0 */6 * * *' },
  { label: 'Daily at midnight', value: '0 0 * * *' },
  { label: 'Daily at 9 AM', value: '0 9 * * *' },
  { label: 'Monday at 9 AM', value: '0 9 * * 1' },
  { label: '1st of month at 9 AM', value: '0 9 1 * *' },
];
