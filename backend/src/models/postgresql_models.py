import os
from typing import Optional
from sqlalchemy import create_engine, Column, String, DateTime, Text, Boolean, LargeBinary
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from cryptography.fernet import Fernet
import json

Base = declarative_base()

# Configuration class for PostgreSQL connection
class PostgreSQLConfig:
    def __init__(self):
        self.database_url = os.getenv(
            "DATABASE_URL", 
            "postgresql://username:password@localhost:5432/xero_chatbot"
        )
        self.encryption_key = os.getenv("ENCRYPTION_KEY", Fernet.generate_key()).encode() if os.getenv("ENCRYPTION_KEY") else Fernet.generate_key()
        self.engine = create_engine(self.database_url)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
    
    def get_db(self):
        db = self.SessionLocal()
        try:
            yield db
        finally:
            db.close()

# Example Base model for encrypted data storage
class EncryptedBaseModel(Base):
    __abstract__ = True
    
    id = Column(String, primary_key=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def encrypt_field(self, data: dict, key: Optional[bytes] = None) -> bytes:
        """Encrypt a field using Fernet encryption"""
        if key is None:
            key = os.getenv("ENCRYPTION_KEY", Fernet.generate_key()).encode()
            cipher_suite = Fernet(key)
        else:
            cipher_suite = Fernet(key)
        
        json_data = json.dumps(data)
        return cipher_suite.encrypt(json_data.encode())
    
    def decrypt_field(self, encrypted_data: bytes, key: Optional[bytes] = None) -> dict:
        """Decrypt a field using Fernet encryption"""
        if key is None:
            key = os.getenv("ENCRYPTION_KEY", Fernet.generate_key()).encode()
            cipher_suite = Fernet(key)
        else:
            cipher_suite = Fernet(key)
        
        decrypted_json = cipher_suite.decrypt(encrypted_data)
        return json.loads(decrypted_json.decode())

# Example XeroData model with encrypted fields
class XeroDataModel(EncryptedBaseModel):
    __tablename__ = "xero_data"
    
    data_type = Column(String, index=True)
    xero_id = Column(String, index=True)
    encrypted_raw_data = Column(LargeBinary)  # Encrypted raw data from Xero
    encrypted_normalized_data = Column(LargeBinary)  # Encrypted normalized data
    owner_user_id = Column(String, index=True)
    last_synced_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    
    def set_raw_data(self, raw_data: dict, encryption_key: Optional[bytes] = None):
        """Set and encrypt the raw data"""
        self.encrypted_raw_data = self.encrypt_field(raw_data, encryption_key)
    
    def get_raw_data(self, encryption_key: Optional[bytes] = None) -> dict:
        """Decrypt and return the raw data"""
        return self.decrypt_field(self.encrypted_raw_data, encryption_key)
    
    def set_normalized_data(self, normalized_data: dict, encryption_key: Optional[bytes] = None):
        """Set and encrypt the normalized data"""
        self.encrypted_normalized_data = self.encrypt_field(normalized_data, encryption_key)
    
    def get_normalized_data(self, encryption_key: Optional[bytes] = None) -> dict:
        """Decrypt and return the normalized data"""
        return self.decrypt_field(self.encrypted_normalized_data, encryption_key)

# Initialize the database
def init_db():
    """Initialize the database tables"""
    Base.metadata.create_all(bind=PostgreSQLConfig().engine)