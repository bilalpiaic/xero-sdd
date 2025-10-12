from datetime import datetime
from typing import Dict, Optional, Any

class UserSession:
    def __init__(
        self,
        session_id: str,
        user_id: str,
        created_at: Optional[datetime] = None,
        last_activity_at: Optional[datetime] = None,
        authentication_token: Optional[str] = None,
        conversation_context: Optional[Dict[str, Any]] = None,
        is_active: bool = True
    ):
        self.session_id = session_id
        self.user_id = user_id
        self.created_at = created_at or datetime.now()
        self.last_activity_at = last_activity_at or datetime.now()
        self.authentication_token = authentication_token
        self.conversation_context = conversation_context or {}
        self.is_active = is_active

    def to_dict(self) -> Dict[str, Any]:
        """Convert the session to a dictionary representation"""
        return {
            "session_id": self.session_id,
            "user_id": self.user_id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "last_activity_at": self.last_activity_at.isoformat() if self.last_activity_at else None,
            "authentication_token": self.authentication_token,
            "conversation_context": self.conversation_context,
            "is_active": self.is_active
        }

    def update_activity(self):
        """Update the last activity time to now"""
        self.last_activity_at = datetime.now()