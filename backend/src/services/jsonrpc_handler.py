"""
JSON-RPC protocol handler for communication with Xero API
"""
import json
import time
import uuid
import asyncio
import logging
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
from jsonrpcserver import method
from jsonrpcserver.response import SuccessResponse, ErrorResponse
from jsonrpcserver.async_dispatcher import dispatch
import httpx
from ..config.settings import settings
from .data_validator import DataValidator, APIException
from fastapi import status

# Create aliases for the old names to maintain compatibility
Success = SuccessResponse
Error = ErrorResponse

# Set up logging
logger = logging.getLogger(__name__)

class JSONRPCHandler:
    """
    Handler for JSON-RPC protocol communication with Xero
    """
    
    def __init__(self):
        self.timeout = settings.jsonrpc_timeout  # 30 seconds as per requirements
        self.xero_api_base_url = settings.xero_api_base_url
    
    async def send_request(self, method: str, params: Dict[str, Any], access_token: str) -> Dict[str, Any]:
        """
        Send a JSON-RPC request to Xero API with retry logic and timeout handling
        """
        # Create the JSON-RPC 2.0 request payload
        request_id = str(uuid.uuid4())
        payload = {
            "jsonrpc": "2.0",
            "method": method,
            "params": params,
            "id": request_id
        }
        
        # Add any required headers for Xero API
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
        
        # Retry configuration
        max_retries = 3
        retry_delay = 1  # seconds
        
        # Attempt to send the request with retries
        for attempt in range(max_retries + 1):
            try:
                async with httpx.AsyncClient(timeout=self.timeout) as client:
                    # Note: This is a simplified implementation
                    # In a real implementation, we would need to determine the correct Xero API endpoint
                    # based on the method being called
                    response = await client.post(
                        f"{self.xero_api_base_url}/api.xro/2.0/{method}",
                        json=payload,
                        headers=headers
                    )
                    
                    # Validate response
                    if response.status_code >= 400:
                        raise APIException(
                            status_code=status.HTTP_502_BAD_GATEWAY,
                            error_code="XERO_API_ERROR",
                            detail=f"Xero API error: {response.status_code} - {response.text}"
                        )
                    
                    # Parse and validate JSON-RPC response
                    response_data = response.json()
                    DataValidator.validate_jsonrpc_response(response_data)
                    
                    return response_data
                    
            except httpx.TimeoutException as e:
                if attempt < max_retries:
                    logger.warning(f"JSON-RPC request timeout (attempt {attempt + 1}/{max_retries + 1}): {str(e)}")
                    # Wait before retrying with exponential backoff
                    await asyncio.sleep(retry_delay * (2 ** attempt))
                    continue
                else:
                    logger.error(f"JSON-RPC request timeout after {max_retries + 1} attempts: {str(e)}")
                    raise APIException(
                        status_code=status.HTTP_408_REQUEST_TIMEOUT,
                        error_code="JSONRPC_TIMEOUT",
                        detail=f"Request to Xero timed out after {self.timeout} seconds"
                    )
                    
            except APIException:
                # Re-raise API exceptions without retrying
                raise
                
            except Exception as e:
                if attempt < max_retries:
                    logger.warning(f"JSON-RPC request failed (attempt {attempt + 1}/{max_retries + 1}): {str(e)}")
                    # Wait before retrying with exponential backoff
                    await asyncio.sleep(retry_delay * (2 ** attempt))
                    continue
                else:
                    logger.error(f"JSON-RPC request failed after {max_retries + 1} attempts: {str(e)}")
                    raise APIException(
                        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                        error_code="JSONRPC_REQUEST_ERROR",
                        detail=f"Error sending JSON-RPC request: {str(e)}"
                    )
        
        # This should never be reached due to the loop structure, but just in case
        raise APIException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            error_code="JSONRPC_UNEXPECTED_ERROR",
            detail="Unexpected error in JSON-RPC request processing"
        )
    
    async def handle_request(self, request_data: str) -> Dict[str, Any]:
        """
        Handle an incoming JSON-RPC request
        """
        try:
            # Parse the request
            parsed_request = json.loads(request_data)
            
            # Validate the request
            DataValidator.validate_jsonrpc_request(parsed_request)
            
            # Process the request based on the method
            method_name = parsed_request.get('method')
            params = parsed_request.get('params', {})
            request_id = parsed_request.get('id')
            
            # For now, we'll just return a success response
            # In a real implementation, we would route to appropriate handlers
            # based on the method name
            
            # This is a simplified implementation - in reality, you would want to 
            # match the method to actual Xero API endpoints
            
            result = {
                "method": method_name,
                "params": params,
                "processed": datetime.utcnow().isoformat()
            }
            
            return {
                "jsonrpc": "2.0",
                "result": result,
                "id": request_id
            }
            
        except json.JSONDecodeError:
            return {
                "jsonrpc": "2.0",
                "error": {"code": -32700, "message": "Parse error"},
                "id": None
            }
        except APIException:
            # Re-raise API exceptions as they are already formatted properly
            raise
        except Exception as e:
            return {
                "jsonrpc": "2.0",
                "error": {"code": -32603, "message": f"Internal error: {str(e)}"},
                "id": parsed_request.get('id') if 'parsed_request' in locals() else None
            }


# Global instance of the handler
jsonrpc_handler = JSONRPCHandler()