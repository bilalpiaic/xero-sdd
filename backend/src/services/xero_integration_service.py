from xero_python.api_client import ApiClient
from xero_python.configuration import Configuration
from xero_python.api import AccountingApi, AssetApi, IdentityApi, ProjectApi
from xero_python.rest import ApiException
from typing import Dict, List, Optional, Any
import asyncio
import os
from backend.src.services.data_encryption import encryption_service


class XeroConfig:
    """
    Configuration class for Xero API access
    """
    def __init__(self):
        self.client_id = os.getenv("XERO_CLIENT_ID")
        self.client_secret = os.getenv("XERO_CLIENT_SECRET")
        self.tenant_id = os.getenv("XERO_TENANT_ID")  # Organisation ID
        self.redirect_uri = os.getenv("XERO_REDIRECT_URI")
        self.api_url = "https://api.xero.com"


class XeroIntegrationService:
    """
    Service for integrating with Xero API
    """
    def __init__(self, config: XeroConfig):
        self.config = config
        self.access_token = None
        self.refresh_token = None
        self.token_expires_at = None
        self._api_client = None
        self._accounting_api = None
        self._identity_api = None
        self._asset_api = None
        self._project_api = None

    def set_tokens(self, access_token: str, refresh_token: str, expires_in: int):
        """
        Set the access and refresh tokens
        """
        self.access_token = access_token
        self.refresh_token = refresh_token
        # Calculate expiration time
        import time
        self.token_expires_at = time.time() + expires_in - 300  # 5 minutes before expiry

    def _ensure_valid_token(self):
        """
        Ensure we have a valid access token
        """
        import time
        if self.token_expires_at and time.time() >= self.token_expires_at:
            # Token has expired, refresh it
            self.refresh_access_token()

    def refresh_access_token(self):
        """
        Refresh the access token using the refresh token
        """
        if not self.refresh_token:
            raise Exception("No refresh token available")
        
        # In a real implementation, we would call Xero's token refresh endpoint
        # For now, we'll just raise an exception to indicate this needs implementation
        raise NotImplementedError("Token refresh functionality needs to be implemented")

    def _get_api_client(self) -> ApiClient:
        """
        Get the Xero API client with proper authentication
        """
        if not self.access_token:
            raise Exception("No access token available. Please authenticate first.")
        
        self._ensure_valid_token()
        
        # Create configuration
        configuration = Configuration(
            host=self.config.api_url
        )
        
        # Create API client with access token
        api_client = ApiClient(
            configuration,
            header_name="Authorization",
            header_value=f"Bearer {self.access_token}"
        )
        
        return api_client

    def get_accounting_api(self) -> AccountingApi:
        """
        Get the Xero Accounting API instance
        """
        if not self._accounting_api:
            api_client = self._get_api_client()
            self._accounting_api = AccountingApi(api_client)
        return self._accounting_api

    def get_identity_api(self) -> IdentityApi:
        """
        Get the Xero Identity API instance
        """
        if not self._identity_api:
            api_client = self._get_api_client()
            self._identity_api = IdentityApi(api_client)
        return self._identity_api

    # Core Xero operations
    
    async def get_organisation_info(self) -> Dict[str, Any]:
        """
        Get organisation information from Xero
        """
        try:
            api_instance = self.get_identity_api()
            # Get all connections for this user
            connections = api_instance.connection_get()
            
            if not connections or len(connections) == 0:
                raise Exception("No Xero organisation connections found")
            
            # For simplicity, we'll use the first connection
            # In a real app, we might want to handle multiple organisations
            connection = connections[0]
            tenant_id = connection.tenant_id
            
            # Now get accounting info using the Accounting API
            accounting_api = self.get_accounting_api()
            organisations = accounting_api.get_organisations(tenant_id)
            
            # Return the first organisation's details
            if organisations and organisations.organisations:
                org = organisations.organisations[0]
                return {
                    "id": str(org.organisation_id),
                    "name": org.name,
                    "legal_name": org.legal_name,
                    "version": org.xero_version,
                    "country_code": org.country_code,
                    "base_currency": org.base_currency,
                    "created_date_utc": org.created_date_utc
                }
            else:
                raise Exception("No organisation details found")
                
        except ApiException as e:
            print(f"Exception when calling Xero API: {e}")
            raise e
    
    async def get_accounts(self) -> List[Dict[str, Any]]:
        """
        Retrieve all accounts from Xero
        """
        try:
            api_instance = self.get_accounting_api()
            # This requires the tenant_id (organisation ID)
            # In a real implementation, this would come from the connection
            organisations = await self.get_organisation_info()
            tenant_id = self.config.tenant_id  # This should be properly set
            
            # Get all accounts
            accounts = api_instance.get_accounts(tenant_id)
            
            result = []
            for account in accounts.accounts:
                result.append({
                    "account_id": str(account.account_id),
                    "code": account.code,
                    "name": account.name,
                    "type": account.type,
                    "bank_account_number": getattr(account, 'bank_account_number', None),
                    "status": account.status,
                    "description": account.description
                })
            
            return result
        except ApiException as e:
            print(f"Exception when calling Xero API: {e}")
            raise e

    async def get_contacts(self) -> List[Dict[str, Any]]:
        """
        Retrieve all contacts from Xero
        """
        try:
            api_instance = self.get_accounting_api()
            tenant_id = self.config.tenant_id  # This should be properly set
            
            # Get all contacts
            contacts = api_instance.get_contacts(tenant_id)
            
            result = []
            for contact in contacts.contacts:
                result.append({
                    "contact_id": str(contact.contact_id),
                    "contact_number": contact.contact_number,
                    "name": contact.name,
                    "first_name": getattr(contact, 'first_name', None),
                    "last_name": getattr(contact, 'last_name', None),
                    "email_address": contact.email_address,
                    "contact_status": contact.contact_status
                })
            
            return result
        except ApiException as e:
            print(f"Exception when calling Xero API: {e}")
            raise e

    async def get_invoices(self) -> List[Dict[str, Any]]:
        """
        Retrieve all invoices from Xero
        """
        try:
            api_instance = self.get_accounting_api()
            tenant_id = self.config.tenant_id  # This should be properly set
            
            # Get all invoices
            invoices = api_instance.get_invoices(tenant_id)
            
            result = []
            for invoice in invoices.invoices:
                result.append({
                    "invoice_id": str(invoice.invoice_id),
                    "type": invoice.type,
                    "invoice_number": invoice.invoice_number,
                    "reference": invoice.reference,
                    "date": invoice.date,
                    "due_date": invoice.due_date,
                    "line_items": [str(item.description) for item in invoice.line_items],
                    "status": invoice.status,
                    "total": invoice.total,
                    "currency_code": invoice.currency_code
                })
            
            return result
        except ApiException as e:
            print(f"Exception when calling Xero API: {e}")
            raise e

    async def create_invoice(self, invoice_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a new invoice in Xero
        """
        try:
            from xero_python.models import Invoice, Contact, LineItem
            
            api_instance = self.get_accounting_api()
            tenant_id = self.config.tenant_id  # This should be properly set
            
            # Create contact object
            contact = Contact(
                contact_id=invoice_data["contact_id"]
            )
            
            # Create line items
            line_items = []
            for item_data in invoice_data["line_items"]:
                line_item = LineItem(
                    description=item_data["description"],
                    quantity=item_data["quantity"],
                    unit_amount=item_data["unit_amount"]
                )
                line_items.append(line_item)
            
            # Create invoice object
            invoice = Invoice(
                type=invoice_data["type"],
                contact=contact,
                line_items=line_items,
                date=invoice_data.get("date"),
                due_date=invoice_data.get("due_date"),
                reference=invoice_data.get("reference", ""),
            )
            
            # Create invoices object and add our invoice
            from xero_python.models import Invoices
            invoices = Invoices(invoices=[invoice])
            
            # Create the invoice
            created_invoices = api_instance.create_invoices(tenant_id, invoices)
            
            # Return the created invoice
            created_invoice = created_invoices.invoices[0]
            return {
                "invoice_id": str(created_invoice.invoice_id),
                "invoice_number": created_invoice.invoice_number,
                "status": created_invoice.status,
                "total": created_invoice.total
            }
        except ApiException as e:
            print(f"Exception when calling Xero API: {e}")
            raise e