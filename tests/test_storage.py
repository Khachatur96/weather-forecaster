"""Tests for storage service."""

import pytest
import json
from datetime import datetime
from pathlib import Path

from app.services.storage import StorageService


@pytest.mark.asyncio
async def test_save_weather_data(storage_service):
    """Test saving weather data to file."""
    city = "London"
    data = {"temperature": 15.5, "humidity": 72}
    timestamp = datetime(2024, 1, 15, 12, 0, 0)

    file_path = await storage_service.save_weather_data(city, data, timestamp)

    assert file_path is not None
    assert Path(file_path).exists()
    assert "london" in file_path.lower()
    assert "20240115" in file_path


@pytest.mark.asyncio
async def test_save_and_load_weather_data(storage_service):
    """Test saving and loading weather data."""
    city = "Paris"
    data = {"temperature": 18.0, "humidity": 65, "description": "sunny"}

    # Save data
    file_path = await storage_service.save_weather_data(city, data)

    # Load data
    loaded_data = await storage_service.load_weather_data(file_path)

    assert loaded_data == data


@pytest.mark.asyncio
async def test_load_nonexistent_file(storage_service):
    """Test loading from non-existent file."""
    with pytest.raises(FileNotFoundError):
        await storage_service.load_weather_data("/nonexistent/path/file.json")


@pytest.mark.asyncio
async def test_get_latest_file_for_city(storage_service):
    """Test getting the most recent file for a city."""
    city = "Tokyo"

    # Save multiple files for the same city
    await storage_service.save_weather_data(
        city, {"temp": 20}, datetime(2024, 1, 15, 10, 0, 0)
    )
    await storage_service.save_weather_data(
        city, {"temp": 22}, datetime(2024, 1, 15, 12, 0, 0)
    )
    latest_path = await storage_service.save_weather_data(
        city, {"temp": 24}, datetime(2024, 1, 15, 14, 0, 0)
    )

    # Get latest file
    result = storage_service.get_latest_file_for_city(city)

    assert result is not None
    assert str(result) == latest_path


@pytest.mark.asyncio
async def test_get_latest_file_no_files(storage_service):
    """Test getting latest file when no files exist."""
    result = storage_service.get_latest_file_for_city("NonExistentCity")
    assert result is None


@pytest.mark.asyncio
async def test_filename_format(storage_service):
    """Test that filenames follow the correct format."""
    city = "New York"
    data = {"temp": 25}
    timestamp = datetime(2024, 1, 15, 12, 30, 45)

    file_path = await storage_service.save_weather_data(city, data, timestamp)

    filename = Path(file_path).name
    assert filename == "new_york_20240115_123045.json"
