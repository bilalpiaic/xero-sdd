import jwt
from datetime import datetime, timedelta
from typing import Dict, Optional, Any
from fastapi import HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import os
from backend.src.models.user_session import UserSession


class JWTSessionManager:
    """
    JWT-based session management for the application
    """
    def __init__(self, secret_key: Optional[str] = None, algorithm: str = "HS256"):
        self.secret_key = secret_key or os.getenv("JWT_SECRET_KEY", "default_secret_key_for_development")
        self.algorithm = algorithm
        self.security = HTTPBearer()
    
    def create_access_token(self, 
                           data: Dict[str, Any], 
                           expires_delta: Optional[timedelta] = None) -> str:
        """
        Create a JWT access token with the provided data
        """
        to_encode = data.copy()
        
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            # Default expiration: 24 hours
            expire = datetime.utcnow() + timedelta(hours=24)
        
        to_encode.update({"exp": expire})
        
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt
    
    def create_session_token(self, user_id: str, session_id: str) -> str:
        """
        Create a session token containing user and session information
        """
        data = {
            "user_id": user_id,
            "session_id": session_id,
            "type": "session"
        }
        
        # Session tokens expire after 24 hours of inactivity
        return self.create_access_token(data, expires_delta=timedelta(hours=24))
    
    def verify_token(self, token: str) -> Optional[Dict[str, Any]]:
        """
        Verify a JWT token and return the decoded payload
        """
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except jwt.ExpiredSignatureError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has expired",
                headers={"WWW-Authenticate": "Bearer"},
            )
        except jwt.JWTError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
    
    def get_current_user_id(self, token: str) -> Optional[str]:
        """
        Extract user ID from a JWT token
        """
        payload = self.verify_token(token)
        user_id: str = payload.get("user_id")
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return user_id
    
    def get_session_from_token(self, token: str) -> Optional[Dict[str, str]]:
        """
        Extract session information from a JWT token
        """
        payload = self.verify_token(token)
        session_id = payload.get("session_id")
        user_id = payload.get("user_id")
        
        if not session_id or not user_id:
            return None
        
        return {
            "session_id": session_id,
            "user_id": user_id
        }
    
    async def get_current_user_from_request(self, request: Request) -> Optional[str]:
        """
        Extract user ID from the Authorization header in a request
        """
        auth_credentials: HTTPAuthorizationCredentials = await self.security(request)
        if not auth_credentials or not auth_credentials.credentials:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Could not validate credentials"
            )
        
        return self.get_current_user_id(auth_credentials.credentials)


# Global instance of JWT session manager
jwt_session_manager = JWTSessionManager()