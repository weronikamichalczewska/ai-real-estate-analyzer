"""Scraper utilities: retry logic, rate limiting, request helpers."""
import asyncio
import random
import time
from functools import wraps
from typing import Any, Callable, Optional, Type

import httpx
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
    before_sleep_log,
)
import logging

from app.scraper.user_agents import get_random_headers
from app.utils.logger import get_logger

logger = get_logger(__name__)

# ─────────────────────────────────────────────
# Retry decorator
# ─────────────────────────────────────────────
def with_retry(
    max_attempts: int = 3,
    min_wait: float = 1.0,
    max_wait: float = 10.0,
    exceptions: tuple = (httpx.RequestError, httpx.TimeoutException, Exception),
):
    """Decorator: exponential backoff retry for async scraper methods."""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args, **kwargs):
            attempt = 0
            last_exc = None
            while attempt < max_attempts:
                try:
                    return await func(*args, **kwargs)
                except exceptions as e:
                    attempt += 1
                    last_exc = e
                    if attempt < max_attempts:
                        wait = min(min_wait * (2 ** (attempt - 1)), max_wait)
                        jitter = random.uniform(0, wait * 0.2)
                        logger.warning(
                            "scraper_retry",
                            func=func.__name__,
                            attempt=attempt,
                            wait=round(wait + jitter, 2),
                            error=str(e),
                        )
                        await asyncio.sleep(wait + jitter)
            raise last_exc
        return wrapper
    return decorator


# ─────────────────────────────────────────────
# Token Bucket Rate Limiter
# ─────────────────────────────────────────────
class RateLimiter:
    """Async token bucket rate limiter."""

    def __init__(self, rate: float = 2.0, burst: int = 5):
        """
        Args:
            rate: Requests per second.
            burst: Maximum burst size (bucket capacity).
        """
        self.rate = rate
        self.burst = burst
        self._tokens = burst
        self._last_refill = time.monotonic()
        self._lock = asyncio.Lock()

    async def acquire(self) -> None:
        """Wait until a token is available."""
        async with self._lock:
            now = time.monotonic()
            elapsed = now - self._last_refill
            self._tokens = min(
                self.burst,
                self._tokens + elapsed * self.rate,
            )
            self._last_refill = now

            if self._tokens < 1:
                wait = (1 - self._tokens) / self.rate
                logger.debug("rate_limiter_wait", wait=round(wait, 2))
                await asyncio.sleep(wait)
                self._tokens = 0
            else:
                self._tokens -= 1


# ─────────────────────────────────────────────
# HTTP helper
# ─────────────────────────────────────────────
async def fetch_html(
    url: str,
    timeout: int = 30,
    rate_limiter: Optional[RateLimiter] = None,
) -> Optional[str]:
    """Fetch HTML content from a URL with rotating headers."""
    if rate_limiter:
        await rate_limiter.acquire()

    headers = get_random_headers()

    try:
        async with httpx.AsyncClient(
            follow_redirects=True,
            timeout=timeout,
            headers=headers,
        ) as client:
            response = await client.get(url)
            response.raise_for_status()
            return response.text
    except httpx.HTTPStatusError as e:
        logger.warning("fetch_http_error", url=url, status=e.response.status_code)
        return None
    except Exception as e:
        logger.error("fetch_error", url=url, error=str(e))
        return None


async def random_delay(min_s: float = 0.5, max_s: float = 2.5) -> None:
    """Sleep a random amount to mimic human browsing."""
    delay = random.uniform(min_s, max_s)
    await asyncio.sleep(delay)
