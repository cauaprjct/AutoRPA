/**
 * Tests for the Execution API service.
 */

import { describe, it, expect, vi, beforeEach } from 'vitest';

vi.mock('@/lib/api/client', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
  },
}));

import apiClient from '@/lib/api/client';
import {
  createExecution,
  listExecutions,
  getExecution,
  runExecution,
  cancelExecution,
} from '@/lib/api/executions';

const mockedClient = apiClient as unknown as {
  get: ReturnType<typeof vi.fn>;
  post: ReturnType<typeof vi.fn>;
};

describe('Execution API', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('createExecution posts workflow_id', async () => {
    const exec = { id: 'e1', workflow_id: 'w1', status: 'pending' };
    mockedClient.post.mockResolvedValueOnce({ data: exec });

    const result = await createExecution('w1');

    expect(mockedClient.post).toHaveBeenCalledWith('/executions', {
      workflow_id: 'w1',
    });
    expect(result).toEqual(exec);
  });

  it('listExecutions without workflowId calls /executions with empty params', async () => {
    mockedClient.get.mockResolvedValueOnce({ data: [] });

    const result = await listExecutions();

    expect(mockedClient.get).toHaveBeenCalledWith('/executions', { params: {} });
    expect(result).toEqual([]);
  });

  it('listExecutions filters by workflow_id', async () => {
    mockedClient.get.mockResolvedValueOnce({ data: [{ id: 'e1' }] });

    await listExecutions('w1');

    expect(mockedClient.get).toHaveBeenCalledWith('/executions', {
      params: { workflow_id: 'w1' },
    });
  });

  it('getExecution fetches a single execution', async () => {
    const exec = { id: 'e1', workflow_id: 'w1' };
    mockedClient.get.mockResolvedValueOnce({ data: exec });

    const result = await getExecution('e1');

    expect(mockedClient.get).toHaveBeenCalledWith('/executions/e1');
    expect(result).toEqual(exec);
  });

  it('runExecution triggers /run endpoint', async () => {
    mockedClient.post.mockResolvedValueOnce({
      data: { message: 'Execution queued', execution_id: 'e1' },
    });

    const result = await runExecution('e1');

    expect(mockedClient.post).toHaveBeenCalledWith('/executions/e1/run');
    expect(result.execution_id).toBe('e1');
  });

  it('cancelExecution triggers /cancel endpoint', async () => {
    mockedClient.post.mockResolvedValueOnce({
      data: { message: 'Execution cancelled' },
    });

    const result = await cancelExecution('e1');

    expect(mockedClient.post).toHaveBeenCalledWith('/executions/e1/cancel');
    expect(result.message).toBe('Execution cancelled');
  });
});
