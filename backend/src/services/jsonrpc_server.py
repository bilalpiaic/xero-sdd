from jsonrpcserver import method, Success, Error
from jsonrpcserver.async_dispatch import async_dispatch
from jsonrpcserver.responses import Response
from typing import Dict, Any, Union
import logging
from starlette.requests import Request
import asyncio


# Initialize logging for JSON-RPC
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Store for pending requests (in a real app, this would be in Redis or DB)
pending_requests = {}

@method
async def process_xero_request(method: str, params: Dict[str, Any], access_token: str) -> Union[Success, Error]:
    """
    Process Xero API request via JSON-RPC
    This is a placeholder implementation - actual integration would call Xero API
    """
    try:
        # Log the incoming request
        logger.info(f"Processing Xero request: {method} with params: {params}")
        
        # Store the request for tracking
        request_id = f"{method}_{hash(str(params))}"
        pending_requests[request_id] = {
            "method": method,
            "params": params,
            "access_token": access_token,
            "status": "processing"
        }
        
        # Placeholder for actual Xero API call
        # In a real implementation, this would interact with Xero's API using the access token
        result = await simulate_xero_api_call(method, params, access_token)
        
        # Update request status
        pending_requests[request_id]["status"] = "completed"
        pending_requests[request_id]["result"] = result
        
        return Success(result)
    except Exception as e:
        logger.error(f"Error processing Xero request: {str(e)}")
        return Error(-32603, str(e))

@method
async def health_check() -> Union[Success, Error]:
    """
    Health check method for the JSON-RPC server
    """
    try:
        return Success({"status": "healthy", "timestamp": asyncio.get_event_loop().time()})
    except Exception as e:
        logger.error(f"Health check error: {str(e)}")
        return Error(-32603, str(e))

@method
async def get_request_status(request_id: str) -> Union[Success, Error]:
    """
    Get the status of a pending request
    """
    try:
        if request_id in pending_requests:
            return Success(pending_requests[request_id])
        else:
            return Error(-32000, f"Request {request_id} not found")
    except Exception as e:
        logger.error(f"Error getting request status: {str(e)}")
        return Error(-32603, str(e))

async def simulate_xero_api_call(method: str, params: Dict[str, Any], access_token: str) -> Dict[str, Any]:
    """
    Simulate a Xero API call (in real implementation, this would make actual API calls)
    """
    # In a real implementation, this would make actual calls to Xero API
    # using the provided access token and parameters
    await asyncio.sleep(0.1)  # Simulate API call delay
    
    # Placeholder response
    return {
        "method": method,
        "params": params,
        "result": f"Simulated result for {method}",
        "timestamp": asyncio.get_event_loop().time()
    }


# JSONRPC handler class to encapsulate the server logic
class JSONRPCHandler:
    """
    Handler for JSON-RPC server functionality
    """
    
    def __init__(self):
        self.methods = [process_xero_request, health_check, get_request_status]
        
    async def handle_request(self, request: Request) -> Response:
        """
        Handle an incoming JSON-RPC request
        """
        data = await request.json()
        response = await async_dispatch(data)
        return response

# Create global handler instance
jsonrpc_handler = JSONRPCHandler()