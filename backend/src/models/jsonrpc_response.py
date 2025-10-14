"""
Data model for JSONRPCResponse entity
"""
from sqlalchemy import Column, String, DateTime, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import func
from ..config.database import Base
from datetime import datetime
import uuid


class JSONRPCResponse(Base):
    """
    Represents a structured response following the JSON-RPC protocol format received from Xero.
    """
    __tablename__ = "jsonrpc_responses"

    response_id = Column(String, primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    request_id = Column(String, nullable=False, index=True)  # Reference to the original request
    result = Column(JSONB, nullable=True)  # The result from Xero API if successful
    error = Column(JSONB, nullable=True)  # Error information if the request failed
    timestamp = Column(DateTime, default=datetime.utcnow)  # When the response was received
    status = Column(String, nullable=False)  # "success", "error", "timeout"
    
    def __repr__(self):
        return f"<JSONRPCResponse(response_id='{self.response_id}', status='{self.status}')>"