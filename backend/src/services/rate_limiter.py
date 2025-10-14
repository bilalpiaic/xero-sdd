"""
Rate limiting service for protecting API endpoints
"""
import time
from collections import defaultdict
from typing import Dict, Any
from fastapi import HTTPException, status
from ..services.data_validator import APIException


class RateLimiter:
    """
    Simple rate limiter to prevent abuse of API endpoints
    """
    
    def __init__(self):
        # Dictionary to store request timestamps for each IP/client
        self.requests = defaultdict(list)
        # Default limits (can be configured)
        self.max_requests_per_minute = 60
        self.max_requests_per_hour = 1000
    
    def is_allowed(self, client_identifier: str, window_minutes: int = 1, max_requests: int = 60) -> bool:
        """
        Check if a client is allowed to make a request based on rate limiting rules
        """
        now = time.time()
        # Clean old requests outside the window
        cutoff = now - (window_minutes * 60)
        self.requests[client_identifier] = [
            req_time for req_time in self.requests[client_identifier] 
            if req_time > cutoff
        ]
        
        # Check if client has exceeded the limit
        if len(self.requests[client_identifier]) >= max_requests:
            return False
        
        # Add current request
        self.requests[client_identifier].append(now)
        return True
    
    def enforce_rate_limit(self, client_identifier: str, window_minutes: int = 1, max_requests: int = 60):
        """
        Enforce rate limiting and raise exception if limit exceeded
        """
        if not self.is_allowed(client_identifier, window_minutes, max_requests):
            raise APIException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                error_code="RATE_LIMIT_EXCEEDED",
                detail=f"Rate limit exceeded. Max {max_requests} requests per {window_minutes} minutes."
            )


# Global rate limiter instance
rate_limiter = RateLimiter()