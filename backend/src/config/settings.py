"""
Environment configuration management
"""
import os
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables
    """
    # App settings
    app_name: str = "Xero Chatbot API"
    app_version: str = "1.0.0"
    debug: bool = Field(default=False, env="DEBUG")
    
    # Database settings
    database_url: str = Field(
        default="sqlite:///./xero_chatbot.db", 
        env="DATABASE_URL"
    )
    
    # JWT settings
    jwt_secret: str = Field(default="your-super-secret-key-change-in-production", env="JWT_SECRET")
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # Xero API settings
    xero_client_id: str = Field(default="temp", env="XERO_CLIENT_ID")
    xero_client_secret: str = Field(default="temp", env="XERO_CLIENT_SECRET")
    xero_redirect_uri: str = Field(
        default="http://localhost:3000/api/auth/callback", 
        env="XERO_REDIRECT_URI"
    )
    xero_api_base_url: str = "https://api.xero.com"
    xero_auth_url: str = "https://login.xero.com/identity/connect/authorize"
    
    # Redis settings for session management
    redis_url: str = Field(default="redis://localhost:6379", env="REDIS_URL")
    
    # OpenAI settings
    openai_api_key: str = Field(default="temp", env="OPENAI_API_KEY")
    
    # JSON-RPC settings
    jsonrpc_timeout: int = 30  # 30 seconds timeout as per requirements
    
    # Frontend URL
    frontend_url: str = Field(default="http://localhost:3000", env="FRONTEND_URL")
    
    # CORS settings
    allowed_origins: str = Field(
        default="http://localhost:3000,http://localhost:3001", 
        env="ALLOWED_ORIGINS"
    )
    
    # Session timeout settings (24 hours in seconds)
    session_timeout: int = 86400  # 24 hours * 60 minutes * 60 seconds
    
    model_config = SettingsConfigDict(env_file=".env", case_sensitive=True)


# Create a global settings instance
settings = Settings()

# For backward compatibility with existing code that might import settings directly
DATABASE_URL = settings.database_url
JWT_SECRET = settings.jwt_secret
XERO_CLIENT_ID = settings.xero_client_id
XERO_CLIENT_SECRET = settings.xero_client_secret
XERO_REDIRECT_URI = settings.xero_redirect_uri
OPENAI_API_KEY = settings.openai_api_key
REDIS_URL = settings.redis_url