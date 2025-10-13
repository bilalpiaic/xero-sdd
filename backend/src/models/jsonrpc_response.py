from datetime import datetime
from typing import Dict, Optional, Any
from enum import Enum


class JSONRPCResponseStatus(str, Enum):
    SUCCESS = "success"
    ERROR = "error"
    TIMEOUT = "timeout"


class JSONRPCResponse:
    def __init__(
        self,
        response_id: str,
        request_id: str,
        timestamp: Optional[datetime] = None,
        status: JSONRPCResponseStatus = JSONRPCResponseStatus.SUCCESS,
        result: Optional[Dict[str, Any]] = None,
        error: Optional[Dict[str, Any]] = None
    ):
        # Validate that either result or error is present (but not both)
        if (result is None) == (error is None):
            raise ValueError("Either result or error must be provided, but not both")
        
        self.response_id = response_id
        self.request_id = request_id
        self.result = result
        self.error = error
        self.timestamp = timestamp or datetime.now()
        self.status = status

    def to_dict(self) -> Dict[str, Any]:
        return {
            "response_id": self.response_id,
            "request_id": self.request_id,
            "result": self.result,
            "error": self.error,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "status": self.status.value
        }