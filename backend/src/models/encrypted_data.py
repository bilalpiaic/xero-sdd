from datetime import datetime
from typing import Optional, Dict, Any
from cryptography.fernet import Fernet
import json

# This is a basic implementation of encrypted data storage
# In a real implementation, you would use proper ORM like SQLAlchemy or Tortoise ORM

class EncryptedDataStorage:
    """
    Basic implementation of encrypted data storage for PostgreSQL
    Note: In a real application, you would use a proper ORM with PostgreSQL
    and encryption would be applied at the field level or via database-level encryption
    """
    
    def __init__(self, encryption_key: Optional[bytes] = None):
        if encryption_key:
            self.cipher_suite = Fernet(encryption_key)
        else:
            # In a real application, you would load the key from environment/config securely
            self.cipher_suite = Fernet(Fernet.generate_key())
    
    def encrypt_data(self, data: Dict[str, Any]) -> bytes:
        """
        Encrypt data before storage
        """
        json_data = json.dumps(data)
        return self.cipher_suite.encrypt(json_data.encode())
    
    def decrypt_data(self, encrypted_data: bytes) -> Dict[str, Any]:
        """
        Decrypt data after retrieval
        """
        decrypted_json = self.cipher_suite.decrypt(encrypted_data)
        return json.loads(decrypted_json.decode())

# Example of how the XeroData model might look with encryption
class EncryptedXeroData:
    def __init__(
        self,
        data_id: str,
        data_type: str,
        xero_id: str,
        raw_data: Dict[str, Any],  # This would be encrypted
        normalized_data: Dict[str, Any],  # This might be encrypted
        owner_user_id: str,
        encryption_key: Optional[bytes] = None
    ):
        self.data_id = data_id
        self.data_type = data_type
        self.xero_id = xero_id
        self.encrypted_data_storage = EncryptedDataStorage(encryption_key)
        self._encrypted_raw_data = self.encrypted_data_storage.encrypt_data(raw_data)
        self._encrypted_normalized_data = self.encrypted_data_storage.encrypt_data(normalized_data)
        self.owner_user_id = owner_user_id
        self.last_synced_at = datetime.now()
    
    @property
    def raw_data(self) -> Dict[str, Any]:
        """Decrypt and return raw data"""
        return self.encrypted_data_storage.decrypt_data(self._encrypted_raw_data)
    
    @raw_data.setter
    def raw_data(self, value: Dict[str, Any]):
        """Encrypt and store raw data"""
        self._encrypted_raw_data = self.encrypted_data_storage.encrypt_data(value)
        self.last_synced_at = datetime.now()
    
    @property
    def normalized_data(self) -> Dict[str, Any]:
        """Decrypt and return normalized data"""
        return self.encrypted_data_storage.decrypt_data(self._encrypted_normalized_data)
    
    @normalized_data.setter
    def normalized_data(self, value: Dict[str, Any]):
        """Encrypt and store normalized data"""
        self._encrypted_normalized_data = self.encrypted_data_storage.encrypt_data(value)
        self.last_synced_at = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary (with encrypted data)"""
        return {
            "data_id": self.data_id,
            "data_type": self.data_type,
            "xero_id": self.xero_id,
            "owner_user_id": self.owner_user_id,
            "last_synced_at": self.last_synced_at.isoformat() if self.last_synced_at else None
        }