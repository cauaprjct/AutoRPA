/**
 * AI Agents API service
 */
import apiClient from './client';

export interface GeneratedNode {
  id: string;
  type: string;
  position: { x: number; y: number };
  data: Record<string, unknown>;
}

export interface GeneratedEdge {
  id: string;
  source: string;
  target: string;
}

export interface GenerateWorkflowResponse {
  name: string;
  description: string;
  nodes: GeneratedNode[];
  edges: GeneratedEdge[];
  explanation: string;
}

export interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
}

export interface ChatResponse {
  message: string;
  suggestions: string[];
}

export async function generateWorkflow(
  prompt: string,
  targetUrl?: string
): Promise<GenerateWorkflowResponse> {
  const response = await apiClient.post('/ai-agents/generate-workflow', {
    prompt,
    target_url: targetUrl,
  });
  return response.data;
}

export async function chatWithAgent(
  messages: ChatMessage[],
  workflowContext?: Record<string, unknown>
): Promise<ChatResponse> {
  const response = await apiClient.post('/ai-agents/chat', {
    messages,
    workflow_context: workflowContext,
  });
  return response.data;
}
