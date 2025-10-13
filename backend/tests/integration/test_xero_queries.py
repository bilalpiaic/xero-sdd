import pytest
from unittest.mock import patch, MagicMock, AsyncMock
from datetime import datetime, timedelta
from backend.src.services.xero_integration_service import XeroIntegrationService, XeroConfig
from backend.src.services.jsonrpc_server import process_xero_request
from backend.src.models.data_models import XeroData, XeroDataType
from backend.src.services.data_encryption import encryption_service


@pytest.fixture
def xero_config():
    """Fixture to provide Xero configuration for tests"""
    config = XeroConfig()
    config.client_id = "test_client_id"
    config.client_secret = "test_client_secret"
    config.tenant_id = "test_tenant_id"
    config.redirect_uri = "http://localhost:3000/api/auth/callback"
    return config


@pytest.mark.asyncio
async def test_integration_get_accounts_payable():
    """
    Integration test for retrieving accounts payable information
    Tests the full flow from JSON-RPC request to Xero API call
    """
    # Mock the Xero API response
    mock_accounts_payable = {
        "accounts": [
            {
                "account_id": "acc-123",
                "code": "200",
                "name": "Accounts Payable",
                "type": "CURRLIAB",
                "current_balance": 15000.00
            }
        ]
    }
    
    # Mock the Xero integration service
    with patch('backend.src.services.xero_integration_service.XeroIntegrationService.get_accounting_api') as mock_get_api:
        # Create mock API instance
        mock_accounting_api = AsyncMock()
        mock_accounting_api.get_accounts.return_value = MagicMock()
        mock_accounting_api.accounts = [
            MagicMock(account_id="acc-123", code="200", name="Accounts Payable", 
                     type="CURRLIAB", total=15000.00)
        ]
        
        # Configure the mocked API to be returned
        mock_get_api.return_value = mock_accounting_api
        
        # Create Xero integration service
        xero_service = XeroIntegrationService(XeroConfig())
        xero_service.set_tokens("test_access_token", "test_refresh_token", 3600)
        
        # Call the JSON-RPC method that handles Xero requests
        result = await process_xero_request(
            method="getAccountsPayable",
            params={"accountType": "CURRLIAB"},
            access_token="test_access_token"
        )
        
        # Verify the result
        assert result is not None
        assert hasattr(result, 'result')  # Assuming Success response has a result attribute


@pytest.mark.asyncio
async def test_integration_get_invoices():
    """
    Integration test for retrieving invoices
    Tests the full flow from JSON-RPC request to Xero API call
    """
    # Mock the Xero API response
    mock_invoices = {
        "invoices": [
            {
                "invoice_id": "inv-123",
                "invoice_number": "INV-001",
                "contact": {"name": "Test Client"},
                "line_items": [{"description": "Service", "line_amount": 500.00}],
                "status": "AUTHORISED",
                "total": 500.00
            }
        ]
    }
    
    # Mock the Xero integration service
    with patch('backend.src.services.xero_integration_service.XeroIntegrationService.get_accounting_api') as mock_get_api:
        # Create mock API instance
        mock_accounting_api = AsyncMock()
        mock_accounting_api.get_invoices.return_value = MagicMock()
        mock_accounting_api.invoices = [
            MagicMock(
                invoice_id="inv-123",
                invoice_number="INV-001",
                contact=MagicMock(name="Test Client"),
                line_items=[MagicMock(description="Service", line_amount=500.00)],
                status="AUTHORISED",
                total=500.00
            )
        ]
        
        # Configure the mocked API to be returned
        mock_get_api.return_value = mock_accounting_api
        
        # Create Xero integration service
        xero_service = XeroIntegrationService(XeroConfig())
        xero_service.set_tokens("test_access_token", "test_refresh_token", 3600)
        
        # Call the JSON-RPC method that handles Xero requests
        result = await process_xero_request(
            method="getInvoices",
            params={"status": "AUTHORISED"},
            access_token="test_access_token"
        )
        
        # Verify the result
        assert result is not None
        assert hasattr(result, 'result')  # Assuming Success response has a result attribute


@pytest.mark.asyncio
async def test_integration_create_invoice():
    """
    Integration test for creating an invoice
    Tests the full flow from JSON-RPC request to Xero API call
    """
    # Test data for creating an invoice
    invoice_data = {
        "type": "ACCREC",
        "contact_id": "contact-123",
        "line_items": [
            {
                "description": "Web development services",
                "quantity": 1,
                "unit_amount": 1000.00
            }
        ],
        "date": datetime.now().strftime("%Y-%m-%d"),
        "due_date": (datetime.now().replace(day=1) + timedelta(days=30)).strftime("%Y-%m-%d")
    }
    
    # Mock the Xero API response for invoice creation
    mock_created_invoice = MagicMock(
        invoice_id="inv-456",
        invoice_number="INV-002",
        status="DRAFT",
        total=1000.00
    )
    
    # Mock the Xero integration service
    with patch('backend.src.services.xero_integration_service.XeroIntegrationService.get_accounting_api') as mock_get_api:
        # Create mock API instance
        mock_accounting_api = AsyncMock()
        mock_accounting_api.create_invoices.return_value = MagicMock()
        mock_accounting_api.invoices = [mock_created_invoice]
        
        # Configure the mocked API to be returned
        mock_get_api.return_value = mock_accounting_api
        
        # Create Xero integration service
        xero_service = XeroIntegrationService(XeroConfig())
        xero_service.set_tokens("test_access_token", "test_refresh_token", 3600)
        
        # Call the JSON-RPC method that handles Xero requests
        result = await process_xero_request(
            method="createInvoice",
            params=invoice_data,
            access_token="test_access_token"
        )
        
        # Verify the result
        assert result is not None
        assert hasattr(result, 'result')  # Assuming Success response has a result attribute


def test_data_model_xero_data_encryption():
    """
    Integration test to ensure Xero data is properly encrypted/decrypted
    """
    # Test data
    test_raw_data = {"account_id": "acc-123", "balance": 15000.00, "name": "Accounts Payable"}
    test_normalized_data = {"id": "acc-123", "currentBalance": 15000.00, "displayName": "Accounts Payable"}
    
    # Create XeroData with encryption
    xero_data = XeroData(
        data_id="data-123",
        data_type=XeroDataType.ACCOUNT,
        xero_id="xero-acc-123",
        raw_data=test_raw_data,
        normalized_data=test_normalized_data,
        owner_user_id="user-123"
    )
    
    # Encrypt the data using our encryption service
    encrypted_raw = encryption_service.encrypt_data(test_raw_data)
    encrypted_normalized = encryption_service.encrypt_data(test_normalized_data)
    
    # Verify that the encrypted data is different from original
    assert encrypted_raw != str(test_raw_data).encode()
    assert encrypted_normalized != str(test_normalized_data).encode()
    
    # Decrypt the data and verify it matches original
    decrypted_raw = encryption_service.decrypt_data(encrypted_raw)
    decrypted_normalized = encryption_service.decrypt_data(encrypted_normalized)
    
    assert decrypted_raw == test_raw_data
    assert decrypted_normalized == test_normalized_data


if __name__ == "__main__":
    pytest.main([__file__])