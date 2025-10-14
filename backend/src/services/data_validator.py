"""
Error handling and logging infrastructure for the Xero Chatbot application
"""
import logging
from typing import Any, Dict, Optional
from fastapi import HTTPException, status
from pydantic import BaseModel, ValidationError
from datetime import datetime
import traceback
import json


class ErrorDetails(BaseModel):
    """Model for error details"""
    error_code: str
    message: str
    timestamp: datetime = datetime.utcnow()
    details: Optional[Dict[str, Any]] = None


class APIException(HTTPException):
    """Custom API exception with detailed error information"""
    
    def __init__(
        self, 
        status_code: int, 
        error_code: str, 
        detail: str, 
        headers: Optional[Dict[str, Any]] = None
    ):
        error_details = ErrorDetails(
            error_code=error_code,
            message=detail
        )
        super().__init__(status_code=status_code, detail=error_details.model_dump())
        self.headers = headers


class DataValidator:
    """
    Service class for validating data according to predefined schemas
    """
    
    @staticmethod
    def validate_jsonrpc_request(request_data: Dict[str, Any]) -> bool:
        """
        Validate a JSON-RPC request against the required schema
        """
        required_fields = ['jsonrpc', 'method', 'id']
        optional_fields = ['params']
        
        # Check if it's a valid JSON-RPC version
        if request_data.get('jsonrpc') != '2.0':
            raise APIException(
                status_code=status.HTTP_400_BAD_REQUEST,
                error_code="INVALID_JSONRPC_VERSION",
                detail="JSON-RPC version must be 2.0"
            )
        
        # Check required fields
        for field in required_fields:
            if field not in request_data:
                raise APIException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    error_code="MISSING_REQUIRED_FIELD",
                    detail=f"Missing required field: {field}"
                )
        
        # Validate method name
        method = request_data.get('method')
        if not isinstance(method, str) or not method.strip():
            raise APIException(
                status_code=status.HTTP_400_BAD_REQUEST,
                error_code="INVALID_METHOD",
                detail="Method must be a non-empty string"
            )
        
        # Validate params if present (must be object or array)
        params = request_data.get('params')
        if params is not None and not isinstance(params, (dict, list)):
            raise APIException(
                status_code=status.HTTP_400_BAD_REQUEST,
                error_code="INVALID_PARAMS",
                detail="Params must be an object or array if present"
            )
        
        return True
    
    @staticmethod
    def validate_jsonrpc_response(response_data: Dict[str, Any]) -> bool:
        """
        Validate a JSON-RPC response against the required schema
        """
        # Must have jsonrpc version and id
        if response_data.get('jsonrpc') != '2.0':
            raise APIException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                error_code="INVALID_JSONRPC_VERSION",
                detail="JSON-RPC version must be 2.0 in response"
            )
        
        if 'id' not in response_data:
            raise APIException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                error_code="MISSING_ID",
                detail="Response must contain id field"
            )
        
        # Response must have either 'result' or 'error' but not both
        has_result = 'result' in response_data
        has_error = 'error' in response_data
        
        if not (has_result or has_error):
            raise APIException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                error_code="MISSING_RESULT_OR_ERROR",
                detail="Response must contain either 'result' or 'error' field"
            )
        
        if has_result and has_error:
            raise APIException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                error_code="BOTH_RESULT_AND_ERROR",
                detail="Response cannot contain both 'result' and 'error' fields"
            )
        
        if has_error:
            error = response_data['error']
            if not isinstance(error, dict):
                raise APIException(
                    status_code=status.HTTP_502_BAD_GATEWAY,
                    error_code="INVALID_ERROR_FORMAT",
                    detail="Error field must be an object"
                )
            
            if 'code' not in error or 'message' not in error:
                raise APIException(
                    status_code=status.HTTP_502_BAD_GATEWAY,
                    error_code="INVALID_ERROR_STRUCTURE",
                    detail="Error must contain 'code' and 'message' fields"
                )
        
        return True


# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger instance with the given name
    """
    return logging.getLogger(name)


def log_api_call(endpoint: str, method: str, user_id: Optional[str] = None):
    """
    Log API calls for monitoring and debugging
    """
    logger.info(f"API Call: {method} {endpoint} - User: {user_id or 'Anonymous'}")


def log_error(error: Exception, context: str = ""):
    """
    Log error with context and traceback
    """
    logger.error(
        f"Error in {context}: {str(error)}\n"
        f"Traceback: {traceback.format_exc()}"
    )


def log_validation_result(is_valid: bool, validator_name: str, data: Any):
    """
    Log validation result
    """
    status = "PASSED" if is_valid else "FAILED"
    logger.info(f"Validation {status} for {validator_name}: {str(data)[:100]}...")