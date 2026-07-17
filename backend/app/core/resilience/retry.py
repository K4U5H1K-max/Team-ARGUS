"""
Retry & Circuit Breaker Logic (Phase 8).

Implements exponential backoff for transient failures in subscriber processing.
"""

import asyncio
import structlog
from typing import Callable, Any

logger = structlog.get_logger(__name__)

async def with_retry(
    func: Callable, 
    *args, 
    max_retries: int = 3, 
    base_delay: float = 1.0, 
    **kwargs
) -> Any:
    """
    Executes a function with exponential backoff.
    Raises the final exception if all retries fail.
    """
    retries = 0
    while retries < max_retries:
        try:
            return await func(*args, **kwargs)
        except Exception as e:
            retries += 1
            if retries >= max_retries:
                logger.error("max_retries_exceeded", func=func.__name__, error=str(e))
                raise e
            
            delay = base_delay * (2 ** (retries - 1))
            logger.warning("retry_attempt", func=func.__name__, attempt=retries, delay=delay)
            await asyncio.sleep(delay)
