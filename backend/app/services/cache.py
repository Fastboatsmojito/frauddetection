"""Redis caching service for performance optimization."""

import json
from typing import Optional, Any
import redis.asyncio as redis

from ..config import get_settings

settings = get_settings()


class CacheService:
    """Service for caching frequently accessed data using Redis."""
    
    def __init__(self):
        self.client: Optional[redis.Redis] = None
        self._connected = False
    
    async def connect(self):
        """Connect to Redis."""
        try:
            self.client = redis.from_url(
                settings.REDIS_URL,
                encoding="utf-8",
                decode_responses=True,
            )
            await self.client.ping()
            self._connected = True
        except Exception as e:
            print(f"Redis connection failed: {e}")
            self._connected = False
    
    async def disconnect(self):
        """Disconnect from Redis."""
        if self.client:
            await self.client.close()
    
    @property
    def is_connected(self) -> bool:
        return self._connected
    
    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache."""
        if not self._connected:
            return None
        
        try:
            value = await self.client.get(key)
            if value:
                return json.loads(value)
            return None
        except Exception:
            return None
    
    async def set(
        self, 
        key: str, 
        value: Any, 
        ttl: Optional[int] = None
    ) -> bool:
        """Set value in cache with optional TTL."""
        if not self._connected:
            return False
        
        try:
            ttl = ttl or settings.CACHE_TTL
            await self.client.setex(key, ttl, json.dumps(value))
            return True
        except Exception:
            return False
    
    async def delete(self, key: str) -> bool:
        """Delete value from cache."""
        if not self._connected:
            return False
        
        try:
            await self.client.delete(key)
            return True
        except Exception:
            return False
    
    async def exists(self, key: str) -> bool:
        """Check if key exists in cache."""
        if not self._connected:
            return False
        
        try:
            return await self.client.exists(key) > 0
        except Exception:
            return False
    
    # Specialized cache methods for fraud detection
    
    async def cache_dashboard_stats(self, stats: dict) -> bool:
        """Cache dashboard statistics."""
        return await self.set("dashboard:stats", stats, ttl=60)
    
    async def get_dashboard_stats(self) -> Optional[dict]:
        """Get cached dashboard statistics."""
        return await self.get("dashboard:stats")
    
    async def cache_client_risk_profile(
        self, 
        client_id: str, 
        profile: dict
    ) -> bool:
        """Cache client risk profile."""
        return await self.set(f"client:risk:{client_id}", profile, ttl=300)
    
    async def get_client_risk_profile(self, client_id: str) -> Optional[dict]:
        """Get cached client risk profile."""
        return await self.get(f"client:risk:{client_id}")
    
    async def cache_transaction_analysis(
        self, 
        transaction_id: str, 
        analysis: dict
    ) -> bool:
        """Cache transaction AI analysis."""
        return await self.set(f"tx:analysis:{transaction_id}", analysis, ttl=600)
    
    async def get_transaction_analysis(
        self, 
        transaction_id: str
    ) -> Optional[dict]:
        """Get cached transaction analysis."""
        return await self.get(f"tx:analysis:{transaction_id}")
    
    async def invalidate_client_cache(self, client_id: str) -> bool:
        """Invalidate all cache for a client."""
        if not self._connected:
            return False
        
        try:
            keys = []
            async for key in self.client.scan_iter(f"client:*:{client_id}"):
                keys.append(key)
            
            if keys:
                await self.client.delete(*keys)
            return True
        except Exception:
            return False


# Global cache instance
cache_service = CacheService()

