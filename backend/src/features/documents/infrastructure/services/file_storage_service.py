"""File storage service for document management."""
import hashlib
import os
import shutil
from pathlib import Path
from typing import BinaryIO, Optional
from uuid import UUID

import aiofiles


class FileStorageService:
    """
    Service for storing and retrieving files.
    
    Uses local filesystem storage. Can be extended to use S3, MinIO, etc.
    """
    
    def __init__(self, base_path: str = "./uploads"):
        self._base_path = Path(base_path)
        self._base_path.mkdir(parents=True, exist_ok=True)
    
    def _get_tenant_path(self, tenant_id: str) -> Path:
        """Get storage path for a tenant."""
        tenant_path = self._base_path / tenant_id
        tenant_path.mkdir(exist_ok=True)
        return tenant_path
    
    def _get_document_path(self, tenant_id: str, document_id: UUID, filename: str) -> Path:
        """Get full storage path for a document."""
        return self._get_tenant_path(tenant_id) / f"{document_id}_{filename}"
    
    async def save_file(
        self,
        tenant_id: str,
        document_id: UUID,
        filename: str,
        content: BinaryIO,
    ) -> tuple[str, int, str]:
        """
        Save a file to storage.
        
        Returns:
            Tuple of (storage_path, size_bytes, checksum)
        """
        file_path = self._get_document_path(tenant_id, document_id, filename)
        
        # Calculate checksum while writing
        sha256 = hashlib.sha256()
        size = 0
        
        async with aiofiles.open(file_path, "wb") as f:
            while chunk := content.read(8192):
                sha256.update(chunk)
                size += len(chunk)
                await f.write(chunk)
        
        checksum = sha256.hexdigest()
        return str(file_path), size, checksum
    
    async def read_file(self, storage_path: str) -> bytes:
        """Read a file from storage."""
        async with aiofiles.open(storage_path, "rb") as f:
            return await f.read()
    
    def delete_file(self, storage_path: str) -> bool:
        """Delete a file from storage."""
        try:
            path = Path(storage_path)
            if path.exists():
                path.unlink()
                return True
        except Exception:
            pass
        return False
    
    def file_exists(self, storage_path: str) -> bool:
        """Check if a file exists."""
        return Path(storage_path).exists()
    
    def get_file_size(self, storage_path: str) -> int:
        """Get file size in bytes."""
        return Path(storage_path).stat().st_size


# Singleton instance
_storage_instance: Optional[FileStorageService] = None


def get_file_storage(base_path: Optional[str] = None) -> FileStorageService:
    """Get or create the singleton file storage service."""
    global _storage_instance
    if _storage_instance is None:
        path = base_path or os.getenv("FILE_STORAGE_PATH", "./uploads")
        _storage_instance = FileStorageService(path)
    return _storage_instance
