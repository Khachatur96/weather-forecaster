import json
import aiofiles
from datetime import datetime
from pathlib import Path
from typing import Dict, Any
from app.config import settings


class StorageService:
    """Handles saving weather data to JSON files."""

    def __init__(self, data_folder: Path = None):
        self.data_folder = data_folder or settings.data_folder
        self.data_folder.mkdir(parents=True, exist_ok=True)

    async def save_weather_data(
        self, city: str, data: Dict[str, Any], timestamp: datetime = None
    ) -> str:
        """Save weather data to a JSON file with timestamp in filename."""
        if timestamp is None:
            timestamp = datetime.utcnow()

        filename = f"{city.lower().replace(' ', '_')}_{timestamp.strftime('%Y%m%d_%H%M%S')}.json"
        file_path = self.data_folder / filename

        try:
            async with aiofiles.open(file_path, mode="w", encoding="utf-8") as f:
                await f.write(json.dumps(data, indent=2, default=str))
            return str(file_path)
        except Exception as e:
            raise IOError(f"Failed to save weather data: {e}")

    async def load_weather_data(self, file_path: str) -> Dict[str, Any]:
        """Load weather data from JSON file."""
        async with aiofiles.open(file_path, mode="r", encoding="utf-8") as f:
            content = await f.read()
            return json.loads(content)

    def get_latest_file_for_city(self, city: str) -> Path | None:
        """Find the most recent weather file for a city."""
        pattern = f"{city.lower().replace(' ', '_')}_*.json"
        matching_files = sorted(
            self.data_folder.glob(pattern),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )
        return matching_files[0] if matching_files else None


storage_service = StorageService()
