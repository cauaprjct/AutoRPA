"""Repository interface for documents."""
from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID

from ..entities.document import Document


class DocumentRepository(ABC):
    """Abstract repository for documents."""
    
    @abstractmethod
    async def create(self, document: Document) -> Document:
        """Create a new document record."""
        pass
    
    @abstractmethod
    async def get_by_id(self, document_id: UUID) -> Optional[Document]:
        """Get a document by ID."""
        pass
    
    @abstractmethod
    async def list_by_tenant(
        self, 
        tenant_id: str,
        document_type: Optional[str] = None,
        status: Optional[str] = None,
    ) -> List[Document]:
        """List documents for a tenant with optional filters."""
        pass
    
    @abstractmethod
    async def update(self, document: Document) -> Document:
        """Update a document."""
        pass
    
    @abstractmethod
    async def delete(self, document_id: UUID) -> bool:
        """Delete a document."""
        pass
