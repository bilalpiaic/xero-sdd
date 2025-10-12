from datetime import datetime
from typing import Dict, Optional, Any, List
from enum import Enum

class ChatMessageSenderType(str, Enum):
    USER = "user"
    BOT = "bot"

class ChatMessageStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    ERROR = "error"

class AgentTaskStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"

class JSONRPCStatus(str, Enum):
    PENDING = "pending"
    SENT = "sent"
    RECEIVED = "received"
    FAILED = "failed"

class JSONRPCResponseStatus(str, Enum):
    SUCCESS = "success"
    ERROR = "error"
    TIMEOUT = "timeout"

class XeroDataType(str, Enum):
    CONTACT = "contact"
    INVOICE = "invoice"
    TRANSACTION = "transaction"
    REPORT = "report"
    ACCOUNT = "account"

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

class XeroData:
    def __init__(
        self,
        data_id: str,
        data_type: XeroDataType,
        xero_id: str,
        raw_data: Dict[str, Any],
        normalized_data: Dict[str, Any],
        owner_user_id: str,
        last_synced_at: Optional[datetime] = None
    ):
        self.data_id = data_id
        self.data_type = data_type
        self.xero_id = xero_id
        self.raw_data = raw_data
        self.normalized_data = normalized_data
        self.owner_user_id = owner_user_id
        self.last_synced_at = last_synced_at or datetime.now()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "data_id": self.data_id,
            "data_type": self.data_type.value,
            "xero_id": self.xero_id,
            "raw_data": self.raw_data,
            "normalized_data": self.normalized_data,
            "owner_user_id": self.owner_user_id,
            "last_synced_at": self.last_synced_at.isoformat() if self.last_synced_at else None
        }

    def update_sync_status(self):
        self.last_synced_at = datetime.now()

class AgentTask:
    def __init__(
        self,
        task_id: str,
        session_id: str,
        agent_type: str,
        task_parameters: Dict[str, Any],
        status: AgentTaskStatus = AgentTaskStatus.PENDING,
        created_at: Optional[datetime] = None,
        completed_at: Optional[datetime] = None,
        result: Optional[Dict[str, Any]] = None,
        error_message: Optional[str] = None
    ):
        self.task_id = task_id
        self.session_id = session_id
        self.agent_type = agent_type
        self.task_parameters = task_parameters
        self.status = status
        self.created_at = created_at or datetime.now()
        self.completed_at = completed_at
        self.result = result
        self.error_message = error_message

    def to_dict(self) -> Dict[str, Any]:
        return {
            "task_id": self.task_id,
            "session_id": self.session_id,
            "agent_type": self.agent_type,
            "task_parameters": self.task_parameters,
            "status": self.status.value,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "result": self.result,
            "error_message": self.error_message
        }

    def start_processing(self):
        self.status = AgentTaskStatus.IN_PROGRESS
        self.created_at = datetime.now()

    def complete(self, result: Dict[str, Any]):
        self.status = AgentTaskStatus.COMPLETED
        self.completed_at = datetime.now()
        self.result = result

    def fail(self, error_message: str):
        self.status = AgentTaskStatus.FAILED
        self.completed_at = datetime.now()
        self.error_message = error_message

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