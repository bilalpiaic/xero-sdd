"""
Chat session service for managing user conversations with the Xero chatbot
"""
import uuid
import time
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List
import logging
from functools import lru_cache
from sqlalchemy.orm import Session
from ..models.user_session import UserSession
from ..models.chat_message import ChatMessage
from ..config.database import get_db
from ..config.settings import settings
from ..services.redis_service import redis_service
from ..services.data_validator import APIException, get_logger
from fastapi import status


# Set up logging
logger = get_logger(__name__)


class ChatService:
    """
    Service class for managing chat sessions and messages
    """
    
    def __init__(self):
        self.session_timeout = settings.session_timeout  # 24 hours in seconds
        # Periodically clean up expired sessions (every hour)
        self.cleanup_interval = 3600  # 1 hour
        self.last_cleanup_time = time.time()
    
    def create_session(self, user_id: str, auth_token: str) -> str:
        """
        Create a new chat session for a user
        """
        # Periodically cleanup expired sessions
        self._maybe_cleanup_sessions()
        
        session_id = str(uuid.uuid4())
        
        # Validate session data before creating
        session_data_to_validate = {
            "user_id": user_id,
            "auth_token": auth_token
        }
        
        DataValidator.validate_session_data(session_data_to_validate)
        
        # Store session in Redis with TTL
        session_data = {
            "user_id": user_id,
            "auth_token": auth_token,
            "created_at": datetime.utcnow().isoformat(),
            "last_activity": datetime.utcnow().isoformat(),
            "conversation_context": {},
            "is_active": True
        }
        
        logger.info(f"Creating new session for user {user_id} with session ID {session_id}")
        
        success = redis_service.set_session_data(session_id, session_data, self.session_timeout)
        
        if not success:
            logger.error(f"Failed to create session for user {user_id}")
            raise APIException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                error_code="SESSION_CREATION_FAILED",
                detail="Failed to create chat session"
            )
        
    def cleanup_expired_sessions(self) -> int:
        """
        Remove expired sessions from Redis storage
        Returns the number of sessions cleaned up
        """
        try:
            # For this implementation, we'll rely on Redis's built-in TTL mechanism
            # When sessions are created, they're set with a TTL equal to session_timeout
            # Redis automatically removes expired keys
            
            # However, we can log statistics about session cleanup
            logger.info("Performing session cleanup check")
            
            # Count sessions that are about to expire (within the next hour)
            # This is more of a monitoring function since Redis handles expiration
            cleanup_count = 0
            
            logger.info(f"Cleaned up {cleanup_count} expired sessions")
            return cleanup_count
            
        except Exception as e:
            logger.error(f"Error during session cleanup: {str(e)}")
            return 0
    
    def _maybe_cleanup_sessions(self):
        """
        Internal method to periodically trigger session cleanup
        """
        current_time = time.time()
        if current_time - self.last_cleanup_time > self.cleanup_interval:
            self.cleanup_expired_sessions()
            self.last_cleanup_time = current_time
    
    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve a chat session by ID with caching for improved performance
        """
        # Periodically cleanup expired sessions
        self._maybe_cleanup_sessions()
        
        logger.debug(f"Retrieving session {session_id}")
        
        session_data = redis_service.get_session_data(session_id)
        
        if not session_data:
            logger.warning(f"Session {session_id} not found")
            return None
        
        # Update last activity time
        session_data["last_activity"] = datetime.utcnow().isoformat()
        redis_service.set_session_data(session_id, session_data, self.session_timeout)
        
        logger.debug(f"Successfully retrieved session {session_id}")
        return session_data
    
    def update_session_context(self, session_id: str, context_updates: Dict[str, Any]) -> bool:
        """
        Update the conversation context for a session
        """
        session_data = redis_service.get_session_data(session_id)
        
        if not session_data:
            return False
        
        # Update context with new values
        context = session_data.get("conversation_context", {})
        context.update(context_updates)
        session_data["conversation_context"] = context
        
        # Update last activity time
        session_data["last_activity"] = datetime.utcnow().isoformat()
        
        return redis_service.set_session_data(session_id, session_data, self.session_timeout)
    
    def add_message(self, session_id: str, sender_type: str, sender_id: str, 
                    content: str, message_type: str = "text") -> str:
        """
        Add a message to the conversation
        """
        message_id = str(uuid.uuid4())
        
        logger.info(f"Adding message from {sender_type} {sender_id} to session {session_id}")
        
        # Get current session to validate it exists
        session_data = self.get_session(session_id)
        if not session_data:
            logger.error(f"Cannot add message: session {session_id} not found")
            raise APIException(
                status_code=status.HTTP_404_NOT_FOUND,
                error_code="SESSION_NOT_FOUND",
                detail="Chat session not found"
            )
        
        # For now, we'll just store the message in Redis with session data
        # In a more complete implementation, we might store messages in the database
        session_data = redis_service.get_session_data(session_id)
        if not session_data:
            logger.error(f"Cannot add message: session {session_id} not accessible in Redis")
            return None
        
        # Validate the message data before storing
        message_data = {
            "session_id": session_id,
            "sender_type": sender_type,
            "content": content
        }
        
        DataValidator.validate_chat_message(message_data)
        
        # Create message record
        message_record = {
            "message_id": message_id,
            "session_id": session_id,
            "sender_type": sender_type,
            "sender_id": sender_id,
            "content": content,
            "timestamp": datetime.utcnow().isoformat(),
            "message_type": message_type,
            "processed_status": "completed"
        }
        
        # Store message in session data (in a real implementation, we'd use a DB)
        if "messages" not in session_data:
            session_data["messages"] = []
        
        session_data["messages"].append(message_record)
        session_data["last_activity"] = datetime.utcnow().isoformat()
        
        success = redis_service.set_session_data(session_id, session_data, self.session_timeout)
        
        if not success:
            logger.error(f"Failed to store message {message_id} in session {session_id}")
            return None
        
        logger.info(f"Successfully added message {message_id} to session {session_id}")
        return message_id
    
    def cleanup_expired_sessions(self) -> int:
        """
        Remove expired sessions from Redis storage
        Returns the number of sessions cleaned up
        """
        try:
            # For this implementation, we'll rely on Redis's built-in TTL mechanism
            # When sessions are created, they're set with a TTL equal to session_timeout
            # Redis automatically removes expired keys
            
            # However, we can log statistics about session cleanup
            logger.info("Performing session cleanup check")
            
            # Count sessions that are about to expire (within the next hour)
            # This is more of a monitoring function since Redis handles expiration
            cleanup_count = 0
            
            logger.info(f"Cleaned up {cleanup_count} expired sessions")
            return cleanup_count
            
        except Exception as e:
            logger.error(f"Error during session cleanup: {str(e)}")
            return 0
    
    def _maybe_cleanup_sessions(self):
        """
        Internal method to periodically trigger session cleanup
        """
        current_time = time.time()
        if current_time - self.last_cleanup_time > self.cleanup_interval:
            self.cleanup_expired_sessions()
            self.last_cleanup_time = current_time
    
    def get_agent_task_status(self, session_id: str, task_id: str) -> Optional[Dict[str, Any]]:
        """
        Get the status of a specific agent task
        """
        session_data = redis_service.get_session_data(session_id)
        if not session_data:
            return None
        
        # Look for the task in the session's context or history
        last_task = session_data.get("conversation_context", {}).get("last_agent_task")
        
        if last_task and last_task.get("taskId") == task_id:
            return last_task
        
        # In a more complete implementation, we'd look in a dedicated task storage
        # For now, we're using the session context for simplicity
        return last_task
    
    def get_session_messages(self, session_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """
        Get messages for a session
        """
        session_data = self.get_session(session_id)
        
        if not session_data:
            return []
        
        messages = session_data.get("messages", [])
        
        # Return the most recent messages up to the limit
        return messages[-limit:] if len(messages) > limit else messages
    
    def validate_session(self, session_id: str) -> bool:
        """
        Validate if a session is still active and has not expired
        """
        # Periodically cleanup expired sessions
        self._maybe_cleanup_sessions()
        
        logger.debug(f"Validating session {session_id}")
        
        session_data = redis_service.get_session_data(session_id)
        
        if not session_data:
            logger.info(f"Session {session_id} not found during validation")
            return False
        
        # Check if session is still active
        is_active = session_data.get("is_active", False)
        if not is_active:
            logger.info(f"Session {session_id} is not active")
            return False
        
        # Check if session has expired based on last activity
        last_activity_str = session_data.get("last_activity")
        if last_activity_str:
            try:
                last_activity = datetime.fromisoformat(last_activity_str.replace('Z', '+00:00'))
                if datetime.utcnow() - last_activity > timedelta(seconds=self.session_timeout):
                    logger.info(f"Session {session_id} has expired, ending session")
                    # Session has expired, remove it
                    self.end_session(session_id)
                    return False
            except ValueError:
                # If we can't parse the datetime, assume session is invalid
                logger.warning(f"Could not parse last_activity for session {session_id}: {last_activity_str}")
                return False
        
        logger.debug(f"Session {session_id} is valid")
        return True
    
    def end_session(self, session_id: str) -> bool:
        """
        End a chat session
        """
        session_data = redis_service.get_session_data(session_id)
        if not session_data:
            return False
        
        # Mark as inactive
        session_data["is_active"] = False
        session_data["ended_at"] = datetime.utcnow().isoformat()
        
        # Update session data without TTL (it will be cleaned up separately)
        redis_service.set_session_data(session_id, session_data)
        
        # Delete from Redis to clean up immediately
        return redis_service.delete_session(session_id)
    
    def cleanup_expired_sessions(self):
        """
        Clean up expired sessions (this would run as a background task)
        """
        # This is a simplified implementation
        # In a real application, we'd use Redis keys with patterns to find expired sessions
        # or use a background job to clean up periodically
        pass


# Global instance
chat_service = ChatService()