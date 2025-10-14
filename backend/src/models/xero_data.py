"""
Data model for XeroData entity
"""
from sqlalchemy import Column, String, DateTime, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import func
from ..config.database import Base
from datetime import datetime
import uuid


class XeroData(Base):
    """
    Represents data retrieved from Xero API (contacts, invoices, transactions, reports, accounts).
    """
    __tablename__ = "xero_data"

    data_id = Column(String, primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    data_type = Column(String, nullable=False, index=True)  # contact, invoice, transaction, report, account
    xero_id = Column(String, nullable=False, index=True)  # The ID of the data in Xero API
    raw_data = Column(JSONB, nullable=False)  # The raw data from Xero API
    normalized_data = Column(JSONB, nullable=False)  # Normalized representation of Xero data
    last_synced_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    owner_user_id = Column(String, nullable=False, index=True)  # Reference to the user who owns this data
    
    def __repr__(self):
        return f"<XeroData(data_id='{self.data_id}', data_type='{self.data_type}', xero_id='{self.xero_id}')>"