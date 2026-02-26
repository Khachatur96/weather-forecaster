"""Pytest configuration and fixtures."""

import os

# Set test environment variables before importing app modules
os.environ.setdefault("OPENWEATHER_API_KEY", "test_api_key_for_testing")

import pytest
import tempfile
import shutil
from pathlib import Path
from fastapi.testclient import TestClient

from app.main import app
from app.config import Settings
from app.services.cache import CacheService
from app.services.storage import StorageService
from app.services.logging_service import EventLoggingService


@pytest.fixture
def test_settings():
    """Create test settings with temporary directories."""
    temp_dir = Path(tempfile.mkdtemp())
    settings = Settings(
        openweather_api_key="test_key",
        data_folder=temp_dir / "data",
        log_db_path=temp_dir / "data" / "events.db",
        cache_expiry_minutes=5,
    )
    yield settings
    # Cleanup
    shutil.rmtree(temp_dir, ignore_errors=True)


@pytest.fixture
def cache_service():
    """Create a fresh cache service for testing."""
    service = CacheService(expiry_minutes=5)
    service.clear()
    return service


@pytest.fixture
def storage_service(test_settings):
    """Create a storage service with temporary directory."""
    return StorageService(data_folder=test_settings.data_folder)


@pytest.fixture
async def logging_service(test_settings):
    """Create a logging service with temporary database."""
    service = EventLoggingService(db_path=test_settings.log_db_path)
    await service.initialize()
    return service


@pytest.fixture
def client():
    """Create a test client for the FastAPI app."""
    return TestClient(app)


@pytest.fixture
def sample_weather_data():
    """Sample weather data for testing."""
    return {
        "coord": {"lon": -0.1257, "lat": 51.5085},
        "weather": [
            {"id": 803, "main": "Clouds", "description": "broken clouds", "icon": "04d"}
        ],
        "base": "stations",
        "main": {
            "temp": 286.15,
            "feels_like": 285.5,
            "temp_min": 284.15,
            "temp_max": 288.15,
            "pressure": 1013,
            "humidity": 72,
        },
        "visibility": 10000,
        "wind": {"speed": 3.5, "deg": 230},
        "clouds": {"all": 75},
        "dt": 1609459200,
        "sys": {
            "type": 2,
            "id": 2019646,
            "country": "GB",
            "sunrise": 1609487000,
            "sunset": 1609518000,
        },
        "timezone": 0,
        "id": 2643743,
        "name": "London",
        "cod": 200,
    }
