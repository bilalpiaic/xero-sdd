from fastapi import Request, HTTPException, status
from typing import Dict, Any, Awaitable, Callable
from jsonrpcserver import async_dispatch
from jsonrpcserver.responses import Response, Success, Error
from jsonrpcserver import const
import json
import logging
from pydantic import BaseModel, ValidationError

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class JSONRPC2Validator:
    """
    Middleware to validate JSON-RPC 2.0 specification compliance
    """
    
    @staticmethod
    def validate_request_format(data: Dict[str, Any]) -> bool:
        """
        Validate that the request conforms to JSON-RPC 2.0 specification
        """
        # Check if it's a batch request (array of requests)
        if isinstance(data, list):
            return all(JSONRPC2Validator.validate_request_format(request) for request in data)
        
        # For single request, check required fields
        if not isinstance(data, dict):
            return False
        
        # Check protocol version
        if data.get('jsonrpc') != '2.0':
            return False
        
        # Requests must have either 'method' (for requests) or 'id' (for requests, not notifications)
        has_method = 'method' in data
        has_id = 'id' in data
        has_result = 'result' in data
        has_error = 'error' in data
        
        # Determine if it's a request/notification or response
        if not has_result and not has_error:  # It's a request or notification
            if not has_method:  # Missing method means invalid request
                return False
            # Valid requests can have id (request) or not have id (notification)
        else:  # It's a response
            # Responses must have either result or error, not both
            if has_result and has_error:
                return False
            if not has_result and not has_error:
                return False
            # Responses must have id
            if not has_id:
                return False
        
        # Validate parameter format if present
        if 'params' in data:
            params = data['params']
            if not (isinstance(params, list) or isinstance(params, dict) or has_method is False):
                # params should be array or object if method exists
                pass  # This is OK, just noting the case
        
        return True

    @staticmethod
    def validate_method_name(method: str) -> bool:
        """
        Validate that the method name is valid according to JSON-RPC 2.0 spec
        """
        if not isinstance(method, str):
            return False
        
        # Method names that begin with "rpc." are reserved for system calls
        # and should not be used by applications
        if method.startswith('rpc.'):
            return False
        
        # Method name shouldn't be empty
        if not method:
            return False
        
        return True

    @staticmethod
    def validate_id_type(id_value: Any) -> bool:
        """
        Validate that the ID is of an allowed type (string, number, or null)
        """
        return id_value is None or isinstance(id_value, (str, int, float))


class JSONRPC2ValidationMiddleware:
    """
    FastAPI middleware to validate JSON-RPC 2.0 compliance
    """
    
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope['type'] != 'http':
            await self.app(scope, receive, send)
            return

        request = Request(scope, receive)
        
        # Check if this is a JSON-RPC request (based on content-type or other indicators)
        content_type = request.headers.get('content-type', '').lower()
        if 'application/json' in content_type or 'application/jsonrpc' in content_type:
            # Read the request body
            body = await request.body()
            if body:
                try:
                    data = json.loads(body.decode('utf-8'))
                    
                    # Validate JSON-RPC 2.0 format
                    if not JSONRPC2Validator.validate_request_format(data):
                        # Log the validation error
                        logger.warning(f"Invalid JSON-RPC 2.0 format: {data}")
                        
                        # Return JSON-RPC error response
                        invalid_request_error = Error(
                            const.INVALID_REQUEST, 
                            "Invalid Request: Does not conform to JSON-RPC 2.0 specification"
                        )
                        
                        # Prepare response
                        response_data = {
                            "jsonrpc": "2.0",
                            "error": {
                                "code": invalid_request_error.code,
                                "message": invalid_request_error.message
                            },
                            "id": data.get('id') if isinstance(data, dict) else None
                        }
                        
                        # Send error response
                        await send({
                            'type': 'http.response.start',
                            'status': 200,
                            'headers': [
                                [b'content-type', b'application/json'],
                            ],
                        })
                        await send({
                            'type': 'http.response.body',
                            'body': json.dumps(response_data).encode('utf-8'),
                        })
                        return
                    
                    # Additional validation for individual requests in a batch
                    if isinstance(data, list):
                        for item in data:
                            if isinstance(item, dict) and 'method' in item:
                                if not JSONRPC2Validator.validate_method_name(item['method']):
                                    logger.warning(f"Invalid method name: {item['method']}")
                                    # For simplicity, we'll continue processing but in a real system
                                    # you might want to reject the entire batch
                    elif isinstance(data, dict) and 'method' in data:
                        if not JSONRPC2Validator.validate_method_name(data['method']):
                            logger.warning(f"Invalid method name: {data['method']}")
                
                except json.JSONDecodeError:
                    # Not a valid JSON request
                    logger.warning("Invalid JSON in request body")
                    pass
        
        # Continue with the original app if validation passes
        await self.app(scope, receive, send)


# Additional utility function for validation checks
async def validate_jsonrpc2_request(data: Dict[str, Any]) -> tuple[bool, str]:
    """
    Validate a JSON-RPC 2.0 request and return (is_valid, error_message)
    """
    if not JSONRPC2Validator.validate_request_format(data):
        return False, "Request does not conform to JSON-RPC 2.0 specification"
    
    if isinstance(data, dict) and 'method' in data:
        if not JSONRPC2Validator.validate_method_name(data['method']):
            return False, f"Method name '{data['method']}' is invalid"
    
    return True, ""