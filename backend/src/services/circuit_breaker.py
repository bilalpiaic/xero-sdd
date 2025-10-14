"""
Circuit breaker pattern implementation for Xero API calls
"""
import time
import logging
from typing import Callable, Any, Optional
from enum import Enum
from functools import wraps
from ..services.data_validator import APIException
from fastapi import status

logger = logging.getLogger(__name__)


class CircuitState(Enum):
    """Enumeration of circuit breaker states"""
    CLOSED = "closed"      # Normal operation
    OPEN = "open"          # Failure threshold exceeded, calls are blocked
    HALF_OPEN = "half_open" # Testing if service is restored


class CircuitBreaker:
    """
    Circuit breaker implementation to prevent cascading failures
    when calling external services like Xero API
    """
    
    def __init__(
        self, 
        failure_threshold: int = 5, 
        timeout: int = 60,  # seconds
        expected_exception: type = Exception
    ):
        """
        Initialize the circuit breaker
        
        Args:
            failure_threshold: Number of failures before opening circuit
            timeout: Time in seconds before trying again after opening
            expected_exception: Exception type to watch for failures
        """
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.expected_exception = expected_exception
        
        # Circuit state tracking
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.last_failure_time = None
        self.success_count = 0
    
    def __call__(self, func: Callable) -> Callable:
        """
        Decorator to wrap a function with circuit breaker protection
        """
        @wraps(func)
        async def wrapper(*args, **kwargs) -> Any:
            return await self.call(func, *args, **kwargs)
        return wrapper
    
    async def call(self, func: Callable, *args, **kwargs) -> Any:
        """
        Call the function with circuit breaker protection
        """
        # Check if circuit is open and timeout hasn't expired
        if self.state == CircuitState.OPEN:
            if self.last_failure_time and time.time() - self.last_failure_time < self.timeout:
                logger.warning(f"Circuit breaker is OPEN for {func.__name__}, rejecting call")
                raise APIException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    error_code="SERVICE_UNAVAILABLE",
                    detail=f"Service {func.__name__} is temporarily unavailable due to circuit breaker"
                )
            else:
                # Timeout expired, try half-open state
                logger.info(f"Circuit breaker timeout expired for {func.__name__}, entering HALF_OPEN")
                self.state = CircuitState.HALF_OPEN
                self.success_count = 0
        
        try:
            # Call the function
            if asyncio.iscoroutinefunction(func):
                result = await func(*args, **kwargs)
            else:
                result = func(*args, **kwargs)
            
            # Success - reset failure count
            self._on_success()
            return result
            
        except self.expected_exception as e:
            # Failure - increment failure count
            self._on_failure()
            raise e
    
    def _on_success(self):
        """
        Handle successful call
        """
        logger.debug("Circuit breaker recorded successful call")
        
        if self.state == CircuitState.HALF_OPEN:
            self.success_count += 1
            # If we've had enough successes, close the circuit
            if self.success_count >= self.failure_threshold:
                logger.info("Circuit breaker closing after successful test calls")
                self.state = CircuitState.CLOSED
                self.failure_count = 0
        else:
            # Reset failure count in closed state
            self.failure_count = 0
    
    def _on_failure(self):
        """
        Handle failed call
        """
        self.failure_count += 1
        self.last_failure_time = time.time()
        
        logger.warning(f"Circuit breaker recorded failure #{self.failure_count}")
        
        # Check if we should open the circuit
        if self.failure_count >= self.failure_threshold:
            logger.error(f"Circuit breaker opening after {self.failure_count} failures")
            self.state = CircuitState.OPEN
    
    def get_state_info(self) -> Dict[str, Any]:
        """
        Get current state information for monitoring
        """
        return {
            "state": self.state.value,
            "failure_count": self.failure_count,
            "success_count": self.success_count,
            "failure_threshold": self.failure_threshold,
            "timeout": self.timeout,
            "last_failure_time": self.last_failure_time
        }


# Global circuit breaker for Xero API calls
xero_circuit_breaker = CircuitBreaker(
    failure_threshold=5,
    timeout=60,  # 1 minute timeout
    expected_exception=(APIException, ConnectionError, TimeoutError)
)