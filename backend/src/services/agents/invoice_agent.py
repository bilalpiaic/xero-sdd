"""
Specialized invoice agent for handling invoice-related tasks
"""
from typing import Dict, Any, Optional
from ...services.xero_integration import xero_service
from ...services.data_validator import APIException
from fastapi import status


class InvoiceAgent:
    """
    Specialized agent for handling invoice-related tasks in the Xero system
    """
    
    def __init__(self):
        self.xero_service = xero_service
    
    async def create_invoice(self, xero_access_token: str, invoice_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create an invoice in Xero
        """
        try:
            # Validate required fields for invoice creation
            required_fields = ['Contact', 'LineItems']
            for field in required_fields:
                if field not in invoice_data:
                    raise APIException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        error_code="MISSING_REQUIRED_FIELD",
                        detail=f"Missing required field: {field} for invoice creation"
                    )
            
            # Call Xero service to create the invoice
            result = await self.xero_service.create_invoice(xero_access_token, invoice_data)
            return {
                "success": True,
                "result": result,
                "message": "Invoice created successfully"
            }
        except APIException:
            # Re-raise API exceptions
            raise
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to create invoice"
            }
    
    async def get_invoices(self, xero_access_token: str, filters: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Retrieve invoices from Xero with optional filters
        """
        try:
            # Get invoices from Xero
            result = await self.xero_service.get_invoices(xero_access_token)
            invoices = result.get('Invoices', [])
            
            # Apply filters if provided
            if filters:
                filtered_invoices = []
                for invoice in invoices:
                    matches = True
                    for key, value in filters.items():
                        if key not in invoice or str(invoice[key]).lower() != str(value).lower():
                            matches = False
                            break
                    if matches:
                        filtered_invoices.append(invoice)
                invoices = filtered_invoices
            
            return {
                "success": True,
                "invoices": invoices,
                "count": len(invoices)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to retrieve invoices"
            }
    
    async def process_invoice_query(self, xero_access_token: str, query_params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process various invoice-related queries
        """
        action = query_params.get('action', 'get')
        
        if action == 'create':
            return await self.create_invoice(xero_access_token, query_params.get('data', {}))
        elif action == 'get':
            filters = query_params.get('filters', {})
            return await self.get_invoices(xero_access_token, filters)
        else:
            # Default to getting invoices
            return await self.get_invoices(xero_access_token)
    
    async def process_invoice_task(self, xero_access_token: str, task_parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process an invoice-related task with detailed parameters
        """
        try:
            # Determine the specific task to perform
            task_type = task_parameters.get('type', 'get')
            
            if task_type == 'create':
                # Create an invoice
                invoice_data = task_parameters.get('invoice_data', {})
                return await self.create_invoice(xero_access_token, invoice_data)
            elif task_type == 'get':
                # Get existing invoices
                filters = task_parameters.get('filters', {})
                return await self.get_invoices(xero_access_token, filters)
            elif task_type == 'update_status':
                # Update invoice status - would require specific implementation
                invoice_id = task_parameters.get('invoice_id')
                new_status = task_parameters.get('status')
                return {
                    "success": False,
                    "error": "Update status functionality not implemented in this agent",
                    "message": f"Cannot update invoice {invoice_id} to status {new_status}"
                }
            else:
                # Default action - get invoices
                return await self.get_invoices(xero_access_token)
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "Error processing invoice task"
            }


# Global instance
invoice_agent = InvoiceAgent()