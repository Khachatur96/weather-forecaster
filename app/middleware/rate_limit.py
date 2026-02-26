from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
from datetime import datetime, timedelta
from collections import defaultdict
from typing import Dict, List
from app.config import settings


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Rate limiting based on client IP address."""

    def __init__(self, app, requests: int = None, window_seconds: int = None):
        super().__init__(app)
        self.max_requests = requests or settings.rate_limit_requests
        self.window_seconds = window_seconds or settings.rate_limit_window_seconds
        self._client_requests: Dict[str, List[datetime]] = defaultdict(list)

    def _get_client_ip(self, request: Request) -> str:
        """Extract client IP from request headers or connection."""
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            return forwarded.split(",")[0].strip()

        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip

        return request.client.host if request.client else "unknown"

    def _clean_old_requests(self, client_ip: str, current_time: datetime):
        """Remove requests outside the time window."""
        cutoff_time = current_time - timedelta(seconds=self.window_seconds)
        self._client_requests[client_ip] = [
            req_time
            for req_time in self._client_requests[client_ip]
            if req_time > cutoff_time
        ]

    def _is_rate_limited(self, client_ip: str) -> bool:
        """Check if client exceeded rate limit."""
        current_time = datetime.utcnow()
        self._clean_old_requests(client_ip, current_time)

        request_count = len(self._client_requests[client_ip])
        if request_count >= self.max_requests:
            return True

        self._client_requests[client_ip].append(current_time)
        return False

    def _get_remaining_requests(self, client_ip: str) -> int:
        """Calculate remaining requests for client."""
        return max(0, self.max_requests - len(self._client_requests[client_ip]))

    async def dispatch(self, request: Request, call_next):
        """Handle incoming request with rate limiting."""
        if request.url.path in ["/", "/health", "/docs", "/redoc", "/openapi.json"]:
            return await call_next(request)

        client_ip = self._get_client_ip(request)

        if self._is_rate_limited(client_ip):
            return JSONResponse(
                status_code=429,
                content={
                    "error": "Rate limit exceeded",
                    "detail": f"Maximum {self.max_requests} requests per {self.window_seconds} seconds",
                },
                headers={"Retry-After": str(self.window_seconds)},
            )

        response = await call_next(request)
        remaining = self._get_remaining_requests(client_ip)
        response.headers["X-RateLimit-Limit"] = str(self.max_requests)
        response.headers["X-RateLimit-Remaining"] = str(remaining)
        response.headers["X-RateLimit-Window"] = str(self.window_seconds)

        return response
