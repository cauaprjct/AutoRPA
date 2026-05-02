"""SQLAlchemy implementation of DocumentRepository."""
from typing import List, Optional
from uuid import UUID
from datetime import datetime, timezone

from sqlalchemy import String, Integer, DateTime, Text, JSON
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from ....infrastructure.persistence.database import Base
from ...domain.entities.document import Document, DocumentType, DocumentStatus
from ...domain.repositories.document_repository import DocumentRepository


class DocumentModel(Base):
    """SQLAlchemy model for documents."""
    __tablename__ = "documents"
    
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    tenant_id: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    uploaded_by: Mapped[str] = mapped_column(String(36), nullable=False)
    
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    document_type: Mapped[str] = mapped_column(String(20), nullable=False)
    mime_type: Mapped[str] = mapped_column(String(100), nullable=False)
    
    storage_path: Mapped[str] = mapped_column(String(500), nullable=False)
    size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    checksum: Mapped[str] = mapped_column(String(64), nullable=False)
    
    status: Mapped[str] = mapped_column(String(20), default="uploaded")
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    
    extracted_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    extracted_data: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)


class SQLAlchemyDocumentRepository(DocumentRepository):
    """SQLAlchemy implementation of document repository."""
    
    def __init__(self, session: AsyncSession):
        self._session = session
    
    def _to_entity(self, model: DocumentModel) -> Document:
        """Convert model to entity."""
        return Document(
            id=UUID(model.id),
            tenant_id=model.tenant_id,
            uploaded_by=model.uploaded_by,
            name=model.name,
            original_filename=model.original_filename,
            document_type=DocumentType(model.document_type),
            mime_type=model.mime_type,
            storage_path=model.storage_path,
            size_bytes=model.size_bytes,
            checksum=model.checksum,
            status=DocumentStatus(model.status),
            error_message=model.error_message,
            created_at=model.created_at,
            updated_at=model.updated_at,
            extracted_text=model.extracted_text,
            extracted_data=model.extracted_data,
        )
    
    def _to_model(self, entity: Document) -> DocumentModel:
        """Convert entity to model."""
        return DocumentModel(
            id=str(entity.id),
            tenant_id=entity.tenant_id,
            uploaded_by=entity.uploaded_by,
            name=entity.name,
            original_filename=entity.original_filename,
            document_type=entity.document_type.value,
            mime_type=entity.mime_type,
            storage_path=entity.storage_path,
            size_bytes=entity.size_bytes,
            checksum=entity.checksum,
            status=entity.status.value,
            error_message=entity.error_message,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            extracted_text=entity.extracted_text,
            extracted_data=entity.extracted_data,
        )
    
    async def create(self, document: Document) -> Document:
        """Create a new document."""
        model = self._to_model(document)
        self._session.add(model)
        await self._session.commit()
        await self._session.refresh(model)
        return self._to_entity(model)
    
    async def get_by_id(self, document_id: UUID) -> Optional[Document]:
        """Get a document by ID."""
        result = await self._session.execute(
            select(DocumentModel).where(DocumentModel.id == str(document_id))
        )
        model = result.scalar_one_or_none()
        return self._to_entity(model) if model else None
    
    async def list_by_tenant(
        self,
        tenant_id: str,
        document_type: Optional[str] = None,
        status: Optional[str] = None,
    ) -> List[Document]:
        """List documents for a tenant."""
        query = select(DocumentModel).where(DocumentModel.tenant_id == tenant_id)
        
        if document_type:
            query = query.where(DocumentModel.document_type == document_type)
        if status:
            query = query.where(DocumentModel.status == status)
        
        query = query.order_by(DocumentModel.created_at.desc())
        result = await self._session.execute(query)
        return [self._to_entity(m) for m in result.scalars().all()]
    
    async def update(self, document: Document) -> Document:
        """Update a document."""
        model = self._to_model(document)
        merged = await self._session.merge(model)
        await self._session.commit()
        await self._session.refresh(merged)
        return self._to_entity(merged)
    
    async def delete(self, document_id: UUID) -> bool:
        """Delete a document."""
        result = await self._session.execute(
            select(DocumentModel).where(DocumentModel.id == str(document_id))
        )
        model = result.scalar_one_or_none()
        if model:
            await self._session.delete(model)
            await self._session.commit()
            return True
        return False
