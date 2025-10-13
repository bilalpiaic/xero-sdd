from datetime import datetime
from typing import Dict, Optional, Any
from enum import Enum


class ChatMessageSenderType(str, Enum):
    USER = "user"
    BOT = "bot"


class ChatMessageStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    ERROR = "error"


class ChatMessage:
    def __init__(
        self,
        message_id: str,
        session_id: str,
        sender_type: ChatMessageSenderType,
        sender_id: str,
        content: str,
        timestamp: Optional[datetime] = None,
        message_type: str = "text",
        processed_status: ChatMessageStatus = ChatMessageStatus.PENDING
    ):
        self.message_id = message_id
        self.session_id = session_id
        self.sender_type = sender_type
        self.sender_id = sender_id
        self.content = content
        self.timestamp = timestamp or datetime.now()
        self.message_type = message_type
        self.processed_status = processed_status

    def to_dict(self) -> Dict[str, Any]:
        return {
            "message_id": self.message_id,
            "session_id": self.session_id,
            "sender_type": self.sender_type.value,
            "sender_id": self.sender_id,
            "content": self.content,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "message_type": self.message_type,
            "processed_status": self.processed_status.value
        }