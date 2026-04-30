/**
 * Tests for the Workflow API service.
 *
 * Mocks the axios client to verify that API methods correctly call
 * the corresponding HTTP endpoints with proper payloads.
 */

import { describe, it, expect, vi, beforeEach } from 'vitest';

vi.mock('@/lib/api/client', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
    patch: vi.fn(),
    delete: vi.fn(),
  },
}));

import apiClient from '@/lib/api/client';
import {
  createWorkflow,
  listWorkflows,
  getWorkflow,
  updateWorkflow,
  deleteWorkflow,
} from '@/lib/api/workflows';

const mockedClient = apiClient as unknown as {
  get: ReturnType<typeof vi.fn>;
  post: ReturnType<typeof vi.fn>;
  patch: ReturnType<typeof vi.fn>;
  delete: ReturnType<typeof vi.fn>;
};

describe('Workflow API', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('createWorkflow posts to /workflows and returns data', async () => {
    const wf = { id: '1', name: 'Test', nodes: [], edges: [] };
    mockedClient.post.mockResolvedValueOnce({ data: wf });

    const result = await createWorkflow({
      name: 'Test',
      nodes: [],
      edges: [],
    });

    expect(mockedClient.post).toHaveBeenCalledWith('/workflows', {
      name: 'Test',
      nodes: [],
      edges: [],
    });
    expect(result).toEqual(wf);
  });

  it('listWorkflows fetches /workflows', async () => {
    const list = { items: [], total: 0 };
    mockedClient.get.mockResolvedValueOnce({ data: list });

    const result = await listWorkflows();

    expect(mockedClient.get).toHaveBeenCalledWith('/workflows');
    expect(result).toEqual(list);
  });

  it('getWorkflow fetches /workflows/:id', async () => {
    const wf = { id: 'abc', name: 'Demo' };
    mockedClient.get.mockResolvedValueOnce({ data: wf });

    const result = await getWorkflow('abc');

    expect(mockedClient.get).toHaveBeenCalledWith('/workflows/abc');
    expect(result).toEqual(wf);
  });

  it('updateWorkflow patches /workflows/:id', async () => {
    const wf = { id: 'abc', name: 'Updated' };
    mockedClient.patch.mockResolvedValueOnce({ data: wf });

    const result = await updateWorkflow('abc', { name: 'Updated' });

    expect(mockedClient.patch).toHaveBeenCalledWith('/workflows/abc', {
      name: 'Updated',
    });
    expect(result).toEqual(wf);
  });

  it('deleteWorkflow deletes /workflows/:id', async () => {
    mockedClient.delete.mockResolvedValueOnce({ data: undefined });

    await deleteWorkflow('abc');

    expect(mockedClient.delete).toHaveBeenCalledWith('/workflows/abc');
  });

  it('propagates errors from the API', async () => {
    const error = new Error('Network error');
    mockedClient.get.mockRejectedValueOnce(error);

    await expect(listWorkflows()).rejects.toThrow('Network error');
  });
});
