"""Rate limiting for ClickUp API (Free Tier compatible)"""

import time
from collections import deque
from datetime import datetime, timedelta
from typing import Dict, Optional
import logging

logger = logging.getLogger(__name__)


class RateLimiter:
    """
    Token bucket rate limiter with time-based windows.
    Ensures compliance with ClickUp Free Tier limits.
    """
    
    def __init__(self, config: Dict):
        """
        Initialize rate limiter with configuration.
        
        Args:
            config: Configuration dictionary
        """
        rate_config = config.get('clickup', {}).get('rate_limits', {})
        
        self.requests_per_minute = rate_config.get('requests_per_minute', 60)
        self.requests_per_hour = rate_config.get('requests_per_hour', 300)
        self.delay_between_calls = rate_config.get('delay_between_calls', 0.3)
        self.max_retries = rate_config.get('max_retries', 3)
        self.exponential_backoff = rate_config.get('exponential_backoff', True)
        
        # Track request timestamps
        self.minute_requests = deque()
        self.hour_requests = deque()
        self.last_request_time: Optional[datetime] = None
    
    def wait_if_needed(self) -> None:
        """Wait if rate limits would be exceeded."""
        now = datetime.now()
        
        # Clean old requests from tracking windows
        self._clean_old_requests(now)
        
        # Check if we need to wait for minute limit
        if len(self.minute_requests) >= self.requests_per_minute:
            oldest = self.minute_requests[0]
            wait_time = 60 - (now - oldest).total_seconds()
            if wait_time > 0:
                logger.debug(f"⏳ Minute limit reached, waiting {wait_time:.1f}s")
                time.sleep(wait_time + 0.1)
                now = datetime.now()
                self._clean_old_requests(now)
        
        # Check if we need to wait for hour limit
        if len(self.hour_requests) >= self.requests_per_hour:
            oldest = self.hour_requests[0]
            wait_time = 3600 - (now - oldest).total_seconds()
            if wait_time > 0:
                logger.debug(f"⏳ Hour limit reached, waiting {wait_time:.1f}s")
                time.sleep(wait_time + 0.1)
                now = datetime.now()
                self._clean_old_requests(now)
        
        # Enforce minimum delay between calls
        if self.last_request_time:
            elapsed = (now - self.last_request_time).total_seconds()
            if elapsed < self.delay_between_calls:
                time.sleep(self.delay_between_calls - elapsed)
                now = datetime.now()
        
        # Record this request
        self.minute_requests.append(now)
        self.hour_requests.append(now)
        self.last_request_time = now
    
    def _clean_old_requests(self, now: datetime) -> None:
        """Remove requests outside the time windows."""
        minute_ago = now - timedelta(seconds=60)
        hour_ago = now - timedelta(seconds=3600)
        
        while self.minute_requests and self.minute_requests[0] < minute_ago:
            self.minute_requests.popleft()
        
        while self.hour_requests and self.hour_requests[0] < hour_ago:
            self.hour_requests.popleft()
    
    def handle_429(self, retry_count: int) -> float:
        """
        Handle rate limit response (429).
        
        Args:
            retry_count: Current retry attempt number
            
        Returns:
            Wait time in seconds
        """
        if self.exponential_backoff:
            wait_time = min(2 ** retry_count, 60)  # Cap at 60 seconds
        else:
            wait_time = 30
        
        logger.warning(f" Rate limited (429), waiting {wait_time}s (retry {retry_count}/{self.max_retries})")
        time.sleep(wait_time)
        return wait_time
    
    def get_stats(self) -> Dict[str, int]:
        """
        Get current rate limit statistics.
        
        Returns:
            Dictionary with rate limit statistics
        """
        now = datetime.now()
        self._clean_old_requests(now)
        
        return {
            'requests_last_minute': len(self.minute_requests),
            'requests_last_hour': len(self.hour_requests),
            'minute_capacity_remaining': self.requests_per_minute - len(self.minute_requests),
            'hour_capacity_remaining': self.requests_per_hour - len(self.hour_requests),
        }
    
    def log_stats(self) -> None:
        """Log current rate limit stats."""
        stats = self.get_stats()
        logger.info(
            f" Rate limits: {stats['requests_last_minute']}/{self.requests_per_minute} per min, "
            f"{stats['requests_last_hour']}/{self.requests_per_hour} per hour"
        )
