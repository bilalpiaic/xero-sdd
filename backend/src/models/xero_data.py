from datetime import datetime
from typing import Dict, Optional, Any
from enum import Enum


class XeroDataType(str, Enum):
    CONTACT = "contact"
    INVOICE = "invoice"
    TRANSACTION = "transaction"
    REPORT = "report"
    ACCOUNT = "account"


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