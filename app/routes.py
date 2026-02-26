from fastapi import APIRouter, Query, HTTPException
from datetime import datetime

from app.schemas import WeatherResponse, ErrorResponse
from app.services.weather_api import (
    weather_api_client,
    CityNotFoundError,
    APIConnectionError,
    WeatherAPIError,
)
from app.services.cache import cache_service
from app.services.storage import storage_service
from app.services.logging_service import logging_service

router = APIRouter()


@router.get(
    "/weather",
    response_model=WeatherResponse,
    responses={
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
        503: {"model": ErrorResponse},
    },
    summary="Get weather for a city",
    description="Returns current weather data. Cached for 5 minutes.",
)
async def get_weather(
    city: str = Query(..., min_length=1, max_length=100, examples=["London"])
):
    """Fetch weather data for a city with caching and error handling."""
    cached_data = cache_service.get(city)
    if cached_data:
        await logging_service.log_event(
            city=city, timestamp=datetime.utcnow(), cached=True, status="success"
        )
        cached_data["cached"] = True
        return WeatherResponse(**cached_data)

    try:
        api_response = await weather_api_client.fetch_current_weather(city)
        weather_response = weather_api_client.convert_to_response(
            api_response, cached=False
        )

        response_dict = weather_response.model_dump()
        file_path = await storage_service.save_weather_data(
            city=city, data=response_dict, timestamp=weather_response.timestamp
        )
        cache_service.set(city, response_dict)

        await logging_service.log_event(
            city=city,
            timestamp=weather_response.timestamp,
            file_path=file_path,
            cached=False,
            status="success",
        )

        return weather_response

    except CityNotFoundError as e:
        await logging_service.log_event(
            city=city,
            timestamp=datetime.utcnow(),
            cached=False,
            status="error",
            error_message=str(e),
        )
        raise HTTPException(
            status_code=404,
            detail={
                "error": "City not found",
                "detail": f"The city '{city}' could not be found",
            },
        )

    except APIConnectionError as e:
        await logging_service.log_event(
            city=city,
            timestamp=datetime.utcnow(),
            cached=False,
            status="error",
            error_message=str(e),
        )
        raise HTTPException(
            status_code=503,
            detail={
                "error": "Weather API unavailable",
                "detail": "Unable to connect to weather provider",
            },
        )

    except WeatherAPIError as e:
        await logging_service.log_event(
            city=city,
            timestamp=datetime.utcnow(),
            cached=False,
            status="error",
            error_message=str(e),
        )
        raise HTTPException(
            status_code=500, detail={"error": "Weather API error", "detail": str(e)}
        )

    except Exception as e:
        await logging_service.log_event(
            city=city,
            timestamp=datetime.utcnow(),
            cached=False,
            status="error",
            error_message=str(e),
        )
        raise HTTPException(
            status_code=500,
            detail={
                "error": "Internal server error",
                "detail": "An unexpected error occurred",
            },
        )


@router.get("/stats", summary="API usage statistics")
async def get_stats():
    """Get cache and event statistics for monitoring."""
    cache_stats = cache_service.get_stats()
    event_stats = await logging_service.get_event_stats()
    return {"cache": cache_stats, "events": event_stats}


@router.post("/cache/clear", summary="Clear the cache")
async def clear_cache():
    """Clear all cached weather data."""
    cache_service.clear()
    return {"message": "Cache cleared successfully"}
