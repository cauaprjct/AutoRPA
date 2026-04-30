"""Redis cache adapter with async support."""
import json
import logging
from typing import Any, Optional
from contextlib import asynccontextmanager

import redis.asyncio as redis

from ...infrastructure.config.settings import settings

logger = logging.getLogger(__name__)


class RedisCache:
    """Async Redis cache wrapper with JSON serialization."""

    _instance: Optional["RedisCache"] = None

    def __new__(cls) -> "RedisCache":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._client: Optional[redis.Redis] = None
        return cls._instance

    @property
    def enabled(self) -> bool:
        return settings.redis_enabled and settings.redis_url is not None

    async def connect(self) -> None:
        if not self.enabled or self._client:
            return
        try:
            self._client = redis.from_url(
                str(settings.redis_url),
                decode_responses=True,
            )
            await self._client.ping()
            logger.info("Redis cache connected")
        except Exception as e:
            logger.warning(f"Failed to connect to Redis cache: {e}")
            self._client = None

    async def disconnect(self) -> None:
        if self._client:
            try:
                await self._client.close()
            except Exception:
                pass
            finally:
                self._client = None
                logger.info("Redis cache disconnected")

    async def get(self, key: str) -> Optional[Any]:
        if not self._client:
            return None
        try:
            value = await self._client.get(key)
            if value is None:
                return None
            return json.loads(value)
        except Exception as e:
            logger.warning(f"Redis cache get error: {e}")
            return None

    async def set(self, key: str, value: Any, ttl: int = 300) -> bool:
        if not self._client:
            return False
        try:
            serialized = json.dumps(value, default=str)
            await self._client.setex(key, ttl, serialized)
            return True
        except Exception as e:
            logger.warning(f"Redis cache set error: {e}")
            return False

    async def delete(self, key: str) -> bool:
        if not self._client:
            return False
        try:
            await self._client.delete(key)
            return True
        except Exception as e:
            logger.warning(f"Redis cache delete error: {e}")
            return False

    async def delete_pattern(self, pattern: str) -> int:
        if not self._client:
            return 0
        try:
            keys = await self._client.keys(pattern)
            if keys:
                return await self._client.delete(*keys)
            return 0
        except Exception as e:
            logger.warning(f"Redis cache delete_pattern error: {e}")
            return 0


# Global singleton
cache = RedisCache()
