from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""

    openweather_api_key: str
    openweather_base_url: str = "https://api.openweathermap.org/data/2.5"

    app_title: str = "Weather Forecast API"
    app_version: str = "1.0.0"
    debug: bool = True

    data_folder: Path = Path("./data")
    log_db_path: Path = Path("./data/events.db")
    cache_expiry_minutes: int = 5

    rate_limit_requests: int = 100
    rate_limit_window_seconds: int = 3600

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.data_folder.mkdir(parents=True, exist_ok=True)


settings = Settings()
