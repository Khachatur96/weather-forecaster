# Weather Forecast API

A production-ready FastAPI service that fetches weather data from OpenWeatherMap with caching, event logging, and rate limiting.

**GitHub Repository:** https://github.com/Khachatur96/weather-forecaster

## Features

- **Current Weather Data**: Fetch real-time weather information for any city
- **Smart Caching**: 5-minute cache to reduce API calls and improve response times
- **Event Logging**: SQLite database logging all API requests and responses
- **Storage**: JSON file storage for all weather responses
- **Rate Limiting**: Prevent API abuse with configurable rate limits
- **Async Operations**: Fully asynchronous for optimal performance
- **Docker Support**: Easy deployment with Docker and docker-compose
- **Comprehensive Testing**: Unit and integration tests with pytest
- **CI/CD Pipeline**: GitHub Actions for automated testing and deployment
- **API Documentation**: Auto-generated interactive docs with Swagger UI

## Quick Start

### Prerequisites

- Python 3.10+ OR Docker
- OpenWeatherMap API key (get one free at [openweathermap.org](https://openweathermap.org/api))

### Option 1: Docker (Recommended)

1. **Clone the repository**
   ```bash
   git clone https://github.com/Khachatur96/weather-forecaster.git
   cd weather-forecaster
   ```

2. **Create .env file**
   ```bash
   cp .env.example .env
   ```

   Edit `.env` and add your OpenWeatherMap API key:
   ```env
   OPENWEATHER_API_KEY=your_actual_api_key_here
   ```

3. **Run with docker-compose**
   ```bash
   docker-compose up -d
   ```

4. **Access the API**
   - API: http://localhost:8000
   - Interactive Docs: http://localhost:8000/docs
   - Alternative Docs: http://localhost:8000/redoc

### Option 2: Local Development

1. **Clone and setup virtual environment**
   ```bash
   git clone https://github.com/Khachatur96/weather-forecaster.git
   cd weather-forecaster
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Create .env file**
   ```bash
   cp .env.example .env
   ```
   Edit `.env` with your API key.

4. **Run the application**
   ```bash
   uvicorn app.main:app --reload
   ```

5. **Access the API**
   - API: http://localhost:8000
   - Interactive Docs: http://localhost:8000/docs

## API Endpoints

### GET /weather
Get current weather data for a city.

**Query Parameters:**
- `city` (required): Name of the city (e.g., "London", "New York")

**Example Request:**
```bash
curl "http://localhost:8000/weather?city=London"
```

**Example Response:**
```json
{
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
  "cached": false
}
```

**Response Headers:**
- `X-RateLimit-Limit`: Maximum requests allowed
- `X-RateLimit-Remaining`: Remaining requests in current window
- `X-RateLimit-Window`: Time window in seconds

### GET /stats
Get API usage statistics.

**Example Request:**
```bash
curl "http://localhost:8000/stats"
```

**Example Response:**
```json
{
  "cache": {
    "total_entries": 5,
    "active_entries": 5,
    "expired_entries": 0,
    "expiry_minutes": 5
  },
  "events": {
    "total_events": 25,
    "successful_events": 23,
    "cached_events": 12,
    "unique_cities": 8,
    "cache_hit_rate": "48.00%"
  }
}
```

### POST /cache/clear
Clear all cached weather data.

**Example Request:**
```bash
curl -X POST "http://localhost:8000/cache/clear"
```

### GET /health
Health check endpoint.

### GET /
Root endpoint with API information.

## Configuration

All configuration can be set via environment variables in the `.env` file:

```env
# OpenWeatherMap API Configuration
OPENWEATHER_API_KEY=your_api_key_here
OPENWEATHER_BASE_URL=https://api.openweathermap.org/data/2.5

# Application Settings
APP_TITLE=Weather Forecast API
APP_VERSION=1.0.0
DEBUG=True

# Storage Settings
DATA_FOLDER=./data
LOG_DB_PATH=./data/events.db

# Cache Settings
CACHE_EXPIRY_MINUTES=5

# Rate Limiting
RATE_LIMIT_REQUESTS=100
RATE_LIMIT_WINDOW_SECONDS=3600
```

## Project Structure

```
Weather-forecaster/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application entry point
│   ├── config.py            # Configuration management
│   ├── schemas.py           # Pydantic models
│   ├── routes.py            # API endpoints
│   ├── middleware/
│   │   ├── __init__.py
│   │   └── rate_limit.py    # Rate limiting middleware
│   └── services/
│       ├── __init__.py
│       ├── weather_api.py   # OpenWeatherMap client
│       ├── cache.py         # Caching service
│       ├── storage.py       # File storage service
│       └── logging_service.py # Event logging service
├── tests/
│   ├── __init__.py
│   ├── conftest.py          # Pytest fixtures
│   ├── test_api.py          # API endpoint tests
│   ├── test_cache.py        # Cache service tests
│   ├── test_storage.py      # Storage service tests
│   └── test_logging_service.py # Logging service tests
├── data/                    # Weather data and logs (created at runtime)
├── .github/
│   └── workflows/
│       └── ci.yml           # GitHub Actions CI/CD
├── .env.example             # Example environment variables
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── pytest.ini
└── README.md
```

## Testing

### Run all tests
```bash
pytest
```

### Run with coverage
```bash
pytest --cov=app --cov-report=html
```

### Run specific test file
```bash
pytest tests/test_api.py -v
```

### Run only unit tests
```bash
pytest tests/test_cache.py tests/test_storage.py -v
```

## Development

### Code Formatting
```bash
black app tests
```

### Type Checking (optional)
```bash
pip install mypy
mypy app
```

### Running with Auto-reload
```bash
uvicorn app.main:app --reload --log-level debug
```

## Docker Commands

### Build image
```bash
docker build -t weather-api .
```

### Run container
```bash
docker run -p 8000:8000 --env-file .env weather-api
```

### View logs
```bash
docker-compose logs -f
```

### Stop services
```bash
docker-compose down
```

### Rebuild and restart
```bash
docker-compose up -d --build
```

## Architecture

### Components

1. **FastAPI Application** (`main.py`)
   - Application initialization
   - Middleware configuration
   - Route registration
   - Lifespan management

2. **Weather API Client** (`services/weather_api.py`)
   - Async HTTP requests to OpenWeatherMap
   - Error handling and retries
   - Response parsing and validation

3. **Cache Service** (`services/cache.py`)
   - In-memory cache with TTL
   - Automatic expiry cleanup
   - Cache statistics

4. **Storage Service** (`services/storage.py`)
   - Async file operations
   - JSON serialization
   - File naming conventions

5. **Event Logging** (`services/logging_service.py`)
   - SQLite database for events
   - Async database operations
   - Query and statistics APIs

6. **Rate Limiting** (`middleware/rate_limit.py`)
   - IP-based rate limiting
   - Sliding window algorithm
   - Configurable limits

### Data Flow

1. Client makes request to `/weather?city=London`
2. Rate limiting middleware checks request quota
3. Cache is checked for recent data (<5 minutes old)
4. If cache miss, fetch from OpenWeatherMap API
5. Save response to JSON file in `/data` folder
6. Log event to SQLite database
7. Cache the response for future requests
8. Return formatted response to client

## Error Handling

The API returns appropriate HTTP status codes:

- `200 OK`: Successful request
- `404 Not Found`: City not found
- `422 Unprocessable Entity`: Invalid request parameters
- `429 Too Many Requests`: Rate limit exceeded
- `500 Internal Server Error`: Unexpected error
- `503 Service Unavailable`: External API unavailable

All errors return a JSON response with error details:
```json
{
  "detail": {
    "error": "City not found",
    "detail": "The city 'InvalidCity' could not be found in the weather database"
  }
}
```

## Production Considerations

### Security
- Use environment variables for sensitive data
- Implement authentication/authorization if needed
- Use HTTPS in production
- Configure CORS appropriately
- Keep dependencies updated

### Performance
- Cache expiry tuned for your use case
- Rate limits configured per your needs
- Consider Redis for distributed caching
- Use connection pooling for database

### Monitoring
- Check `/health` endpoint regularly
- Monitor `/stats` for cache performance
- Set up log aggregation
- Track API response times

### Scaling
- Run multiple instances behind load balancer
- Use external cache (Redis/Memcached)
- Use external database (PostgreSQL)
- Consider message queue for event logging

## License

MIT License - feel free to use this project for learning or production.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and ensure they pass
5. Submit a pull request

## Support

For issues and questions:
- Create an issue on GitHub
- Check the API documentation at `/docs`
- Review the test files for usage examples

---

Built with FastAPI, Python, and love for clean code.