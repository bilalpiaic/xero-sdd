import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from backend.src.api.main import app  # Adjust import based on your main app structure
from backend.src.models.data_models import ChatMessage, UserSession
from backend.src.services.jsonrpc_server import jsonrpc_handler


@pytest.fixture
def client():
    return TestClient(app)


def test_chat_endpoint_contract(client):
    """
    Contract test for chat endpoint - tests the API contract without testing internal implementation
    """
    # Test request structure
    test_request = {
        "session_id": "test-session-123",
        "message": "What are my accounts payable?",
        "timestamp": "2023-10-12T10:00:00Z"
    }
    
    # Mock the necessary services to isolate the contract test
    with patch('backend.src.services.jsonrpc_server.process_xero_request') as mock_jsonrpc:
        mock_response = {
            "jsonrpc": "2.0",
            "result": "Your accounts payable total $15,000 as of Oct 12, 2023",
            "id": "req-123"
        }
        mock_jsonrpc.return_value = mock_response
        
        response = client.post("/api/chat/send", json=test_request)
        
        # Assert the response structure and status code
        assert response.status_code == 200
        
        # Parse the response data
        data = response.json()
        
        # Check that the response has the expected fields
        assert "messageId" in data
        assert "response" in data
        assert "status" in data
        assert "timestamp" in data
        
        # Check the data types of response fields
        assert isinstance(data["messageId"], str)
        assert isinstance(data["response"], str)
        assert data["status"] in ["success", "error"]
        assert isinstance(data["timestamp"], str)  # ISO format string
        
        # Check that response contains accounting information as expected
        assert "accounts payable" in data["response"].lower()


def test_chat_endpoint_missing_session_id():
    """
    Contract test for chat endpoint - test handling of missing session_id
    """
    test_request = {
        "message": "What are my accounts payable?",
        "timestamp": "2023-10-12T10:00:00Z"
    }
    
    response = client.post("/api/chat/send", json=test_request)
    
    # Should return an error for missing required field
    assert response.status_code in [400, 422]  # 400 Bad Request or 422 Validation Error


def test_chat_endpoint_missing_message():
    """
    Contract test for chat endpoint - test handling of missing message
    """
    test_request = {
        "session_id": "test-session-123",
        "timestamp": "2023-10-12T10:00:00Z"
    }
    
    response = client.post("/api/chat/send", json=test_request)
    
    # Should return an error for missing required field
    assert response.status_code in [400, 422]  # 400 Bad Request or 422 Validation Error


def test_chat_endpoint_invalid_timestamp_format():
    """
    Contract test for chat endpoint - test handling of invalid timestamp format
    """
    test_request = {
        "session_id": "test-session-123",
        "message": "What are my accounts payable?",
        "timestamp": "invalid-timestamp-format"
    }
    
    response = client.post("/api/chat/send", json=test_request)
    
    # Should return an error for invalid timestamp format
    assert response.status_code in [400, 422]  # 400 Bad Request or 422 Validation Error


def test_chat_endpoint_empty_message():
    """
    Contract test for chat endpoint - test handling of empty message
    """
    test_request = {
        "session_id": "test-session-123",
        "message": "",
        "timestamp": "2023-10-12T10:00:00Z"
    }
    
    response = client.post("/api/chat/send", json=test_request)
    
    # Should return an error for empty message
    assert response.status_code in [400, 422]  # 400 Bad Request or 422 Validation Error


if __name__ == "__main__":
    pytest.main([__file__])