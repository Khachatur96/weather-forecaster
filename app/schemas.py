"""Pydantic schemas for weather data."""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class Coordinates(BaseModel):
    """Geographic coordinates."""

    lon: float = Field(..., description="Longitude")
    lat: float = Field(..., description="Latitude")


class WeatherCondition(BaseModel):
    """Weather condition details."""

    id: int = Field(..., description="Weather condition id")
    main: str = Field(
        ..., description="Group of weather parameters (Rain, Snow, Extreme etc.)"
    )
    description: str = Field(..., description="Weather condition description")
    icon: str = Field(..., description="Weather icon id")


class MainWeatherData(BaseModel):
    """Main weather measurements."""

    temp: float = Field(..., description="Temperature in Kelvin")
    feels_like: float = Field(..., description="Temperature feels like in Kelvin")
    temp_min: float = Field(..., description="Minimum temperature in Kelvin")
    temp_max: float = Field(..., description="Maximum temperature in Kelvin")
    pressure: int = Field(..., description="Atmospheric pressure in hPa")
    humidity: int = Field(..., description="Humidity percentage")
    sea_level: Optional[int] = Field(
        None, description="Atmospheric pressure on sea level, hPa"
    )
    grnd_level: Optional[int] = Field(
        None, description="Atmospheric pressure on ground level, hPa"
    )


class Wind(BaseModel):
    """Wind information."""

    speed: float = Field(..., description="Wind speed in meter/sec")
    deg: int = Field(..., description="Wind direction in degrees")
    gust: Optional[float] = Field(None, description="Wind gust in meter/sec")


class Clouds(BaseModel):
    """Cloudiness information."""

    all: int = Field(..., description="Cloudiness percentage")


class Rain(BaseModel):
    """Rain volume information."""

    one_h: Optional[float] = Field(
        None, alias="1h", description="Rain volume for last 1 hour, mm"
    )
    three_h: Optional[float] = Field(
        None, alias="3h", description="Rain volume for last 3 hours, mm"
    )


class Snow(BaseModel):
    """Snow volume information."""

    one_h: Optional[float] = Field(
        None, alias="1h", description="Snow volume for last 1 hour, mm"
    )
    three_h: Optional[float] = Field(
        None, alias="3h", description="Snow volume for last 3 hours, mm"
    )


class Sys(BaseModel):
    """System information."""

    type: Optional[int] = Field(None, description="Internal parameter")
    id: Optional[int] = Field(None, description="Internal parameter")
    country: str = Field(..., description="Country code (GB, JP etc.)")
    sunrise: int = Field(..., description="Sunrise time, unix, UTC")
    sunset: int = Field(..., description="Sunset time, unix, UTC")


class WeatherAPIResponse(BaseModel):
    """Complete weather API response from OpenWeatherMap."""

    coord: Coordinates
    weather: List[WeatherCondition]
    base: str = Field(..., description="Internal parameter")
    main: MainWeatherData
    visibility: Optional[int] = Field(None, description="Visibility in meters")
    wind: Wind
    clouds: Clouds
    rain: Optional[Rain] = None
    snow: Optional[Snow] = None
    dt: int = Field(..., description="Time of data calculation, unix, UTC")
    sys: Sys
    timezone: int = Field(..., description="Shift in seconds from UTC")
    id: int = Field(..., description="City ID")
    name: str = Field(..., description="City name")
    cod: int = Field(..., description="Internal parameter")


class WeatherResponse(BaseModel):
    """Simplified weather response for API consumers."""

    city: str = Field(..., description="City name")
    country: str = Field(..., description="Country code")
    temperature: float = Field(..., description="Temperature in Celsius")
    feels_like: float = Field(..., description="Feels like temperature in Celsius")
    temp_min: float = Field(..., description="Minimum temperature in Celsius")
    temp_max: float = Field(..., description="Maximum temperature in Celsius")
    pressure: int = Field(..., description="Atmospheric pressure in hPa")
    humidity: int = Field(..., description="Humidity percentage")
    description: str = Field(..., description="Weather description")
    wind_speed: float = Field(..., description="Wind speed in m/s")
    clouds: int = Field(..., description="Cloudiness percentage")
    timestamp: datetime = Field(..., description="Data timestamp")
    cached: bool = Field(False, description="Whether data was served from cache")

    class Config:
        """Pydantic config."""

        json_schema_extra = {
            "example": {
                "city": "London",
                "country": "GB",
                "temperature": 15.5,
                "feels_like": 14.2,
                "temp_min": 13.0,
                "temp_max": 17.0,
                "pressure": 1013,
                "humidity": 72,
                "description": "scattered clouds",
                "wind_speed": 3.5,
                "clouds": 40,
                "timestamp": "2024-01-15T12:00:00",
                "cached": False,
            }
        }


class ErrorResponse(BaseModel):
    """Error response schema."""

    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Detailed error information")

    class Config:
        """Pydantic config."""

        json_schema_extra = {
            "example": {
                "error": "City not found",
                "detail": "The specified city could not be found in the weather database",
            }
        }
