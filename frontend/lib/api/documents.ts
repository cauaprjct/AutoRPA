/**
 * Documents API service
 */
import apiClient from './client';

export interface Document {
  id: string;
  name: string;
  original_filename: string;
  document_type: 'pdf' | 'excel' | 'image' | 'csv' | 'json' | 'other';
  mime_type: string;
  size_bytes: number;
  size_formatted: string;
  status: 'uploaded' | 'processing' | 'ready' | 'error';
  error_message?: string;
  extracted_text?: string;
  extracted_data?: Record<string, unknown>;
  created_at: string;
  updated_at: string;
}

export interface DocumentListResponse {
  items: Document[];
  total: number;
}

export interface UploadDocumentResponse {
  id: string;
  name: string;
  original_filename: string;
  document_type: string;
  mime_type: string;
  size_bytes: number;
  size_formatted: string;
  status: string;
  created_at: string;
}

export async function listDocuments(
  params?: { document_type?: string; status?: string }
): Promise<DocumentListResponse> {
  const response = await apiClient.get('/documents', { params });
  return response.data;
}

export async function uploadDocument(
  file: File,
  name?: string
): Promise<UploadDocumentResponse> {
  const formData = new FormData();
  formData.append('file', file);
  if (name) {
    formData.append('name', name);
  }
  
  const response = await apiClient.post('/documents/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data;
}

export async function getDocument(id: string): Promise<Document> {
  const response = await apiClient.get(`/documents/${id}`);
  return response.data;
}

export async function downloadDocument(id: string): Promise<Blob> {
  const response = await apiClient.get(`/documents/${id}/download`, {
    responseType: 'blob',
  });
  return response.data;
}

export async function deleteDocument(id: string): Promise<void> {
  await apiClient.delete(`/documents/${id}`);
}

export function getDocumentIcon(type: Document['document_type']): string {
  const icons: Record<string, string> = {
    pdf: 'FileText',
    excel: 'FileSpreadsheet',
    csv: 'FileSpreadsheet',
    image: 'FileImage',
    json: 'FileJson',
    other: 'File',
  };
  return icons[type] || 'File';
}

export function getDocumentColor(type: Document['document_type']): string {
  const colors: Record<string, string> = {
    pdf: 'text-red-500',
    excel: 'text-green-500',
    csv: 'text-green-500',
    image: 'text-purple-500',
    json: 'text-blue-500',
    other: 'text-gray-500',
  };
  return colors[type] || 'text-gray-500';
}
