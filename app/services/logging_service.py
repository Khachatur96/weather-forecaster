import aiosqlite
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any
from app.config import settings


class EventLoggingService:
    """Logs all weather API events to SQLite database."""

    def __init__(self, db_path: Path = None):
        self.db_path = db_path or settings.log_db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialized = False

    async def initialize(self):
        """Create database tables if they don't exist."""
        if self._initialized:
            return

        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                CREATE TABLE IF NOT EXISTS weather_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    city TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    file_path TEXT,
                    cached BOOLEAN DEFAULT 0,
                    status TEXT DEFAULT 'success',
                    error_message TEXT,
                    created_at TEXT NOT NULL
                )
            """)
            await db.execute(
                "CREATE INDEX IF NOT EXISTS idx_city ON weather_events(city)"
            )
            await db.execute(
                "CREATE INDEX IF NOT EXISTS idx_timestamp ON weather_events(timestamp)"
            )
            await db.commit()

        self._initialized = True

    async def log_event(
        self,
        city: str,
        timestamp: datetime,
        file_path: Optional[str] = None,
        cached: bool = False,
        status: str = "success",
        error_message: Optional[str] = None,
    ) -> int:
        """Log a weather API event to database."""
        await self.initialize()

        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                """
                INSERT INTO weather_events
                (city, timestamp, file_path, cached, status, error_message, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
                (
                    city,
                    timestamp.isoformat(),
                    file_path,
                    cached,
                    status,
                    error_message,
                    datetime.utcnow().isoformat(),
                ),
            )
            await db.commit()
            return cursor.lastrowid

    async def get_recent_events(
        self, city: Optional[str] = None, limit: int = 100
    ) -> List[Dict[str, Any]]:
        """Get recent events, optionally filtered by city."""
        await self.initialize()

        try:
            async with aiosqlite.connect(self.db_path) as db:
                db.row_factory = aiosqlite.Row

                if city:
                    cursor = await db.execute(
                        "SELECT * FROM weather_events WHERE city = ? ORDER BY created_at DESC LIMIT ?",
                        (city, limit),
                    )
                else:
                    cursor = await db.execute(
                        "SELECT * FROM weather_events ORDER BY created_at DESC LIMIT ?",
                        (limit,),
                    )

                rows = await cursor.fetchall()
                return [dict(row) for row in rows]
        except Exception:
            return []

    async def get_event_stats(self) -> Dict[str, Any]:
        """Get statistics about logged events."""
        await self.initialize()

        try:
            async with aiosqlite.connect(self.db_path) as db:
                cursor = await db.execute("SELECT COUNT(*) FROM weather_events")
                total = (await cursor.fetchone())[0]

                cursor = await db.execute(
                    "SELECT COUNT(*) FROM weather_events WHERE status = 'success'"
                )
                successful = (await cursor.fetchone())[0]

                cursor = await db.execute(
                    "SELECT COUNT(*) FROM weather_events WHERE cached = 1"
                )
                cached = (await cursor.fetchone())[0]

                cursor = await db.execute(
                    "SELECT COUNT(DISTINCT city) FROM weather_events"
                )
                unique_cities = (await cursor.fetchone())[0]

                return {
                    "total_events": total,
                    "successful_events": successful,
                    "cached_events": cached,
                    "unique_cities": unique_cities,
                    "cache_hit_rate": (
                        f"{(cached / total * 100):.2f}%" if total > 0 else "0%"
                    ),
                }
        except Exception:
            return {}


logging_service = EventLoggingService()
