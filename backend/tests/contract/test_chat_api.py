"""
Contract tests for the chat API endpoints
"""
import pytest
from fastapi.testclient import TestClient
from src.api.main import app
from unittest.mock import patch, MagicMock


@pytest.fixture
def client():
    """Test client for the API"""
    return TestClient(app)


def test_chat_send_endpoint_contract(client):
    """Test the contract for the chat send endpoint"""
    # Test invalid request (missing required fields)
    response = client.post("/api/chat/send", json={})
    assert response.status_code == 422  # Unprocessable Entity for missing required fields
    
    # Test valid request structure
    valid_request = {
        "sessionId": "test_session_123",
        "message": "What are my accounts payable?",
        "timestamp": "2025-10-12T10:30:00Z"
    }
    
    with patch('src.services.nlp_processor.nlp_processor.process_query') as mock_process:
        mock_response = {
            "success": True,
            "response": "Your accounts payable total $15,000 as of Oct 12, 2025",
            "execution_path": ["general_agent_executed"],
            "intermediate_steps": [],
            "error": None,
            "session_id": "test_session_123"
        }
        mock_process.return_value = mock_response
        
        response = client.post("/api/chat/send", json=valid_request)
        
        # Check that response has the expected structure
        assert response.status_code == 200
        
        response_data = response.json()
        assert "messageId" in response_data
        assert "response" in response_data
        assert "status" in response_data
        assert "timestamp" in response_data
        
        assert response_data["status"] == "success"
        assert "accounts payable" in response_data["response"].lower()


def test_chat_send_endpoint_contract_invalid_session(client):
    """Test the chat send endpoint with an invalid session"""
    invalid_request = {
        "sessionId": "",  # Invalid: empty session ID
        "message": "What are my accounts payable?",
        "timestamp": "2025-10-12T10:30:00Z"
    }
    
    response = client.post("/api/chat/send", json=invalid_request)
    assert response.status_code == 422  # Should fail validation


def test_chat_send_endpoint_contract_missing_message(client):
    """Test the chat send endpoint with missing message"""
    invalid_request = {
        "sessionId": "test_session_123",
        "message": "",  # Invalid: empty message
        "timestamp": "2025-10-12T10:30:00Z"
    }
    
    response = client.post("/api/chat/send", json=invalid_request)
    assert response.status_code == 422  # Should fail validation