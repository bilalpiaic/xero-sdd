from fastapi import APIRouter, HTTPException, Request, Query
from fastapi.responses import JSONResponse, RedirectResponse
from typing import Optional, Dict, Any
import secrets
import logging
from backend.src.services.authentication import auth_service
from backend.src.models.user_session import UserSession
from backend.src.services.redis_session_manager import RedisSessionManager

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create router
router = APIRouter(prefix="/api/auth", tags=["authentication"])

# Initialize session manager
session_manager = RedisSessionManager()


@router.get("/xero/login")
async def initiate_xero_login(state: Optional[str] = None):
    """
    Initiate the Xero OAuth 2.0 login flow with PKCE
    Implements FR-002: System MUST authenticate users with Xero using secure OAuth 2.0 flow
    """
    try:
        # Generate authorization URL and PKCE code verifier
        auth_url, code_verifier = auth_service.generate_auth_url(state=state)
        
        # Store the code verifier in the session (in a real app, this would be in Redis or database)
        # For this example, we'll return it in the response for demonstration purposes
        # In a real implementation, you'd store it server-side associated with the session
        
        logger.info(f"Generated Xero auth URL: {auth_url}")
        
        # Return the authorization URL
        return JSONResponse(
            content={
                "auth_url": auth_url,
                "message": "Redirect user to the auth_url to complete Xero authentication",
                "code_verifier": code_verifier  # In real implementation, this would be stored server-side
            },
            status_code=200
        )
        
    except Exception as e:
        logger.error(f"Error initiating Xero login: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to initiate Xero login: {str(e)}"
        )


@router.get("/xero/callback")
async def handle_xero_callback(
    request: Request,
    code: str = Query(..., description="Authorization code from Xero"),
    state: Optional[str] = Query(None, description="State parameter for CSRF protection"),
    error: Optional[str] = Query(None, description="Error parameter if authentication failed")
):
    """
    Handle the Xero OAuth 2.0 callback
    Implements FR-002: System MUST authenticate users with Xero using secure OAuth 2.0 flow
    """
    try:
        # Check if there was an error
        if error:
            logger.error(f"Xero OAuth error: {error}")
            raise HTTPException(
                status_code=400,
                detail=f"Xero authentication error: {error}"
            )
        
        # Extract the code verifier from the session
        # In a real implementation, this would be retrieved from server-side storage
        # associated with the session or state parameter
        code_verifier = request.query_params.get("code_verifier")
        if not code_verifier:
            logger.error("Missing code_verifier in session")
            raise HTTPException(
                status_code=400,
                detail="Missing code verifier for PKCE verification"
            )
        
        # Exchange the authorization code for tokens
        token_data = auth_service.exchange_code_for_tokens(
            authorization_code=code,
            code_verifier=code_verifier
        )
        
        # Return the tokens
        return JSONResponse(
            content={
                "access_token": token_data["access_token"],
                "token_type": token_data["token_type"],
                "expires_in": token_data["expires_in"],
                "refresh_token": token_data.get("refresh_token"),
                "session_id": token_data["session_id"],
                "xero_user_id": token_data["xero_user_id"],
                "message": "Authentication successful"
            },
            status_code=200
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error handling Xero callback: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process Xero callback: {str(e)}"
        )


@router.post("/xero/refresh")
async def refresh_xero_token(refresh_data: Dict[str, str] = Body(...)):
    """
    Refresh the Xero access token using the refresh token
    Implements FR-002: System MUST authenticate users with Xero using secure OAuth 2.0 flow
    """
    try:
        refresh_token = refresh_data.get("refresh_token")
        if not refresh_token:
            raise HTTPException(
                status_code=400,
                detail="Refresh token is required"
            )
        
        # Refresh the access token
        new_token_data = auth_service.refresh_access_token(refresh_token)
        
        return JSONResponse(
            content={
                "access_token": new_token_data["access_token"],
                "token_type": new_token_data["token_type"],
                "expires_in": new_token_data["expires_in"],
                "refresh_token": new_token_data.get("refresh_token"),
                "message": "Token refreshed successfully"
            },
            status_code=200
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error refreshing Xero token: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to refresh token: {str(e)}"
        )


@router.get("/xero/logout/{session_id}")
async def logout_xero_user(session_id: str):
    """
    Logout the Xero user by invalidating their session
    """
    try:
        # Invalidate the session
        success = auth_service.logout_user(session_id)
        
        if success:
            return JSONResponse(
                content={
                    "session_id": session_id,
                    "message": "User logged out successfully"
                },
                status_code=200
            )
        else:
            raise HTTPException(
                status_code=500,
                detail="Failed to logout user"
            )
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error logging out user: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to logout user: {str(e)}"
        )


@router.get("/xero/validate")
async def validate_xero_token(access_token: str = Query(..., description="Access token to validate")):
    """
    Validate that the Xero access token is still valid
    """
    try:
        is_valid = auth_service.validate_xero_token(access_token)
        
        return JSONResponse(
            content={
                "is_valid": is_valid,
                "message": "Token is valid" if is_valid else "Token is invalid or expired"
            },
            status_code=200
        )
        
    except Exception as e:
        logger.error(f"Error validating Xero token: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to validate token: {str(e)}"
        )