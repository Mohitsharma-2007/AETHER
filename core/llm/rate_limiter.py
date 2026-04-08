# core/llm/rate_limiter.py
"""Rate limiter with exponential backoff for OpenRouter free tier."""

import asyncio
from collections import deque
import time
import structlog

logger = structlog.get_logger()


class RateLimiter:
    """
    OpenRouter free tier: ~20 requests/min per model.
    Strategy: queue requests, retry with exponential backoff.
    """

    def __init__(self, requests_per_minute: int = 15):
        self.rpm = requests_per_minute
        self.timestamps: deque[float] = deque()

    async def wait_if_needed(self):
        now = time.time()

        # Remove timestamps older than 60s
        while self.timestamps and now - self.timestamps[0] > 60:
            self.timestamps.popleft()

        if len(self.timestamps) >= self.rpm:
            wait_time = 60 - (now - self.timestamps[0]) + 0.5
            logger.info("rate_limit_wait", wait_seconds=round(wait_time, 1))
            await asyncio.sleep(wait_time)

        self.timestamps.append(time.time())


async def call_with_retry(llm_func, *args, max_retries: int = 3, **kwargs):
    """Call an LLM function with exponential backoff on rate-limit errors."""
    for attempt in range(max_retries):
        try:
            return await llm_func(*args, **kwargs)
        except Exception as e:
            if "429" in str(e) or "rate" in str(e).lower():
                wait = 2**attempt * 5  # 5, 10, 20 seconds
                logger.warning(
                    "rate_limited_retry",
                    wait_seconds=wait,
                    attempt=attempt + 1,
                    max_retries=max_retries,
                )
                await asyncio.sleep(wait)
            else:
                raise
    raise Exception("Max retries exceeded for LLM call")
