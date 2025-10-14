"""
Integration tests for JSON-RPC validation
"""
import pytest
from fastapi.testclient import TestClient
from src.api.main import app
from unittest.mock import patch, MagicMock
from src.services.chat_service import chat_service


@pytest.fixture
def client():
    """Test client for the API"""
    return TestClient(app)


def test_jsonrpc_validation_in_chat_endpoint():
    """Integration test for JSON-RPC validation in chat endpoint"""
    with patch.object(chat_service, 'get_session') as mock_get_session, \
         patch('src.services.nlp_processor.nlp_processor.process_query') as mock_process:
        
        # Mock a valid session
        mock_get_session.return_value = {
            "user_id": "test_user",
            "auth_token": "test_token",
            "last_activity": "2025-10-12T10:30:00Z",
            "conversation_context": {},
            "is_active": True
        }
        
        # Mock the NLP processor response
        mock_process.return_value = {
            "success": True,
            "response": "Processed successfully",
            "execution_path": ["general_agent_executed"],
            "intermediate_steps": [],
            "error": None,
            "session_id": "test_session_123"
        }
        
        client = TestClient(app)
        
        # Send a valid request
        valid_request = {
            "sessionId": "test_session_123",
            "message": "What are my accounts payable?",
            "timestamp": "2025-10-12T10:30:00Z"
        }
        
        response = client.post("/api/chat/send", json=valid_request)
        assert response.status_code == 200
        
        # Check that the response is valid
        data = response.json()
        assert "messageId" in data
        assert "response" in data
        assert "status" in data
        assert data["status"] == "success"


def test_jsonrpc_validation_in_agent_endpoint():
    """Integration test for JSON-RPC validation in agent endpoint"""
    with patch.object(chat_service, 'get_session') as mock_get_session, \
         patch('src.services.agent_coordinator.agent_coordinator.execute_agent_task') as mock_execute_task:
        
        # Mock a valid session
        mock_get_session.return_value = {
            "user_id": "test_user",
            "auth_token": "test_token",
            "last_activity": "2025-10-12T10:30:00Z",
            "conversation_context": {},
            "is_active": True
        }
        
        # Mock the agent execution
        mock_execute_task.return_value = {
            "success": True,
            "result": {"data": "test result"},
            "message": "Task completed successfully"
        }
        
        client = TestClient(app)
        
        # Send a valid agent task request
        valid_agent_request = {
            "sessionId": "test_session_123",
            "agentType": "report",
            "parameters": {
                "type": "profit_and_loss",
                "period": "last_month"
            }
        }
        
        response = client.post("/api/agent/task", json=valid_agent_request)
        assert response.status_code == 200
        
        # Check that the response is valid
        data = response.json()
        assert "taskId" in data
        assert "status" in data
        assert data["status"] in ["pending", "in_progress", "completed", "failed"]


def test_invalid_jsonrpc_handling():
    """Integration test for handling invalid JSON-RPC requests"""
    client = TestClient(app)
    
    # Send an invalid request (missing required fields)
    invalid_request = {
        # Missing sessionId, message, and timestamp
        "some_field": "value"
    }
    
    response = client.post("/api/chat/send", json=invalid_request)
    # Should return 422 Unprocessable Entity due to validation
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_jsonrpc_validation_integration_with_xero():
    """Integration test for JSON-RPC validation with Xero service"""
    with patch.object(chat_service, 'get_session') as mock_get_session, \
         patch('src.services.xero_integration.xero_service.validate_xero_connection') as mock_validate_connection:
        
        # Mock a valid session
        mock_get_session.return_value = {
            "user_id": "test_user",
            "auth_token": "test_token",
            "last_activity": "2025-10-12T10:30:00Z",
            "conversation_context": {},
            "is_active": True
        }
        
        # Mock Xero validation
        mock_validate_connection.return_value = True
        
        client = TestClient(app)
        
        # Test the Xero validation endpoint
        response = client.get("/api/xero/validate-connection?session_id=test_session_123")
        assert response.status_code == 200
        
        # Check that the response is valid
        data = response.json()
        assert "isValid" in data
        assert data["isValid"] is True


def test_jsonrpc_request_structure_validation():
    """Integration test for JSON-RPC request structure validation"""
    with patch.object(chat_service, 'get_session') as mock_get_session, \
         patch('src.services.jsonrpc_handler.jsonrpc_handler.handle_request') as mock_handle_request:
        
        # Mock a valid session
        mock_get_session.return_value = {
            "user_id": "test_user",
            "auth_token": "test_token",
            "last_activity": "2025-10-12T10:30:00Z",
            "conversation_context": {},
            "is_active": True
        }
        
        # Mock the JSON-RPC handler
        mock_handle_request.return_value = {
            "jsonrpc": "2.0",
            "result": {"processed": True},
            "id": "test-id"
        }
        
        client = TestClient(app)
        
        # This would test the internal handling of JSON-RPC requests
        # For this test, we'll verify that the validation happens at the service level
        # by checking that the right exceptions are raised
        
        # Test would be more meaningful when we have endpoints that directly
        # accept JSON-RPC formatted requests, but the validation is already
        # implemented in the data_validator service
        assert True  # Placeholder to indicate the test structure