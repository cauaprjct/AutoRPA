"""Router for document management."""
from typing import Optional
from uuid import UUID
import magic

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession

from ....infrastructure.persistence.database import get_db_session
from ....presentation.dependencies.auth import get_current_user
from ....features.auth.domain.entities.user import User
from ...domain.entities.document import Document, DocumentType, DocumentStatus
from ...domain.repositories.document_repository import DocumentRepository
from ...infrastructure.persistence.sqlalchemy_document_repository import SQLAlchemyDocumentRepository
from ...infrastructure.services.file_storage_service import get_file_storage
from ...application.dtos.document_dto import (
    DocumentUploadResponse,
    DocumentResponse,
    DocumentListResponse,
    DocumentUpdateRequest,
    ExtractDataRequest,
    ExtractDataResponse,
)

router = APIRouter(prefix="/documents", tags=["documents"])


def get_document_repository(session: AsyncSession = Depends(get_db_session)) -> DocumentRepository:
    """Dependency to get the document repository."""
    return SQLAlchemyDocumentRepository(session)


def detect_document_type(mime_type: str) -> DocumentType:
    """Detect document type from MIME type."""
    mime_map = {
        "application/pdf": DocumentType.PDF,
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": DocumentType.EXCEL,
        "application/vnd.ms-excel": DocumentType.EXCEL,
        "text/csv": DocumentType.CSV,
        "application/json": DocumentType.JSON,
        "image/png": DocumentType.IMAGE,
        "image/jpeg": DocumentType.IMAGE,
        "image/jpg": DocumentType.IMAGE,
    }
    return mime_map.get(mime_type, DocumentType.OTHER)


@router.post("/upload", response_model=DocumentUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    name: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    repository: DocumentRepository = Depends(get_document_repository),
) -> DocumentUploadResponse:
    """Upload a new document."""
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No file provided",
        )
    
    # Detect MIME type
    content = await file.read()
    mime_type = magic.from_buffer(content, mime=True) if magic else file.content_type or "application/octet-stream"
    await file.seek(0)
    
    document_type = detect_document_type(mime_type)
    
    # Create document entity
    document = Document.create(
        tenant_id=current_user.tenant_id,
        uploaded_by=str(current_user.id),
        name=name or file.filename,
        original_filename=file.filename,
        document_type=document_type,
        mime_type=mime_type,
        storage_path="",  # Will be set after saving
        size_bytes=0,
        checksum="",
    )
    
    # Save to database first to get ID
    document = await repository.create(document)
    
    # Save file to storage
    storage = get_file_storage()
    storage_path, size, checksum = await storage.save_file(
        tenant_id=current_user.tenant_id,
        document_id=document.id,
        filename=file.filename,
        content=file.file,
    )
    
    # Update document with storage info
    document.storage_path = storage_path
    document.size_bytes = size
    document.checksum = checksum
    document.mark_ready()
    
    updated = await repository.update(document)
    
    return DocumentUploadResponse(
        id=updated.id,
        name=updated.name,
        original_filename=updated.original_filename,
        document_type=updated.document_type.value,
        mime_type=updated.mime_type,
        size_bytes=updated.size_bytes,
        size_formatted=updated.size_formatted,
        status=updated.status.value,
        created_at=updated.created_at,
    )


@router.get("", response_model=DocumentListResponse)
async def list_documents(
    document_type: Optional[str] = None,
    status: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    repository: DocumentRepository = Depends(get_document_repository),
) -> DocumentListResponse:
    """List documents for the current tenant."""
    documents = await repository.list_by_tenant(
        tenant_id=current_user.tenant_id,
        document_type=document_type,
        status=status,
    )
    
    items = [
        DocumentResponse(
            id=d.id,
            name=d.name,
            original_filename=d.original_filename,
            document_type=d.document_type.value,
            mime_type=d.mime_type,
            size_bytes=d.size_bytes,
            size_formatted=d.size_formatted,
            status=d.status.value,
            error_message=d.error_message,
            extracted_text=d.extracted_text,
            extracted_data=d.extracted_data,
            created_at=d.created_at,
            updated_at=d.updated_at,
        )
        for d in documents
    ]
    
    return DocumentListResponse(items=items, total=len(items))


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(
    document_id: UUID,
    current_user: User = Depends(get_current_user),
    repository: DocumentRepository = Depends(get_document_repository),
) -> DocumentResponse:
    """Get a specific document."""
    document = await repository.get_by_id(document_id)
    if not document or document.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )
    
    return DocumentResponse(
        id=document.id,
        name=document.name,
        original_filename=document.original_filename,
        document_type=document.document_type.value,
        mime_type=document.mime_type,
        size_bytes=document.size_bytes,
        size_formatted=document.size_formatted,
        status=document.status.value,
        error_message=document.error_message,
        extracted_text=document.extracted_text,
        extracted_data=document.extracted_data,
        created_at=document.created_at,
        updated_at=document.updated_at,
    )


@router.get("/{document_id}/download")
async def download_document(
    document_id: UUID,
    current_user: User = Depends(get_current_user),
    repository: DocumentRepository = Depends(get_document_repository),
):
    """Download a document."""
    from fastapi.responses import FileResponse
    
    document = await repository.get_by_id(document_id)
    if not document or document.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )
    
    storage = get_file_storage()
    if not storage.file_exists(document.storage_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found",
        )
    
    return FileResponse(
        path=document.storage_path,
        filename=document.original_filename,
        media_type=document.mime_type,
    )


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(
    document_id: UUID,
    current_user: User = Depends(get_current_user),
    repository: DocumentRepository = Depends(get_document_repository),
) -> None:
    """Delete a document."""
    document = await repository.get_by_id(document_id)
    if not document or document.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )
    
    # Delete file from storage
    storage = get_file_storage()
    storage.delete_file(document.storage_path)
    
    # Delete from database
    await repository.delete(document_id)


@router.post("/{document_id}/extract", response_model=ExtractDataResponse)
async def extract_document_data(
    document_id: UUID,
    request: ExtractDataRequest,
    current_user: User = Depends(get_current_user),
    repository: DocumentRepository = Depends(get_document_repository),
) -> ExtractDataResponse:
    """Extract data from a document using AI."""
    document = await repository.get_by_id(document_id)
    if not document or document.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )
    
    if document.status != DocumentStatus.READY:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Document is not ready for extraction",
        )
    
    # This would integrate with AI service for extraction
    # For now, return placeholder
    return ExtractDataResponse(
        extracted_text=None,
        extracted_data=None,
        status="not_implemented",
    )
