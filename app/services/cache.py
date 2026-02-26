from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from dataclasses import dataclass
from app.config import settings


@dataclass
class CacheEntry:
    """Single cache entry with timestamp."""

    data: Dict[str, Any]
    timestamp: datetime
    city: str

    def is_expired(self, expiry_minutes: int) -> bool:
        age = datetime.utcnow() - self.timestamp
        return age > timedelta(minutes=expiry_minutes)


class CacheService:
    """In-memory cache with time-based expiry."""

    def __init__(self, expiry_minutes: int = None):
        self._cache: Dict[str, CacheEntry] = {}
        self.expiry_minutes = expiry_minutes or settings.cache_expiry_minutes

    def get(self, city: str) -> Optional[Dict[str, Any]]:
        """Get cached data for a city if not expired."""
        key = city.lower()
        if key not in self._cache:
            return None

        entry = self._cache[key]
        if entry.is_expired(self.expiry_minutes):
            del self._cache[key]
            return None

        return entry.data

    def set(self, city: str, data: Dict[str, Any]) -> None:
        """Cache weather data for a city."""
        key = city.lower()
        entry = CacheEntry(data=data, timestamp=datetime.utcnow(), city=city)
        self._cache[key] = entry

    def invalidate(self, city: str) -> bool:
        """Remove a city from cache."""
        key = city.lower()
        if key in self._cache:
            del self._cache[key]
            return True
        return False

    def clear(self) -> None:
        """Clear all cached entries."""
        self._cache.clear()

    def cleanup_expired(self) -> int:
        """Remove expired entries and return count."""
        expired_keys = [
            key
            for key, entry in self._cache.items()
            if entry.is_expired(self.expiry_minutes)
        ]
        for key in expired_keys:
            del self._cache[key]
        return len(expired_keys)

    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        total_entries = len(self._cache)
        expired_count = sum(
            1 for entry in self._cache.values() if entry.is_expired(self.expiry_minutes)
        )
        return {
            "total_entries": total_entries,
            "active_entries": total_entries - expired_count,
            "expired_entries": expired_count,
            "expiry_minutes": self.expiry_minutes,
        }


cache_service = CacheService()
