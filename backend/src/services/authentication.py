"""
Authentication service implementing OAuth 2.0 with PKCE for Xero integration
"""
import secrets
import hashlib
import base64
import time
from datetime import datetime, timedelta
from typing import Optional
import httpx
from fastapi import HTTPException, status
from jose import JWTError, jwt
from passlib.context import CryptContext

# Import settings and Redis service
from ..config.settings import settings
from .redis_service import redis_service
from .rate_limiter import rate_limiter

# JWT Configuration
SECRET_KEY = settings.jwt_secret
ALGORITHM = settings.jwt_algorithm
ACCESS_TOKEN_EXPIRE_MINUTES = settings.access_token_expire_minutes

# Xero Configuration
XERO_CLIENT_ID = settings.xero_client_id
XERO_CLIENT_SECRET = settings.xero_client_secret
XERO_REDIRECT_URI = settings.xero_redirect_uri
XERO_AUTHORIZATION_URL = "https://login.xero.com/identity/connect/authorize"
XERO_TOKEN_URL = "https://identity.xero.com/connect/token"
XERO_API_BASE_URL = "https://api.xero.com"

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Track authentication attempts to prevent brute force attacks
_auth_attempts = {}

class AuthenticationService:
    """
    Service class for handling authentication with OAuth 2.0 and PKCE
    """
    
    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verify a plain password against a hashed password"""
        return pwd_context.verify(plain_password, hashed_password)

    @staticmethod
    def get_password_hash(password: str) -> str:
        """Hash a password using bcrypt"""
        return pwd_context.hash(password)
    
    @staticmethod
    def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
        """Create a JWT access token"""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=15)
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
        return encoded_jwt

    @staticmethod
    def verify_token(token: str) -> Optional[dict]:
        """Verify a JWT token and return the payload"""
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            return payload
        except JWTError:
            return None

    @staticmethod
    def generate_pkce_pair():
        """Generate PKCE code verifier and challenge"""
        # Generate a code verifier (43-128 characters)
        code_verifier = base64.urlsafe_b64encode(secrets.token_bytes(32)).decode('utf-8')
        code_verifier = code_verifier.rstrip('=')
        
        # Generate code challenge (SHA256 hash of verifier)
        hashed = hashlib.sha256(code_verifier.encode('utf-8')).digest()
        code_challenge = base64.urlsafe_b64encode(hashed).decode('utf-8')
        code_challenge = code_challenge.rstrip('=')
        
        return code_verifier, code_challenge

    @staticmethod
    async def exchange_code_for_token(code: str, code_verifier: str):
        """Exchange authorization code for access and refresh tokens"""
        if not XERO_CLIENT_ID or not XERO_CLIENT_SECRET:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Xero credentials not configured"
            )
        
        data = {
            "grant_type": "authorization_code",
            "code": code,
            "client_id": XERO_CLIENT_ID,
            "client_secret": XERO_CLIENT_SECRET,
            "redirect_uri": XERO_REDIRECT_URI,
            "code_verifier": code_verifier
        }
        
        # Check rate limit for this operation
        if not AuthenticationService.check_rate_limit(f"token_exchange_{code_verifier}"):
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many token exchange attempts. Please try again later."
            )
        
        async with httpx.AsyncClient() as client:
            response = await client.post(XERO_TOKEN_URL, data=data)
            
            if response.status_code != 200:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Failed to exchange token: {response.text}"
                )
            
            token_data = response.json()
            return token_data

    @staticmethod
    async def refresh_access_token(refresh_token: str):
        """Refresh access token using refresh token"""
        if not XERO_CLIENT_ID or not XERO_CLIENT_SECRET:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Xero credentials not configured"
            )
        
        data = {
            "grant_type": "refresh_token",
            "refresh_token": refresh_token,
            "client_id": XERO_CLIENT_ID,
            "client_secret": XERO_CLIENT_SECRET
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(XERO_TOKEN_URL, data=data)
            
            if response.status_code != 200:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Failed to refresh token: {response.text}"
                )
            
            token_data = response.json()
            return token_data