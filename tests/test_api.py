"""Integration tests for API endpoints."""

import pytest
from unittest.mock import patch, AsyncMock

from app.schemas import WeatherAPIResponse


def test_root_endpoint(client):
    """Test root endpoint."""
    response = client.get("/")

    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "version" in data
    assert "docs" in data


def test_health_check(client):
    """Test health check endpoint."""
    response = client.get("/health")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data


def test_weather_endpoint_missing_city(client):
    """Test weather endpoint without city parameter."""
    response = client.get("/weather")

    assert response.status_code == 422  # Validation error


@patch("app.services.weather_api.WeatherAPIClient.fetch_current_weather")
def test_weather_endpoint_success(mock_fetch, client, sample_weather_data):
    """Test successful weather request."""
    # Mock the API response
    mock_fetch.return_value = WeatherAPIResponse(**sample_weather_data)

    response = client.get("/weather?city=London")

    assert response.status_code == 200
    data = response.json()

    assert data["city"] == "London"
    assert data["country"] == "GB"
    assert "temperature" in data
    assert "humidity" in data
    assert "description" in data
    assert data["cached"] is False


@patch("app.services.weather_api.WeatherAPIClient.fetch_current_weather")
def test_weather_endpoint_caching(mock_fetch, client, sample_weather_data):
    """Test that weather data is cached."""
    from app.services.cache import cache_service

    # Clear cache before test
    cache_service.clear()

    mock_fetch.return_value = WeatherAPIResponse(**sample_weather_data)

    # First request - should hit API
    response1 = client.get("/weather?city=TestCity123")
    assert response1.status_code == 200
    assert response1.json()["cached"] is False

    # Second request - should use cache
    response2 = client.get("/weather?city=TestCity123")
    assert response2.status_code == 200
    assert response2.json()["cached"] is True

    # API should only be called once
    assert mock_fetch.call_count == 1

    # Clear cache after test
    cache_service.clear()


@patch("app.services.weather_api.WeatherAPIClient.fetch_current_weather")
def test_weather_endpoint_city_not_found(mock_fetch, client):
    """Test weather endpoint with non-existent city."""
    from app.services.weather_api import CityNotFoundError

    mock_fetch.side_effect = CityNotFoundError("City not found")

    response = client.get("/weather?city=InvalidCity")

    assert response.status_code == 404
    data = response.json()
    assert "error" in data["detail"]


@patch("app.services.weather_api.WeatherAPIClient.fetch_current_weather")
def test_weather_endpoint_api_error(mock_fetch, client):
    """Test weather endpoint when API fails."""
    from app.services.weather_api import APIConnectionError
    from app.services.cache import cache_service

    # Clear cache to ensure fresh request
    cache_service.clear()

    mock_fetch.side_effect = APIConnectionError("Connection failed")

    response = client.get("/weather?city=UniqueErrorCity456")

    assert response.status_code == 503


def test_stats_endpoint(client):
    """Test stats endpoint."""
    response = client.get("/stats")

    assert response.status_code == 200
    data = response.json()

    assert "cache" in data
    assert "events" in data


def test_clear_cache_endpoint(client):
    """Test cache clearing endpoint."""
    response = client.post("/cache/clear")

    assert response.status_code == 200
    data = response.json()
    assert "message" in data


def test_rate_limiting_headers(client):
    """Test that rate limiting headers are present."""
    response = client.get("/weather?city=London")

    # Rate limiting headers should be present
    assert "X-RateLimit-Limit" in response.headers
    assert "X-RateLimit-Remaining" in response.headers
    assert "X-RateLimit-Window" in response.headers


def test_openapi_docs(client):
    """Test that OpenAPI documentation is accessible."""
    response = client.get("/openapi.json")

    assert response.status_code == 200
    data = response.json()

    assert "openapi" in data
    assert "info" in data
    assert "paths" in data
    assert "/weather" in data["paths"]
