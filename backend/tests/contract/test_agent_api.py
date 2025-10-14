"""
Contract tests for the agent task API endpoint
"""
import pytest
from fastapi.testclient import TestClient
from src.api.main import app
from unittest.mock import patch, MagicMock


@pytest.fixture
def client():
    """Test client for the API"""
    return TestClient(app)


def test_agent_task_endpoint_contract(client):
    """Test the contract for the agent task endpoint"""
    # Test invalid request (missing required fields)
    response = client.post("/api/agent/task", json={})
    assert response.status_code == 422  # Unprocessable Entity for missing required fields
    
    # Test valid request structure (should be successful once implemented)
    valid_request = {
        "sessionId": "test_session_123",
        "agentType": "report",
        "parameters": {
            "reportType": "profit-and-loss",
            "period": "last-month"
        }
    }
    
    # Mock the agent coordinator functionality
    with patch('src.services.chat_service.chat_service.get_session') as mock_get_session, \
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
            "response": "Report generated successfully",
            "execution_path": ["report_agent_executed"],
            "intermediate_steps": [],
            "error": None,
            "session_id": "test_session_123"
        }
        
        response = client.post("/api/agent/task", json=valid_request)
        
        # Check that response has the expected structure
        assert response.status_code == 200
        
        response_data = response.json()
        assert "taskId" in response_data
        assert "status" in response_data
        assert response_data["status"] in ["pending", "in_progress", "completed", "failed"]