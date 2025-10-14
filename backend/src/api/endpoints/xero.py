"""
Xero API endpoints
"""
from fastapi import APIRouter, HTTPException
from typing import Dict, Any
from pydantic import BaseModel, Field
from ...services.xero_integration import xero_service
from ...services.chat_service import chat_service
from ...services.data_validator import APIException
from fastapi import status


router = APIRouter()


class XeroConnectionStatus(BaseModel):
    """
    Response model for Xero connection status
    """
    isValid: bool
    expiresIn: int = None
    scopes: list = []


@router.get("/xero/validate-connection", response_model=XeroConnectionStatus)
async def validate_xero_connection(session_id: str = None):
    """
    Validates if the user's Xero connection is still active
    """
    try:
        # If session_id is provided, get the token from the session
        if session_id:
            session_data = chat_service.get_session(session_id)
            if not session_data:
                raise APIException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    error_code="SESSION_NOT_FOUND",
                    detail="Session not found"
                )
            
            auth_token = session_data.get("auth_token")
        else:
            # In a real implementation, you might extract this from the request headers
            # For now, we'll raise an error as we need the session to get the token
            raise APIException(
                status_code=status.HTTP_400_BAD_REQUEST,
                error_code="MISSING_SESSION_ID",
                detail="Session ID is required to validate Xero connection"
            )
        
        if not auth_token:
            return XeroConnectionStatus(isValid=False)
        
        # Validate the Xero connection
        is_valid = await xero_service.validate_xero_connection(auth_token)
        
        return XeroConnectionStatus(
            isValid=is_valid,
            # In a real implementation, you would calculate actual expiration time
            expiresIn=3600 if is_valid else 0,  # 1 hour as example
            scopes=["accounting.transactions", "accounting.contacts"] if is_valid else []
        )
        
    except APIException:
        raise
    except Exception as e:
        raise APIException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            error_code="INTERNAL_ERROR",
            detail=f"Error validating Xero connection: {str(e)}"
        )


# Note: The OAuth callback endpoint would typically be in the auth.py file
# as per the original structure, but this is where we might have other Xero-specific endpoints