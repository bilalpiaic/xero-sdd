"""
Authentication API endpoints
"""
from fastapi import APIRouter, HTTPException
from typing import Dict, Any
from pydantic import BaseModel, Field
from ...services.authentication import AuthenticationService
from ...services.chat_service import chat_service
from ...services.data_validator import APIException
from ...config.settings import settings
from fastapi import status


router = APIRouter()


class OAuthCallbackRequest(BaseModel):
    """
    Request model for OAuth callback
    """
    code: str = Field(..., description="The authorization code from Xero")
    state: str = Field(..., description="The state parameter for CSRF protection")
    redirectUri: str = Field(..., description="The redirect URI used in the initial request")


class OAuthCallbackResponse(BaseModel):
    """
    Response model for OAuth callback
    """
    sessionId: str
    xeroConnected: bool
    expiresAt: str


@router.post("/auth/callback", response_model=OAuthCallbackResponse)
async def handle_xero_auth_callback(request: OAuthCallbackRequest):
    """
    Processes the OAuth callback from Xero and establishes a session
    """
    try:
        # Verify the state parameter to prevent CSRF attacks
        # In a real implementation, you'd compare this to a value stored during the initial auth request
        # For now, we'll just accept the state as is
        
        # Generate a code verifier for PKCE (it should have been stored during the initial request)
        # In a real implementation, the code_verifier would be retrieved from a secure storage
        # where it was saved during the initial authorization request
        # For this demo, we'll generate a new one (which is NOT correct for production)
        # A real implementation would retrieve the stored code_verifier
        code_verifier = "temp_verifier"  # In reality, this should be securely retrieved
        
        # Exchange the authorization code for tokens
        token_data = await AuthenticationService.exchange_code_for_token(
            code=request.code,
            code_verifier=code_verifier
        )
        
        # Extract the access token
        access_token = token_data.get('access_token')
        refresh_token = token_data.get('refresh_token')
        
        if not access_token:
            raise APIException(
                status_code=status.HTTP_400_BAD_REQUEST,
                error_code="TOKEN_EXCHANGE_FAILED",
                detail="Failed to exchange authorization code for tokens"
            )
        
        # Create a new session for the user
        user_id = "xero_user_" + request.code[:8]  # Generate a user ID from the auth code
        session_id = chat_service.create_session(
            user_id=user_id,
            auth_token=access_token
        )
        
        # In a complete implementation, we might want to store the refresh token securely
        # and associate it with the user ID for future token refreshes
        
        # Return success response
        from datetime import datetime, timedelta
        expires_at = (datetime.utcnow() + timedelta(seconds=token_data.get('expires_in', 1800))).isoformat()
        
        return OAuthCallbackResponse(
            sessionId=session_id,
            xeroConnected=True,
            expiresAt=expires_at
        )
        
    except APIException:
        # Re-raise API exceptions with proper formatting
        raise
    except Exception as e:
        # Handle any other errors
        raise APIException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            error_code="INTERNAL_ERROR",
            detail=f"Internal error processing auth callback: {str(e)}"
        )


# Additional auth-related endpoints would go here
# For example: logout endpoint, refresh token endpoint, etc.