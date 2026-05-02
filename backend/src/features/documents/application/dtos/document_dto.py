"""DTOs for document operations."""
from datetime import datetime
from typing import Optional, List
from uuid import UUID
from pydantic import BaseModel, Field


class DocumentUploadResponse(BaseModel):
    """Response after document upload."""
    id: UUID
    name: str
    original_filename: str
    document_type: str
    mime_type: str
    size_bytes: int
    size_formatted: str
    status: str
    created_at: datetime


class DocumentResponse(BaseModel):
    """Response for a document."""
    id: UUID
    name: str
    original_filename: str
    document_type: str
    mime_type: str
    size_bytes: int
    size_formatted: str
    status: str
    error_message: Optional[str]
    extracted_text: Optional[str]
    extracted_data: Optional[dict]
    created_at: datetime
    updated_at: datetime


class DocumentListResponse(BaseModel):
    """Response for listing documents."""
    items: List[DocumentResponse]
    total: int


class DocumentUpdateRequest(BaseModel):
    """Request to update a document."""
    name: Optional[str] = None


class ExtractDataRequest(BaseModel):
    """Request to extract data from a document using AI."""
    prompt: str = Field(..., description="Instructions for what to extract")


class ExtractDataResponse(BaseModel):
    """Response from document data extraction."""
    extracted_text: Optional[str]
    extracted_data: Optional[dict]
    status: str
