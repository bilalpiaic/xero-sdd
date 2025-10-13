from datetime import datetime
from typing import Dict, Optional, Any
from enum import Enum


class JSONRPCStatus(str, Enum):
    PENDING = "pending"
    SENT = "sent"
    RECEIVED = "received"
    FAILED = "failed"


class JSONRPCRequest:
    def __init__(
        self,
        request_id: str,
        method: str,
        params: Dict[str, Any],
        xero_access_token: str,
        timestamp: Optional[datetime] = None,
        status: JSONRPCStatus = JSONRPCStatus.PENDING,
        response_expected: bool = True
    ):
        self.request_id = request_id
        self.method = method
        self.params = params
        self.xero_access_token = xero_access_token
        self.timestamp = timestamp or datetime.now()
        self.status = status
        self.response_expected = response_expected

    def to_dict(self) -> Dict[str, Any]:
        return {
            "request_id": self.request_id,
            "method": self.method,
            "params": self.params,
            "xero_access_token": self.xero_access_token,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "status": self.status.value,
            "response_expected": self.response_expected
        }

    def mark_sent(self):
        self.status = JSONRPCStatus.SENT

    def mark_received(self):
        self.status = JSONRPCStatus.RECEIVED

    def mark_failed(self):
        self.status = JSONRPCStatus.FAILED