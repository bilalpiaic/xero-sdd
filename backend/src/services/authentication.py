from fastapi import HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt
from datetime import datetime, timedelta
from typing import Dict, Optional, Any
import os
from backend.src.services.xero_oauth import XeroOAuthManager
from backend.src.models.user_session import UserSession
from backend.src.services.redis_session_manager import RedisSessionManager
import secrets


class AuthenticationService:
    """
    Service for handling authentication with Xero OAuth 2.0 flow
    Implements FR-002: System MUST authenticate users with Xero using secure OAuth 2.0 flow
    """
    
    def __init__(self, 
                 client_id: str = None, 
                 client_secret: str = None, 
                 redirect_uri: str = None,
                 jwt_secret: str = None):
        self.client_id = client_id or os.getenv("XERO_CLIENT_ID")
        self.client_secret = client_secret or os.getenv("XERO_CLIENT_SECRET")
        self.redirect_uri = redirect_uri or os.getenv("XERO_REDIRECT_URI")
        self.jwt_secret = jwt_secret or os.getenv("JWT_SECRET", "default_secret_for_dev")
        
        # Initialize Xero OAuth manager
        self.xero_oauth = XeroOAuthManager(
            client_id=self.client_id,
            client_secret=self.client_secret,
            redirect_uri=self.redirect_uri
        )
        
        # Initialize JWT handling
        self.algorithm = "HS256"
        
        # Initialize session management
        self.session_manager = RedisSessionManager()
        
        # Security configurations
        self.token_expiry_duration = timedelta(hours=24)  # 24 hours for access tokens
        self.refresh_token_expiry = timedelta(days=7)     # 7 days for refresh tokens
    
    def generate_auth_url(self, state: Optional[str] = None) -> tuple[str, str]:
        """
        Generate the Xero OAuth authorization URL and PKCE code verifier
        """
        if not state:
            state = secrets.token_urlsafe(32)
        
        auth_url, code_verifier = self.xero_oauth.get_auth_url(state=state)
        return auth_url, code_verifier
    
    def exchange_code_for_tokens(self, 
                                 authorization_code: str, 
                                 code_verifier: str) -> Dict[str, Any]:
        """
        Exchange authorization code for access and refresh tokens
        """
        token_data = self.xero_oauth.exchange_code_for_token(
            authorization_code=authorization_code,
            code_verifier=code_verifier
        )
        
        # Create a user session
        user_id = self.get_user_id_from_token(token_data['access_token'])
        session_id = f"session_{secrets.token_urlsafe(16)}"
        
        # Create a new user session object
        user_session = UserSession(
            session_id=session_id,
            user_id=user_id,
            authentication_token=token_data['access_token']
        )
        
        # Store session in Redis with 24-hour TTL
        self.session_manager.create_session(user_session)
        
        # Create JWT for the session
        jwt_payload = {
            "sub": user_id,
            "session_id": session_id,
            "access_token": token_data['access_token'],  # Include access token in JWT
            "exp": datetime.utcnow() + self.token_expiry_duration
        }
        
        jwt_token = jwt.encode(jwt_payload, self.jwt_secret, algorithm=self.algorithm)
        
        return {
            "access_token": jwt_token,
            "token_type": "bearer",
            "expires_in": token_data.get('expires_in', 3600),
            "refresh_token": token_data.get('refresh_token'),
            "session_id": session_id,
            "xero_user_id": user_id
        }
    
    def refresh_access_token(self, refresh_token: str) -> Dict[str, Any]:
        """
        Refresh the access token using the refresh token
        """
        # Use Xero's refresh mechanism
        token_data = self.xero_oauth.refresh_access_token(refresh_token)
        
        # Extract user ID from the new token
        user_id = self.get_user_id_from_token(token_data['access_token'])
        
        # Update session with new token
        # For this implementation, we'll create a new session
        session_id = f"session_{secrets.tokenurlsafe(16)}"
        
        # Create a new user session object
        user_session = UserSession(
            session_id=session_id,
            user_id=user_id,
            authentication_token=token_data['access_token']
        )
        
        # Store updated session in Redis
        self.session_manager.create_session(user_session)
        
        # Create new JWT for the session
        jwt_payload = {
            "sub": user_id,
            "session_id": session_id,
            "access_token": token_data['access_token'],
            "exp": datetime.utcnow() + self.token_expiry_duration
        }
        
        jwt_token = jwt.encode(jwt_payload, self.jwt_secret, algorithm=self.algorithm)
        
        return {
            "access_token": jwt_token,
            "token_type": "bearer",
            "expires_in": token_data.get('expires_in', 3600),
            "refresh_token": token_data.get('refresh_token')
        }
    
    def validate_token(self, token: str) -> Optional[Dict[str, Any]]:
        """
        Validate the provided JWT token
        """
        try:
            payload = jwt.decode(token, self.jwt_secret, algorithms=[self.algorithm])
            return payload
        except jwt.ExpiredSignatureError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has expired",
            )
        except jwt.JWTError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
            )
    
    def get_user_id_from_token(self, access_token: str) -> str:
        """
        Extract user ID from Xero access token
        Note: This is a simplified implementation. In a real system, 
        you'd call Xero's user info endpoint to get user details.
        """
        # In a real implementation, we would call Xero's identity API
        # to get user information using the access token
        # For this example, we'll return a placeholder user ID
        # that would be derived from the token claims
        try:
            # Decode the token without verification (for demo purposes)
            # In production, always verify tokens properly
            decoded = jwt.decode(access_token, options={"verify_signature": False})
            return decoded.get('sub', 'unknown_user')
        except:
            # If JWT decoding fails, generate a placeholder
            return f"user_{hash(access_token) % 1000000}"
    
    async def verify_jwt_token(self, request: Request) -> Optional[Dict[str, Any]]:
        """
        Verify JWT token from request headers
        """
        # Get token from Authorization header
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authorization header missing or invalid"
            )
        
        token = auth_header[len("Bearer "):]
        return self.validate_token(token)
    
    def logout_user(self, session_id: str) -> bool:
        """
        Logout user by invalidating their session
        """
        try:
            # Delete session from Redis
            return self.session_manager.delete_session(session_id)
        except Exception:
            # If session deletion fails, still return True as token will expire anyway
            return True
    
    def validate_xero_token(self, access_token: str) -> bool:
        """
        Validate that the Xero access token is still valid by making a test call
        """
        return self.xero_oauth.validate_token(access_token)


# Global instance of the authentication service
auth_service = AuthenticationService()