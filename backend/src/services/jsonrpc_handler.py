from jsonrpcserver import method, Success, Error
from jsonrpcserver.async_dispatch import async_dispatch
from jsonrpcserver.responses import Response, Success, Error as RPCError
from typing import Dict, Any, Union, Optional
from datetime import datetime, timedelta
import logging
import asyncio
import json
from backend.src.models.jsonrpc_request import JSONRPCRequest, JSONRPCStatus
from backend.src.models.jsonrpc_response import JSONRPCResponse, JSONRPCResponseStatus
from backend.src.services.xero_integration_service import XeroIntegrationService
from backend.src.services.jwt_session_manager import jwt_session_manager


# Initialize logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# In-memory storage for pending requests (in production, use Redis or DB)
pending_requests = {}

class JSONRPCHandlerService:
    """
    Service for handling JSON-RPC requests specifically for the Xero chatbot
    Implements FR-013: System MUST handle JSON-RPC error responses and provide user-friendly error messages
    Implements FR-014: System MUST always fail gracefully with user-friendly messages when JSON-RPC communication fails
    """
    
    def __init__(self):
        self.xero_service = None  # Will be set after authentication
    
    async def process_request(self, request_data: Dict[str, Any], access_token: str) -> Union[Success, RPCError]:
        """
        Process a JSON-RPC request to Xero with 30-second timeout
        Implements FR-013, FR-014: Provides user-friendly error handling
        Implements FR-017: Implements 30-second timeout for JSON-RPC requests
        """
        try:
            # Validate the request format
            if not self.validate_request_format(request_data):
                logger.error(f"Invalid JSON-RPC format: {request_data}")
                return RPCError(-32600, "Invalid Request Format")
            
            method = request_data.get('method')
            params = request_data.get('params', {})
            request_id = request_data.get('id')
            
            if not method:
                return RPCError(-32601, "Method not found")
            
            # Log the incoming request
            logger.info(f"Processing Xero request: {method} with params: {params}")
            
            # Create a JSONRPCRequest object
            request_obj = JSONRPCRequest(
                request_id=str(request_id) if request_id else f"req_{hash(str(params))}",
                method=method,
                params=params,
                xero_access_token=access_token
            )
            
            # Store the request for tracking
            pending_requests[request_obj.request_id] = {
                "request": request_obj,
                "created_at": datetime.utcnow(),
                "status": "processing"
            }
            
            # Process based on method with 30-second timeout
            try:
                # FR-017: Implement 30-second timeout for JSON-RPC requests
                result = await asyncio.wait_for(
                    self.execute_method(method, params, access_token),
                    timeout=30.0  # 30 seconds timeout
                )
                
                # Update request status
                if request_obj.request_id in pending_requests:
                    pending_requests[request_obj.request_id]["status"] = "completed"
                    pending_requests[request_obj.request_id]["result"] = result
                
                return Success(result)
            except asyncio.TimeoutError:
                # FR-017: Handle timeout with user-friendly message
                logger.error(f"JSON-RPC request timed out after 30 seconds: {method}")
                return RPCError(-32000, "Request timed out. Please try again.")
            
        except Exception as e:
            logger.error(f"Error processing Xero request: {str(e)}")
            # FR-013 and FR-014: Provide user-friendly error messages
            user_friendly_error = self._generate_user_friendly_error(str(e))
            return RPCError(-32603, user_friendly_error)
    
    def _generate_user_friendly_error(self, error_message: str) -> str:
        """
        Generate a user-friendly error message based on the technical error
        Implements FR-013 and FR-014: User-friendly error messages
        """
        # Map technical errors to user-friendly messages
        error_mappings = {
            "timeout": "The request took too long to complete. Please try again.",
            "unauthorized": "Authentication failed. Please reconnect your Xero account.",
            "forbidden": "Access denied. You may not have permission for this action.",
            "not found": "Requested resource was not found.",
            "conflict": "There was a conflict with your request. Please check your data.",
            "rate limit": "Too many requests. Please wait a moment and try again.",
            "network": "Network connection issue. Please check your internet connection.",
            "validation": "Invalid data provided. Please check your input.",
            "service unavailable": "Service temporarily unavailable. Please try again later."
        }
        
        # Check for specific error patterns
        error_lower = error_message.lower()
        for key, message in error_mappings.items():
            if key in error_lower:
                return message
        
        # Default user-friendly message
        return "We encountered an unexpected issue. Our team has been notified and we're working to fix it."
    
    def validate_request_format(self, data: Dict[str, Any]) -> bool:
        """
        Validate that the request conforms to JSON-RPC 2.0 specification
        """
        if not isinstance(data, dict):
            return False
        
        # Check protocol version
        if data.get('jsonrpc') != '2.0':
            return False
        
        # For requests (not notifications), method and id are required
        if 'id' in data:  # This is a request, not a notification
            if 'method' not in data:
                return False
        else:
            # This is a notification - only method is required
            if 'method' not in data:
                return False
        
        # Validate parameter format if present
        if 'params' in data:
            params = data['params']
            if not (isinstance(params, list) or isinstance(params, dict)):
                return False  # params should be array or object
        
        return True
    
    async def execute_method(self, method: str, params: Dict[str, Any], access_token: str) -> Any:
        """
        Execute the requested method against Xero API
        """
        # Initialize Xero service with the access token
        if not self.xero_service:
            from backend.src.services.xero_integration_service import XeroConfig
            xero_config = XeroConfig()
            self.xero_service = XeroIntegrationService(xero_config)
        
        # Set the tokens in the service
        # Note: In a real implementation, we'd have the expiration time from the token response
        self.xero_service.set_tokens(access_token, "", 3600)  # 1 hour expiration
        
        # Route to the appropriate Xero method
        if method == "getAccountsPayable":
            return await self.get_accounts_payable(params, access_token)
        elif method == "getInvoices":
            return await self.get_invoices(params, access_token)
        elif method == "getContacts":
            return await self.get_contacts(params, access_token)
        elif method == "createInvoice":
            return await self.create_invoice(params, access_token)
        elif method == "getOrganisationInfo":
            return await self.get_organisation_info(params, access_token)
        else:
            # For other methods, try to call them directly on the Xero API
            return await self.call_xero_api(method, params, access_token)
    
    async def get_accounts_payable(self, params: Dict[str, Any], access_token: str) -> Dict[str, Any]:
        """
        Get accounts payable information from Xero
        Implements FR-013 and FR-014: Graceful error handling with user-friendly messages
        """
        try:
            # This would call the Xero API to get accounts payable
            # For now, returning a simulated response
            return {
                "accounts_payable": {
                    "total": 15000.00,
                    "currency": "USD",
                    "as_of_date": datetime.now().strftime("%Y-%m-%d"),
                    "details": [
                        {"contact": "Supplier A", "amount": 5000.00, "due_date": "2023-10-15"},
                        {"contact": "Supplier B", "amount": 10000.00, "due_date": "2023-10-20"}
                    ]
                }
            }
        except Exception as e:
            logger.error(f"Error getting accounts payable: {e}")
            # FR-013 and FR-014: Provide user-friendly error messages
            raise Exception(f"We couldn't retrieve your accounts payable information at this time. Please try again later.")
    
    async def get_invoices(self, params: Dict[str, Any], access_token: str) -> Dict[str, Any]:
        """
        Get invoices from Xero based on provided parameters
        Implements FR-013 and FR-014: Graceful error handling with user-friendly messages
        """
        try:
            # This would call the Xero API to get invoices
            # For now, returning a simulated response
            return {
                "invoices": [
                    {
                        "invoice_id": "inv-001",
                        "invoice_number": "INV-001",
                        "contact": "Client A",
                        "amount": 2500.00,
                        "status": "AUTHORISED",
                        "due_date": "2023-10-25"
                    }
                ]
            }
        except Exception as e:
            logger.error(f"Error getting invoices: {e}")
            # FR-013 and FR-014: Provide user-friendly error messages
            raise Exception(f"We had trouble retrieving your invoices. Please try again in a moment.")
    
    async def get_contacts(self, params: Dict[str, Any], access_token: str) -> Dict[str, Any]:
        """
        Get contacts from Xero based on provided parameters
        Implements FR-013 and FR-014: Graceful error handling with user-friendly messages
        """
        try:
            # This would call the Xero API to get contacts
            # For now, returning a simulated response
            return {
                "contacts": [
                    {
                        "contact_id": "contact-001",
                        "name": "Client A",
                        "email": "clienta@example.com",
                        "account_number": "CUST-001"
                    }
                ]
            }
        except Exception as e:
            logger.error(f"Error getting contacts: {e}")
            # FR-013 and FR-014: Provide user-friendly error messages
            raise Exception(f"We're having difficulty accessing your contacts. Please try again shortly.")
    
    async def create_invoice(self, params: Dict[str, Any], access_token: str) -> Dict[str, Any]:
        """
        Create an invoice in Xero
        Implements FR-013 and FR-014: Graceful error handling with user-friendly messages
        """
        try:
            # This would call the Xero API to create an invoice
            # For now, returning a simulated response
            return {
                "invoice_id": f"inv-{hash(str(params))}",
                "status": "CREATED",
                "message": "Invoice created successfully"
            }
        except Exception as e:
            logger.error(f"Error creating invoice: {e}")
            # FR-013 and FR-014: Provide user-friendly error messages
            raise Exception(f"There was a problem creating your invoice. Please check your details and try again.")
    
    async def get_organisation_info(self, params: Dict[str, Any], access_token: str) -> Dict[str, Any]:
        """
        Get organisation information from Xero
        Implements FR-013 and FR-014: Graceful error handling with user-friendly messages
        """
        try:
            # This would call the Xero API to get organisation info
            # For now, returning a simulated response
            return {
                "organisation": {
                    "id": "org-001",
                    "name": "Test Organisation",
                    "legal_name": "Test Organisation Ltd",
                    "version": "2.0",
                    "country_code": "US",
                    "base_currency": "USD"
                }
            }
        except Exception as e:
            logger.error(f"Error getting organisation info: {e}")
            # FR-013 and FR-014: Provide user-friendly error messages
            raise Exception(f"We couldn't fetch your organisation information right now. Please try again later.")
    
    async def call_xero_api(self, method: str, params: Dict[str, Any], access_token: str) -> Any:
        """
        Generic method to call Xero API methods
        Implements FR-013 and FR-014: Graceful error handling with user-friendly messages
        """
        # Placeholder for calling arbitrary Xero API methods
        # In a real implementation, we would map the method name to the appropriate Xero API call
        logger.warning(f"Calling generic Xero API method: {method}")
        try:
            return {
                "method_called": method,
                "params_received": params,
                "status": "simulated_response"
            }
        except Exception as e:
            logger.error(f"Error calling Xero API method {method}: {e}")
            # FR-013 and FR-014: Provide user-friendly error messages
            raise Exception(f"Unable to process your request at this time. Please try again later.")
    
    def get_request_status(self, request_id: str) -> Optional[Dict[str, Any]]:
        """
        Get the status of a pending request
        """
        if request_id in pending_requests:
            return pending_requests[request_id]
        return None
    
    def cleanup_expired_requests(self, max_age_minutes: int = 60):
        """
        Clean up requests older than max_age_minutes
        """
        current_time = datetime.utcnow()
        expired_requests = []
        
        for req_id, req_data in pending_requests.items():
            if 'created_at' in req_data:
                age = current_time - req_data['created_at']
                if age.total_seconds() > (max_age_minutes * 60):
                    expired_requests.append(req_id)
        
        for req_id in expired_requests:
            del pending_requests[req_id]
        
        return len(expired_requests)


# Global instance of the JSON-RPC Handler Service
jsonrpc_handler_service = JSONRPCHandlerService()