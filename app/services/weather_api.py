import httpx
from datetime import datetime
from app.config import settings
from app.schemas import WeatherAPIResponse, WeatherResponse


class WeatherAPIError(Exception):
    """Base exception for weather API errors."""

    pass


class CityNotFoundError(WeatherAPIError):
    """Raised when city is not found."""

    pass


class APIConnectionError(WeatherAPIError):
    """Raised when API connection fails."""

    pass


class WeatherAPIClient:
    """Client for fetching weather from OpenWeatherMap."""

    def __init__(
        self, api_key: str = None, base_url: str = None, timeout: float = 10.0
    ):
        self.api_key = api_key or settings.openweather_api_key
        self.base_url = base_url or settings.openweather_base_url
        self.timeout = timeout

    async def fetch_current_weather(self, city: str) -> WeatherAPIResponse:
        """Fetch current weather data from OpenWeatherMap API."""
        url = f"{self.base_url}/weather"
        params = {"q": city, "appid": self.api_key, "units": "standard"}

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(url, params=params)

                if response.status_code == 404:
                    raise CityNotFoundError(f"City '{city}' not found")
                if response.status_code == 401:
                    raise WeatherAPIError("Invalid API key")
                if response.status_code != 200:
                    raise WeatherAPIError(
                        f"API request failed with status {response.status_code}"
                    )

                return WeatherAPIResponse(**response.json())

        except httpx.TimeoutException as e:
            raise APIConnectionError(f"Request timeout: {e}")
        except httpx.RequestError as e:
            raise APIConnectionError(f"Failed to connect to weather API: {e}")
        except (CityNotFoundError, WeatherAPIError):
            raise
        except Exception as e:
            raise WeatherAPIError(f"Unexpected error: {e}")

    def convert_to_response(
        self, api_data: WeatherAPIResponse, cached: bool = False
    ) -> WeatherResponse:
        """Convert API response to simplified format with Celsius temperatures."""
        temp_celsius = api_data.main.temp - 273.15
        feels_like_celsius = api_data.main.feels_like - 273.15
        temp_min_celsius = api_data.main.temp_min - 273.15
        temp_max_celsius = api_data.main.temp_max - 273.15

        return WeatherResponse(
            city=api_data.name,
            country=api_data.sys.country,
            temperature=round(temp_celsius, 2),
            feels_like=round(feels_like_celsius, 2),
            temp_min=round(temp_min_celsius, 2),
            temp_max=round(temp_max_celsius, 2),
            pressure=api_data.main.pressure,
            humidity=api_data.main.humidity,
            description=api_data.weather[0].description if api_data.weather else "N/A",
            wind_speed=api_data.wind.speed,
            clouds=api_data.clouds.all,
            timestamp=datetime.fromtimestamp(api_data.dt),
            cached=cached,
        )


weather_api_client = WeatherAPIClient()
