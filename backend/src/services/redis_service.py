"""
Redis service for session management with 24-hour TTL
"""
import json
import redis
from typing import Optional, Dict, Any
from datetime import timedelta
from ..config.settings import settings


class RedisService:
    """
    Service class for managing Redis connections and session data
    """
    
    def __init__(self):
        self.client = redis.from_url(
            settings.redis_url,
            decode_responses=True,
            health_check_interval=30
        )
        # Session TTL in seconds (24 hours as specified in requirements)
        self.session_ttl = settings.session_timeout
    
    def set_session_data(self, session_id: str, data: Dict[str, Any], ttl: Optional[int] = None) -> bool:
        """
        Store session data in Redis with TTL
        """
        try:
            ttl = ttl or self.session_ttl
            serialized_data = json.dumps(data)
            result = self.client.setex(session_id, ttl, serialized_data)
            return result is True
        except Exception as e:
            print(f"Error setting session data: {str(e)}")
            return False
    
    def get_session_data(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve session data from Redis
        """
        try:
            serialized_data = self.client.get(session_id)
            if serialized_data:
                return json.loads(serialized_data)
            return None
        except Exception as e:
            print(f"Error getting session data: {str(e)}")
            return None
    
    def delete_session(self, session_id: str) -> bool:
        """
        Delete a session from Redis
        """
        try:
            result = self.client.delete(session_id)
            return result > 0
        except Exception as e:
            print(f"Error deleting session: {str(e)}")
            return False
    
    def extend_session(self, session_id: str, ttl: Optional[int] = None) -> bool:
        """
        Extend the TTL of an existing session
        """
        try:
            ttl = ttl or self.session_ttl
            # Get the current value
            current_data = self.get_session_data(session_id)
            if current_data:
                # Set it again with the new TTL
                return self.set_session_data(session_id, current_data, ttl)
            return False
        except Exception as e:
            print(f"Error extending session: {str(e)}")
            return False
    
    def check_connection(self) -> bool:
        """
        Check if Redis connection is available
        """
        try:
            self.client.ping()
            return True
        except Exception:
            return False


# Global instance
redis_service = RedisService()