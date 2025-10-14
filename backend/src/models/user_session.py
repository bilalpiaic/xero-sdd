"""
Data model for UserSession entity
"""
from sqlalchemy import Column, String, DateTime, Boolean, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import func
from ..config.database import Base
from datetime import datetime
import uuid


class UserSession(Base):
    """
    Represents an active conversation with the chatbot, containing context, 
    authentication tokens, and conversation history.
    """
    __tablename__ = "user_sessions"

    session_id = Column(String, primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_activity_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    authentication_token = Column(String, nullable=False)
    conversation_context = Column(JSONB, default={})  # JSON object storing conversation context
    is_active = Column(Boolean, default=True)
    
    def __repr__(self):
        return f"<UserSession(session_id='{self.session_id}', user_id='{self.user_id}')>"