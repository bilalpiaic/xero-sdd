from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import base64
import os
from typing import Union, Dict, Any
import json


class DataEncryptionService:
    """
    Service for encrypting and decrypting data at rest and in transit
    """
    def __init__(self, key: Union[bytes, str, None] = None):
        if isinstance(key, str):
            self.key = key.encode()
        elif key is None:
            # In production, load from environment variables or secure key management system
            key_env = os.getenv("ENCRYPTION_KEY")
            if key_env:
                self.key = base64.urlsafe_b64decode(key_env)
            else:
                # For development only - generate a new key
                self.key = Fernet.generate_key()
        else:
            self.key = key
            
        self.cipher_suite = Fernet(base64.urlsafe_b64encode(self.key))
    
    def encrypt_data(self, data: Union[str, Dict[str, Any], bytes]) -> bytes:
        """
        Encrypt data for storage at rest or transmission in transit
        """
        if isinstance(data, (dict, list)):
            data = json.dumps(data)
        elif isinstance(data, str):
            pass  # Already a string
        elif isinstance(data, bytes):
            data = data.decode('utf-8')
        else:
            raise TypeError("Data must be string, dict, list, or bytes")
        
        # Encrypt the data
        encrypted_data = self.cipher_suite.encrypt(data.encode('utf-8'))
        return encrypted_data
    
    def decrypt_data(self, encrypted_data: bytes) -> Union[Dict[str, Any], str]:
        """
        Decrypt data that was previously encrypted
        """
        # Decrypt the data
        decrypted_bytes = self.cipher_suite.decrypt(encrypted_data)
        decrypted_str = decrypted_bytes.decode('utf-8')
        
        # Try to parse as JSON, otherwise return as string
        try:
            return json.loads(decrypted_str)
        except json.JSONDecodeError:
            return decrypted_str
    
    def encrypt_xero_credentials(self, credentials: Dict[str, str]) -> bytes:
        """
        Specifically encrypt Xero credentials for secure storage
        """
        return self.encrypt_data(credentials)
    
    def decrypt_xero_credentials(self, encrypted_credentials: bytes) -> Dict[str, str]:
        """
        Decrypt Xero credentials for use in API calls
        """
        return self.decrypt_data(encrypted_credentials)
    
    def encrypt_financial_data(self, financial_data: Dict[str, Any]) -> bytes:
        """
        Encrypt sensitive financial data
        """
        return self.encrypt_data(financial_data)
    
    def decrypt_financial_data(self, encrypted_financial_data: bytes) -> Dict[str, Any]:
        """
        Decrypt sensitive financial data
        """
        return self.decrypt_data(encrypted_financial_data)


class TransitEncryptionMiddleware:
    """
    Middleware for encrypting data in transit (not fully implemented as this
    would typically be handled by HTTPS/TLS at the infrastructure level)
    """
    @staticmethod
    def ensure_secure_transmission():
        """
        This method represents the requirement to ensure all data transmission
        happens over secure channels (HTTPS/TLS). In actual implementation,
        this would be configured at the server/load balancer level.
        """
        # This is a placeholder - actual implementation would be in server configuration
        # to enforce HTTPS and use TLS for all communications
        pass


# Global instance of the encryption service
encryption_service = DataEncryptionService()