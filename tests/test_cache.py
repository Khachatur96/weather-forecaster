"""Tests for cache service."""

import pytest
from datetime import datetime, timedelta

from app.services.cache import CacheService


def test_cache_set_and_get(cache_service):
    """Test setting and getting cache data."""
    city = "London"
    data = {"temperature": 15.5, "humidity": 72}

    cache_service.set(city, data)
    cached_data = cache_service.get(city)

    assert cached_data == data


def test_cache_miss(cache_service):
    """Test cache miss for non-existent city."""
    result = cache_service.get("NonExistentCity")
    assert result is None


def test_cache_case_insensitive(cache_service):
    """Test that cache is case-insensitive."""
    data = {"temperature": 15.5}

    cache_service.set("London", data)

    assert cache_service.get("london") == data
    assert cache_service.get("LONDON") == data
    assert cache_service.get("LoNdOn") == data


def test_cache_expiry():
    """Test that cache entries expire after timeout."""
    import time

    # Create cache with very short expiry (-1 minutes, which means already expired)
    cache_service = CacheService(expiry_minutes=-1)
    city = "London"
    data = {"temperature": 15.5}

    cache_service.set(city, data)

    # Small delay to ensure timestamp comparison
    time.sleep(0.01)

    # Should be expired
    result = cache_service.get(city)
    assert result is None


def test_cache_invalidate(cache_service):
    """Test cache invalidation."""
    city = "London"
    data = {"temperature": 15.5}

    cache_service.set(city, data)
    assert cache_service.get(city) is not None

    # Invalidate
    result = cache_service.invalidate(city)
    assert result is True
    assert cache_service.get(city) is None

    # Invalidate non-existent
    result = cache_service.invalidate("NonExistent")
    assert result is False


def test_cache_clear(cache_service):
    """Test clearing all cache entries."""
    cache_service.set("London", {"temp": 15})
    cache_service.set("Paris", {"temp": 18})
    cache_service.set("Tokyo", {"temp": 22})

    cache_service.clear()

    assert cache_service.get("London") is None
    assert cache_service.get("Paris") is None
    assert cache_service.get("Tokyo") is None


def test_cache_cleanup_expired():
    """Test cleanup of expired entries."""
    import time

    cache_service = CacheService(expiry_minutes=-1)

    cache_service.set("London", {"temp": 15})
    cache_service.set("Paris", {"temp": 18})

    # Small delay to ensure expiry
    time.sleep(0.01)

    # Both should be expired
    count = cache_service.cleanup_expired()
    assert count == 2

    # No more expired entries
    count = cache_service.cleanup_expired()
    assert count == 0


def test_cache_stats(cache_service):
    """Test cache statistics."""
    cache_service.set("London", {"temp": 15})
    cache_service.set("Paris", {"temp": 18})

    stats = cache_service.get_stats()

    assert stats["total_entries"] == 2
    assert stats["active_entries"] == 2
    assert stats["expired_entries"] == 0
    assert stats["expiry_minutes"] == 5
