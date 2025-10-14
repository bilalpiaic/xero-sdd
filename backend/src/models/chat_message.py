"""
Data model for ChatMessage entity
"""
from sqlalchemy import Column, String, DateTime, Boolean, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import func
from ..config.database import Base
from datetime import datetime
import uuid


class ChatMessage(Base):
    """
    Represents a single message in the conversation between user and bot, 
    including content, timestamp, and metadata.
    """
    __tablename__ = "chat_messages"

    message_id = Column(String, primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    session_id = Column(String, nullable=False, index=True)  # Reference to the session this message belongs to
    sender_type = Column(String, nullable=False)  # "user" or "bot"
    sender_id = Column(String, nullable=False)  # ID of the sender (user_id or bot_id)
    content = Column(Text, nullable=False)  # The text content of the message
    timestamp = Column(DateTime, default=datetime.utcnow)
    message_type = Column(String, default="text")  # "text", "command", "system", etc.
    processed_status = Column(String, default="pending")  # "pending", "processing", "completed", "error"
    
    def __repr__(self):
        return f"<ChatMessage(message_id='{self.message_id}', sender_type='{self.sender_type}')>"