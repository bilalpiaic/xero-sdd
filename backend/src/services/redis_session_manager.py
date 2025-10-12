import redis
import json
import logging
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
from backend.src.models.user_session import UserSession

class RedisSessionManager:
    """
    Redis-based session management with 24-hour TTL configuration
    """
    def __init__(self, redis_url: str = "redis://localhost:6379"):
        self.redis_client = redis.from_url(redis_url, decode_responses=True)
        self.default_ttl = 24 * 60 * 60  # 24 hours in seconds

    def create_session(self, user_session: UserSession) -> bool:
        """
        Create a new session in Redis with 24-hour TTL
        """
        try:
            session_data = {
                "session_id": user_session.session_id,
                "user_id": user_session.user_id,
                "created_at": user_session.created_at.isoformat() if user_session.created_at else None,
                "last_activity_at": user_session.last_activity_at.isoformat() if user_session.last_activity_at else None,
                "authentication_token": user_session.authentication_token,
                "conversation_context": json.dumps(user_session.conversation_context) if user_session.conversation_context else "{}",
                "is_active": user_session.is_active
            }
            
            # Set the session data with TTL
            self.redis_client.hset(f"session:{user_session.session_id}", mapping=session_data)
            self.redis_client.expire(f"session:{user_session.session_id}", self.default_ttl)
            
            logging.info(f"Session {user_session.session_id} created in Redis with 24-hour TTL")
            return True
        except Exception as e:
            logging.error(f"Error creating session in Redis: {e}")
            return False

    def get_session(self, session_id: str) -> Optional[UserSession]:
        """
        Retrieve a session from Redis
        """
        try:
            session_data = self.redis_client.hgetall(f"session:{session_id}")
            if not session_data:
                return None

            # Update last activity time
            current_time = datetime.now()
            self.redis_client.hset(f"session:{session_id}", "last_activity_at", current_time.isoformat())
            # Refresh TTL
            self.redis_client.expire(f"session:{session_id}", self.default_ttl)
            
            return UserSession(
                session_id=session_data.get("session_id"),
                user_id=session_data.get("user_id"),
                created_at=datetime.fromisoformat(session_data.get("created_at")) if session_data.get("created_at") else None,
                last_activity_at=datetime.fromisoformat(session_data.get("last_activity_at")) if session_data.get("last_activity_at") else None,
                authentication_token=session_data.get("authentication_token"),
                conversation_context=json.loads(session_data.get("conversation_context", "{}")),
                is_active=session_data.get("is_active", "True").lower() == "true"
            )
        except Exception as e:
            logging.error(f"Error retrieving session from Redis: {e}")
            return None

    def update_session(self, user_session: UserSession) -> bool:
        """
        Update an existing session in Redis with 24-hour TTL
        """
        try:
            session_data = {
                "session_id": user_session.session_id,
                "user_id": user_session.user_id,
                "created_at": user_session.created_at.isoformat() if user_session.created_at else None,
                "last_activity_at": user_session.last_activity_at.isoformat() if user_session.last_activity_at else None,
                "authentication_token": user_session.authentication_token,
                "conversation_context": json.dumps(user_session.conversation_context) if user_session.conversation_context else "{}",
                "is_active": user_session.is_active
            }
            
            self.redis_client.hset(f"session:{user_session.session_id}", mapping=session_data)
            self.redis_client.expire(f"session:{user_session.session_id}", self.default_ttl)
            
            logging.info(f"Session {user_session.session_id} updated in Redis with 24-hour TTL")
            return True
        except Exception as e:
            logging.error(f"Error updating session in Redis: {e}")
            return False

    def delete_session(self, session_id: str) -> bool:
        """
        Delete a session from Redis
        """
        try:
            result = self.redis_client.delete(f"session:{session_id}")
            if result:
                logging.info(f"Session {session_id} deleted from Redis")
                return True
            return False
        except Exception as e:
            logging.error(f"Error deleting session from Redis: {e}")
            return False

    def cleanup_expired_sessions(self):
        """
        Cleanup function to manually remove expired sessions if needed
        (Redis automatically expires keys with TTL, but this can be used for additional cleanup)
        """
        try:
            # Get all session keys
            session_keys = self.redis_client.keys("session:*")
            
            for key in session_keys:
                # Check if key still exists (may have expired)
                if not self.redis_client.exists(key):
                    logging.info(f"Cleaned up expired session key: {key}")
        except Exception as e:
            logging.error(f"Error during session cleanup: {e}")