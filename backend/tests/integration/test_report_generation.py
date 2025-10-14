"""
Integration tests for complex financial report generation
"""
import pytest
from fastapi.testclient import TestClient
from src.api.main import app
from unittest.mock import patch, MagicMock
from src.services.chat_service import chat_service
from src.services.xero_integration import xero_service


@pytest.fixture
def client():
    """Test client for the API"""
    return TestClient(app)


@pytest.mark.asyncio
async def test_financial_report_generation_integration():
    """Integration test for generating complex financial reports"""
    with patch.object(chat_service, 'get_session') as mock_get_session, \
         patch.object(xero_service, 'get_accounting_reports') as mock_get_reports, \
         patch('src.services.nlp_processor.nlp_processor.process_query') as mock_process:
        
        # Mock a valid session
        mock_get_session.return_value = {
            "user_id": "test_user",
            "auth_token": "test_token",
            "last_activity": "2025-10-12T10:30:00Z",
            "conversation_context": {},
            "is_active": True
        }
        
        # Mock Xero API response for reports
        mock_get_reports.return_value = {
            "Reports": [{
                "ReportID": "profit_and_loss",
                "ReportName": "Profit and Loss",
                "Fields": [
                    {"FieldName": "TotalIncome", "Value": 50000},
                    {"FieldName": "TotalExpenses", "Value": 30000},
                    {"FieldName": "NetProfit", "Value": 20000}
                ]
            }]
        }
        
        # Mock NLP processor response
        mock_process.return_value = {
            "success": True,
            "response": "Profit and Loss report generated: Total Income: $50,000, Total Expenses: $30,000, Net Profit: $20,000",
            "execution_path": ["report_agent_executed"],
            "intermediate_steps": [
                {"agent": "report_agent", "action": "fetched_data", "result": "financial_data"},
                {"agent": "report_agent", "action": "formatted_report", "result": "formatted_report"}
            ],
            "error": None,
            "session_id": "test_session_123"
        }
        
        client = TestClient(app)
        
        # Send request for financial report
        report_request = {
            "sessionId": "test_session_123",
            "message": "Generate the monthly profit and loss statement",
            "timestamp": "2025-10-12T10:35:00Z"
        }
        
        response = client.post("/api/chat/send", json=report_request)
        assert response.status_code == 200
        
        # Verify response
        data = response.json()
        assert "messageId" in data
        assert "response" in data
        assert "profit" in data["response"].lower() or "income" in data["response"].lower()


@pytest.mark.asyncio
async def test_balance_sheet_generation_integration():
    """Integration test for generating balance sheet reports"""
    with patch.object(chat_service, 'get_session') as mock_get_session, \
         patch.object(xero_service, 'get_accounts') as mock_get_accounts, \
         patch('src.services.nlp_processor.nlp_processor.process_query') as mock_process:
        
        # Mock a valid session
        mock_get_session.return_value = {
            "user_id": "test_user",
            "auth_token": "test_token",
            "last_activity": "2025-10-12T10:30:00Z",
            "conversation_context": {},
            "is_active": True
        }
        
        # Mock Xero API response for accounts
        mock_get_accounts.return_value = {
            "Accounts": [
                {"Name": "Bank Account", "Code": "1001", "Type": "BANK", "Balance": 10000},
                {"Name": "Accounts Receivable", "Code": "1200", "Type": "CURRENT", "Balance": 5000},
                {"Name": "Accounts Payable", "Code": "2000", "Type": "CURRENT", "Balance": 3000}
            ]
        }
        
        # Mock NLP processor response
        mock_process.return_value = {
            "success": True,
            "response": "Balance sheet generated: Assets: $15,000, Liabilities: $3,000",
            "execution_path": ["report_agent_executed"],
            "intermediate_steps": [],
            "error": None,
            "session_id": "test_session_123"
        }
        
        client = TestClient(app)
        
        # Send request for balance sheet
        balance_sheet_request = {
            "sessionId": "test_session_123",
            "message": "Show me the current balance sheet",
            "timestamp": "2025-10-12T10:40:00Z"
        }
        
        response = client.post("/api/chat/send", json=balance_sheet_request)
        assert response.status_code == 200
        
        # Verify response contains balance sheet information
        data = response.json()
        assert "response" in data
        assert "balance" in data["response"].lower()


@pytest.mark.asyncio
async def test_cash_flow_report_integration():
    """Integration test for generating cash flow reports"""
    with patch.object(chat_service, 'get_session') as mock_get_session, \
         patch.object(xero_service, 'get_invoices') as mock_get_invoices, \
         patch('src.services.nlp_processor.nlp_processor.process_query') as mock_process:
        
        # Mock a valid session
        mock_get_session.return_value = {
            "user_id": "test_user",
            "auth_token": "test_token",
            "last_activity": "2025-10-12T10:30:00Z",
            "conversation_context": {},
            "is_active": True
        }
        
        # Mock Xero API response for invoices
        mock_get_invoices.return_value = {
            "Invoices": [
                {"InvoiceID": "INV001", "Amount": 2000, "Status": "AUTHORISED", "Date": "2025-09-15"},
                {"InvoiceID": "INV002", "Amount": 1500, "Status": "PAID", "Date": "2025-09-10"}
            ]
        }
        
        # Mock NLP processor response
        mock_process.return_value = {
            "success": True,
            "response": "Cash flow report: Incoming: $3,500 from invoices",
            "execution_path": ["report_agent_executed"],
            "intermediate_steps": [],
            "error": None,
            "session_id": "test_session_123"
        }
        
        client = TestClient(app)
        
        # Send request for cash flow report
        cash_flow_request = {
            "sessionId": "test_session_123",
            "message": "What's the cash flow for this month?",
            "timestamp": "2025-10-12T10:45:00Z"
        }
        
        response = client.post("/api/chat/send", json=cash_flow_request)
        assert response.status_code == 200
        
        # Verify response contains cash flow information
        data = response.json()
        assert "response" in data
        assert "cash" in data["response"].lower() or "flow" in data["response"].lower()