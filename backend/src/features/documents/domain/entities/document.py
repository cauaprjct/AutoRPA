"""Document entity for file storage management."""
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Optional
from uuid import UUID, uuid4


class DocumentType(str, Enum):
    """Type of document."""
    PDF = "pdf"
    EXCEL = "excel"
    IMAGE = "image"
    CSV = "csv"
    JSON = "json"
    OTHER = "other"


class DocumentStatus(str, Enum):
    """Status of document processing."""
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    READY = "ready"
    ERROR = "error"


@dataclass
class Document:
    """
    Entity representing a stored document.
    
    Supports PDFs, spreadsheets, images, and other file types
    for use in automation workflows.
    """
    id: UUID = field(default_factory=uuid4)
    tenant_id: str = ""
    uploaded_by: str = ""
    
    name: str = ""
    original_filename: str = ""
    document_type: DocumentType = DocumentType.OTHER
    mime_type: str = ""
    
    # Storage
    storage_path: str = ""
    size_bytes: int = 0
    checksum: str = ""  # SHA-256 hash
    
    # Processing
    status: DocumentStatus = DocumentStatus.UPLOADED
    error_message: Optional[str] = None
    
    # Metadata
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    
    # For extraction results
    extracted_text: Optional[str] = None
    extracted_data: Optional[dict] = None
    
    def mark_ready(self) -> None:
        """Mark document as ready for use."""
        self.status = DocumentStatus.READY
        self.updated_at = datetime.now(timezone.utc)
    
    def mark_error(self, message: str) -> None:
        """Mark document with error."""
        self.status = DocumentStatus.ERROR
        self.error_message = message
        self.updated_at = datetime.now(timezone.utc)
    
    def set_extraction_results(self, text: Optional[str] = None, data: Optional[dict] = None) -> None:
        """Set extraction results from AI processing."""
        self.extracted_text = text
        self.extracted_data = data
        self.updated_at = datetime.now(timezone.utc)
    
    @property
    def size_formatted(self) -> str:
        """Get human-readable file size."""
        if self.size_bytes < 1024:
            return f"{self.size_bytes} B"
        elif self.size_bytes < 1024 * 1024:
            return f"{self.size_bytes / 1024:.1f} KB"
        elif self.size_bytes < 1024 * 1024 * 1024:
            return f"{self.size_bytes / (1024 * 1024):.1f} MB"
        else:
            return f"{self.size_bytes / (1024 * 1024 * 1024):.1f} GB"
    
    @classmethod
    def create(
        cls,
        tenant_id: str,
        uploaded_by: str,
        name: str,
        original_filename: str,
        document_type: DocumentType,
        mime_type: str,
        storage_path: str,
        size_bytes: int,
        checksum: str,
    ) -> "Document":
        """Factory method to create a new document."""
        return cls(
            tenant_id=tenant_id,
            uploaded_by=uploaded_by,
            name=name,
            original_filename=original_filename,
            document_type=document_type,
            mime_type=mime_type,
            storage_path=storage_path,
            size_bytes=size_bytes,
            checksum=checksum,
        )
