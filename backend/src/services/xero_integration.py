"""
Xero integration service for handling API calls and OAuth management
"""
import time
import uuid
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from ..config.settings import settings
from .authentication import AuthenticationService
from .jsonrpc_handler import jsonrpc_handler
from .data_validator import APIException
from fastapi import status
import httpx


class XeroIntegrationService:
    """
    Service class for integrating with Xero API
    """
    
    def __init__(self):
        self.auth_service = AuthenticationService()
        self.base_url = settings.xero_api_base_url
        self.timeout = settings.jsonrpc_timeout  # 30 seconds as per requirements
    
    async def get_xero_access_token(self, refresh_token: str) -> Dict[str, Any]:
        """
        Refresh Xero access token using refresh token
        """
        try:
            token_data = await self.auth_service.refresh_access_token(refresh_token)
            return token_data
        except Exception as e:
            raise APIException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                error_code="TOKEN_REFRESH_FAILED",
                detail=f"Failed to refresh Xero access token: {str(e)}"
            )
    
    async def make_xero_api_call(
        self, 
        endpoint: str, 
        access_token: str, 
        method: str = "GET", 
        data: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Make an API call to Xero using the provided access token
        """
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                url = f"{self.base_url}/{endpoint}"
                
                if method.upper() == "GET":
                    response = await client.get(url, headers=headers)
                elif method.upper() == "POST":
                    response = await client.post(url, headers=headers, json=data)
                elif method.upper() == "PUT":
                    response = await client.put(url, headers=headers, json=data)
                elif method.upper() == "DELETE":
                    response = await client.delete(url, headers=headers)
                else:
                    raise APIException(
                        status_code=status.HTTP_405_METHOD_NOT_ALLOWED,
                        error_code="UNSUPPORTED_METHOD",
                        detail=f"HTTP method {method} not supported"
                    )
                
                if response.status_code >= 400:
                    raise APIException(
                        status_code=response.status_code,
                        error_code="XERO_API_ERROR",
                        detail=f"Xero API error: {response.status_code} - {response.text}"
                    )
                
                return response.json()
                
        except httpx.TimeoutException:
            raise APIException(
                status_code=status.HTTP_408_REQUEST_TIMEOUT,
                error_code="XERO_API_TIMEOUT",
                detail=f"Xero API call timed out after {self.timeout} seconds"
            )
        except Exception as e:
            raise APIException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                error_code="XERO_API_ERROR",
                detail=f"Error making Xero API call: {str(e)}"
            )
    
    async def get_organization_info(self, access_token: str) -> Dict[str, Any]:
        """
        Get organization information from Xero
        """
        return await self.make_xero_api_call(
            endpoint="api.xro/2.0/Organisation",
            access_token=access_token,
            method="GET"
        )
    
    async def get_accounts(self, access_token: str) -> Dict[str, Any]:
        """
        Get accounts from Xero
        """
        return await self.make_xero_api_call(
            endpoint="api.xro/2.0/Accounts",
            access_token=access_token,
            method="GET"
        )
    
    async def get_contacts(self, access_token: str) -> Dict[str, Any]:
        """
        Get contacts from Xero
        """
        return await self.make_xero_api_call(
            endpoint="api.xro/2.0/Contacts",
            access_token=access_token,
            method="GET"
        )
    
    async def get_invoices(self, access_token: str) -> Dict[str, Any]:
        """
        Get invoices from Xero
        """
        return await self.make_xero_api_call(
            endpoint="api.xro/2.0/Invoices",
            access_token=access_token,
            method="GET"
        )
    
    async def get_accounting_reports(self, access_token: str, report_id: str) -> Dict[str, Any]:
        """
        Get specific accounting report from Xero
        """
        return await self.make_xero_api_call(
            endpoint=f"api.xro/2.0/Reports/{report_id}",
            access_token=access_token,
            method="GET"
        )
    
    async def validate_xero_connection(self, access_token: str) -> bool:
        """
        Validate if the Xero connection is still active
        """
        try:
            # Try to get basic organization info to validate connection
            await self.get_organization_info(access_token)
            return True
        except:
            return False
    
    async def create_invoice(self, access_token: str, invoice_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create an invoice in Xero
        """
        return await self.make_xero_api_call(
            endpoint="api.xro/2.0/Invoices",
            access_token=access_token,
            method="POST",
            data=invoice_data
        )


# Global instance
xero_service = XeroIntegrationService()