"""Tests for event logging service."""

import pytest
from datetime import datetime

from app.services.logging_service import EventLoggingService


@pytest.mark.asyncio
async def test_log_event(logging_service):
    """Test logging an event."""
    city = "London"
    timestamp = datetime.utcnow()
    file_path = "/data/london_20240115.json"

    event_id = await logging_service.log_event(
        city=city,
        timestamp=timestamp,
        file_path=file_path,
        cached=False,
        status="success",
    )

    assert event_id > 0


@pytest.mark.asyncio
async def test_log_error_event(logging_service):
    """Test logging an error event."""
    city = "InvalidCity"
    timestamp = datetime.utcnow()

    event_id = await logging_service.log_event(
        city=city,
        timestamp=timestamp,
        cached=False,
        status="error",
        error_message="City not found",
    )

    assert event_id > 0


@pytest.mark.asyncio
async def test_get_recent_events(logging_service):
    """Test retrieving recent events."""
    # Log multiple events
    for i in range(5):
        await logging_service.log_event(
            city=f"City{i}",
            timestamp=datetime.utcnow(),
            file_path=f"/data/city{i}.json",
            cached=False,
            status="success",
        )

    events = await logging_service.get_recent_events(limit=10)

    assert len(events) == 5
    assert all("city" in event for event in events)


@pytest.mark.asyncio
async def test_get_recent_events_filtered_by_city(logging_service):
    """Test retrieving events filtered by city."""
    # Log events for different cities
    await logging_service.log_event(
        city="London",
        timestamp=datetime.utcnow(),
        file_path="/data/london1.json",
        cached=False,
        status="success",
    )
    await logging_service.log_event(
        city="London",
        timestamp=datetime.utcnow(),
        file_path="/data/london2.json",
        cached=False,
        status="success",
    )
    await logging_service.log_event(
        city="Paris",
        timestamp=datetime.utcnow(),
        file_path="/data/paris1.json",
        cached=False,
        status="success",
    )

    london_events = await logging_service.get_recent_events(city="London")

    assert len(london_events) == 2
    assert all(event["city"] == "London" for event in london_events)


@pytest.mark.asyncio
async def test_get_event_stats(logging_service):
    """Test retrieving event statistics."""
    # Log mixed events
    await logging_service.log_event(
        city="London", timestamp=datetime.utcnow(), cached=False, status="success"
    )
    await logging_service.log_event(
        city="Paris", timestamp=datetime.utcnow(), cached=True, status="success"
    )
    await logging_service.log_event(
        city="InvalidCity",
        timestamp=datetime.utcnow(),
        cached=False,
        status="error",
        error_message="Not found",
    )

    stats = await logging_service.get_event_stats()

    assert stats["total_events"] == 3
    assert stats["successful_events"] == 2
    assert stats["cached_events"] == 1
    assert stats["unique_cities"] == 3


@pytest.mark.asyncio
async def test_get_event_stats_empty(logging_service):
    """Test statistics for empty database."""
    stats = await logging_service.get_event_stats()

    assert stats["total_events"] == 0
    assert stats["successful_events"] == 0
    assert stats["cached_events"] == 0
    assert stats["unique_cities"] == 0
    assert stats["cache_hit_rate"] == "0%"
