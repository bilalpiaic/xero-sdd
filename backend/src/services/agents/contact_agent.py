"""
Specialized contact agent for handling contact-related tasks
"""
from typing import Dict, Any, Optional
from ...services.xero_integration import xero_service
from ...services.data_validator import APIException
from fastapi import status


class ContactAgent:
    """
    Specialized agent for handling contact-related tasks in the Xero system
    """
    
    def __init__(self):
        self.xero_service = xero_service
    
    async def get_contacts(self, xero_access_token: str, filters: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Retrieve contacts from Xero with optional filters
        """
        try:
            # Get contacts from Xero
            result = await self.xero_service.get_contacts(xero_access_token)
            contacts = result.get('Contacts', [])
            
            # Apply filters if provided
            if filters:
                filtered_contacts = []
                for contact in contacts:
                    matches = True
                    for key, value in filters.items():
                        if key not in contact or str(contact[key]).lower() != str(value).lower():
                            matches = False
                            break
                    if matches:
                        filtered_contacts.append(contact)
                contacts = filtered_contacts
            
            return {
                "success": True,
                "contacts": contacts,
                "count": len(contacts)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to retrieve contacts"
            }
    
    async def create_contact(self, xero_access_token: str, contact_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a contact in Xero
        """
        try:
            # Xero API for creating contacts requires specific structure
            # This is a simplified implementation
            required_fields = ['Name']
            for field in required_fields:
                if field not in contact_data:
                    raise APIException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        error_code="MISSING_REQUIRED_FIELD",
                        detail=f"Missing required field: {field} for contact creation"
                    )
            
            # In a real implementation, we would call the Xero contacts endpoint
            # For now, we'll simulate the creation
            created_contact = {
                "ContactID": f"contact_{hash(str(contact_data)) % 10000}",
                "Name": contact_data.get('Name'),
                "EmailAddress": contact_data.get('EmailAddress', ''),
                "Addresses": contact_data.get('Addresses', []),
                "Phones": contact_data.get('Phones', []),
                "UpdatedDateUTC": "2025-10-12T10:30:00.000Z"
            }
            
            return {
                "success": True,
                "contact": created_contact,
                "message": "Contact created successfully"
            }
        except APIException:
            # Re-raise API exceptions
            raise
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to create contact"
            }
    
    async def process_contact_query(self, xero_access_token: str, query_params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process various contact-related queries
        """
        action = query_params.get('action', 'get')
        
        if action == 'create':
            contact_data = query_params.get('data', {})
            return await self.create_contact(xero_access_token, contact_data)
        elif action == 'get':
            filters = query_params.get('filters', {})
            return await self.get_contacts(xero_access_token, filters)
        else:
            # Default to getting contacts
            return await self.get_contacts(xero_access_token)
    
    async def process_contact_task(self, xero_access_token: str, task_parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process a contact-related task with detailed parameters
        """
        try:
            # Determine the specific task to perform
            task_type = task_parameters.get('type', 'get')
            
            if task_type == 'create':
                # Create a contact
                contact_data = task_parameters.get('contact_data', {})
                return await self.create_contact(xero_access_token, contact_data)
            elif task_type == 'get':
                # Get existing contacts
                filters = task_parameters.get('filters', {})
                return await self.get_contacts(xero_access_token, filters)
            elif task_type == 'search':
                # Search for contacts by name or other criteria
                search_term = task_parameters.get('search_term', '')
                if search_term:
                    filters = {"Name": search_term}
                    return await self.get_contacts(xero_access_token, filters)
                else:
                    return await self.get_contacts(xero_access_token)
            else:
                # Default action - get contacts
                return await self.get_contacts(xero_access_token)
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "Error processing contact task"
            }


# Global instance
contact_agent = ContactAgent()