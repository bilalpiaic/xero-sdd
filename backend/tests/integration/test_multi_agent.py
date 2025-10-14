"""
Integration tests for multi-agent task completion
"""
import pytest
from fastapi.testclient import TestClient
from src.api.main import app
from unittest.mock import patch, MagicMock, AsyncMock
from src.services.chat_service import chat_service


@pytest.fixture
def client():
    """Test client for the API"""
    return TestClient(app)


@pytest.mark.asyncio
async def test_multi_agent_task_completion_integration():
    """Integration test for multi-agent task completion using complex financial operations"""
    with patch.object(chat_service, 'get_session') as mock_get_session, \
         patch('src.services.nlp_processor.nlp_processor.process_query') as mock_process_query:
        
        # Mock a valid session
        mock_get_session.return_value = {
            "user_id": "test_user",
            "auth_token": "test_token",
            "last_activity": "2025-10-12T10:30:00Z",
            "conversation_context": {},
            "is_active": True
        }
        
        # Mock the NLP processor to return different responses based on the query
        def mock_process_side_effect(user_query, session_id, user_id, xero_access_token):
            if "monthly financial report" in user_query.lower():
                return {
                    "success": True,
                    "response": "Monthly financial report generated successfully",
                    "execution_path": ["report_agent_executed"],
                    "intermediate_steps": [
                        {"agent": "report_agent", "action": "fetched_data", "result": "financial_data"},
                        {"agent": "report_agent", "action": "generated_report", "result": "formatted_report"}
                    ],
                    "error": None,
                    "session_id": session_id
                }
            else:
                return {
                    "success": True,
                    "response": "Task processed successfully",
                    "execution_path": ["general_agent_executed"],
                    "intermediate_steps": [],
                    "error": None,
                    "session_id": session_id
                }
        
        mock_process_query.side_effect = mock_process_side_effect
        
        # Create a test client
        client = TestClient(app)
        
        # Send a request that should trigger multi-agent processing
        agent_task_request = {
            "sessionId": "test_session_123",
            "agentType": "report",
            "parameters": {
                "task": "Generate the monthly profit and loss statement"
            }
        }
        
        response = client.post("/api/agent/task", json=agent_task_request)
        assert response.status_code == 200
        
        # Check response structure
        data = response.json()
        assert "taskId" in data
        assert "status" in data
        assert data["status"] in ["pending", "in_progress", "completed", "failed"]
        
        # If there's a result, it should be present
        if "result" in data:
            assert isinstance(data["result"], dict)


@pytest.mark.asyncio
async def test_agent_coordination_integration():
    """Integration test for coordination between multiple specialized agents"""
    with patch.object(chat_service, 'get_session') as mock_get_session, \
         patch('src.services.xero_integration.xero_service.get_invoices') as mock_get_invoices, \
         patch('src.services.xero_integration.xero_service.get_accounts') as mock_get_accounts:
        
        # Mock a valid session
        mock_get_session.return_value = {
            "user_id": "test_user",
            "auth_token": "test_token",
            "last_activity": "2025-10-12T10:30:00Z",
            "conversation_context": {},
            "is_active": True
        }
        
        # Mock Xero API responses
        mock_get_invoices.return_value = {"Invoices": [{"InvoiceID": "inv-001", "Amount": 1000}]}
        mock_get_accounts.return_value = {"Accounts": [{"AccountID": "acc-001", "Name": "Bank Account"}]}
        
        # Create a test client
        client = TestClient(app)
        
        # Test a complex query that would require multiple agents
        complex_query = {
            "sessionId": "test_session_123",
            "message": "What are my total outstanding invoices and account balances?",
            "timestamp": "2025-10-12T10:35:00Z"
        }
        
        response = client.post("/api/chat/send", json=complex_query)
        assert response.status_code == 200
        
        # Verify response
        data = response.json()
        assert "response" in data
        assert "status" in data
        assert data["status"] == "success"


@pytest.mark.asyncio
async def test_specialized_agent_integration():
    """Integration test for specialized agent functionality"""
    # Test that different agent types handle their specific tasks
    with patch.object(chat_service, 'get_session') as mock_get_session, \
         patch('src.services.nlp_processor.nlp_processor.process_query') as mock_process_query:
        
        # Mock a valid session
        mock_get_session.return_value = {
            "user_id": "test_user",
            "auth_token": "test_token",
            "last_activity": "2025-10-12T10:30:00Z",
            "conversation_context": {},
            "is_active": True
        }
        
        # Mock response indicating report agent was used
        mock_process_query.return_value = {
            "success": True,
            "response": "Report generated successfully",
            "execution_path": ["report_agent_executed"],
            "intermediate_steps": [{"agent": "report_agent", "action": "processed", "result": "report_data"}],
            "error": None,
            "session_id": "test_session_123"
        }
        
        client = TestClient(app)
        
        # This request should trigger the report agent
        report_request = {
            "sessionId": "test_session_123",
            "message": "Generate a profit and loss statement for last quarter",
            "timestamp": "2025-10-12T10:40:00Z"
        }
        
        response = client.post("/api/chat/send", json=report_request)
        assert response.status_code == 200
        
        data = response.json()
        assert "report" in data["response"].lower()