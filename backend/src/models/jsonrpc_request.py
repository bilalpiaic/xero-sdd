"""
Data model for JSONRPCRequest entity
"""
from sqlalchemy import Column, String, DateTime, Boolean, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import func
from ..config.database import Base
from datetime import datetime
import uuid


class JSONRPCRequest(Base):
    """
    Represents a structured request following the JSON-RPC protocol format for communication with Xero.
    """
    __tablename__ = "jsonrpc_requests"

    request_id = Column(String, primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    method = Column(String, nullable=False)  # The method name as per Xero API
    params = Column(JSONB, nullable=False)  # The parameters for the method
    xero_access_token = Column(String, nullable=False)  # The token to access Xero API
    timestamp = Column(DateTime, default=datetime.utcnow)  # When the request was created
    status = Column(String, default="pending")  # "pending", "sent", "received", "failed"
    response_expected = Column(Boolean, default=True)  # Whether a response is expected
    
    def __repr__(self):
        return f"<JSONRPCRequest(request_id='{self.request_id}', method='{self.method}')>"