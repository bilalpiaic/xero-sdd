import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from backend.src.api.main import app  # Adjust import based on your main app structure


@pytest.fixture
def client():
    return TestClient(app)


def test_multi_agent_task_creation_contract(client):
    """
    Contract test for creating a multi-agent task
    Tests the API contract for multi-agent task creation without testing internal implementation
    """
    # Test request structure for creating a multi-agent task
    test_request = {
        "session_id": "test-session-123",
        "agent_type": "invoice",
        "task_parameters": {
            "action": "create",
            "customer_name": "Test Customer",
            "line_items": [
                {
                    "description": "Web development services",
                    "quantity": 10,
                    "unit_amount": 100.00
                }
            ],
            "due_date": "2023-12-31"
        },
        "timestamp": "2023-10-12T10:00:00Z"
    }
    
    # Mock the necessary services to isolate the contract test
    with patch('backend.src.services.multi_agent_coordinator.process_agent_task') as mock_agent_task:
        mock_response = {
            "task_id": "task-123",
            "status": "created",
            "message": "Multi-agent task created successfully"
        }
        mock_agent_task.return_value = mock_response
        
        response = client.post("/api/agent/task", json=test_request)
        
        # Assert the response structure and status code
        assert response.status_code == 200
        
        # Parse the response data
        data = response.json()
        
        # Check that the response has the expected fields
        assert "taskId" in data
        assert "status" in data
        assert "message" in data
        assert "timestamp" in data
        
        # Check the data types of response fields
        assert isinstance(data["taskId"], str)
        assert isinstance(data["status"], str)
        assert isinstance(data["message"], str)
        assert isinstance(data["timestamp"], str)  # ISO format string
        
        # Check specific values
        assert data["taskId"] == "task-123"
        assert data["status"] == "created"


def test_multi_agent_task_status_check_contract(client):
    """
    Contract test for checking multi-agent task status
    Tests the API contract for multi-agent task status checking
    """
    # Test request structure for checking task status
    task_id = "task-123"
    
    # Mock the necessary services to isolate the contract test
    with patch('backend.src.services.multi_agent_coordinator.get_task_status') as mock_task_status:
        mock_response = {
            "task_id": "task-123",
            "status": "in_progress",
            "progress": 75,
            "message": "Task is 75% complete"
        }
        mock_task_status.return_value = mock_response
        
        response = client.get(f"/api/agent/task/{task_id}")
        
        # Assert the response structure and status code
        assert response.status_code == 200
        
        # Parse the response data
        data = response.json()
        
        # Check that the response has the expected fields
        assert "taskId" in data
        assert "status" in data
        assert "progress" in data
        assert "message" in data
        assert "timestamp" in data
        
        # Check the data types of response fields
        assert isinstance(data["taskId"], str)
        assert isinstance(data["status"], str)
        assert isinstance(data["progress"], int)
        assert isinstance(data["message"], str)
        assert isinstance(data["timestamp"], str)  # ISO format string
        
        # Check specific values
        assert data["taskId"] == "task-123"
        assert data["status"] == "in_progress"
        assert data["progress"] == 75


def test_multi_agent_task_missing_session_id():
    """
    Contract test for multi-agent task creation - test handling of missing session_id
    """
    test_request = {
        "agent_type": "invoice",
        "task_parameters": {
            "action": "create",
            "customer_name": "Test Customer"
        },
        "timestamp": "2023-10-12T10:00:00Z"
    }
    
    response = client.post("/api/agent/task", json=test_request)
    
    # Should return an error for missing required field
    assert response.status_code in [400, 422]  # 400 Bad Request or 422 Validation Error


def test_multi_agent_task_missing_agent_type():
    """
    Contract test for multi-agent task creation - test handling of missing agent_type
    """
    test_request = {
        "session_id": "test-session-123",
        "task_parameters": {
            "action": "create",
            "customer_name": "Test Customer"
        },
        "timestamp": "2023-10-12T10:00:00Z"
    }
    
    response = client.post("/api/agent/task", json=test_request)
    
    # Should return an error for missing required field
    assert response.status_code in [400, 422]  # 400 Bad Request or 422 Validation Error


def test_multi_agent_task_invalid_agent_type():
    """
    Contract test for multi-agent task creation - test handling of invalid agent_type
    """
    test_request = {
        "session_id": "test-session-123",
        "agent_type": "invalid_agent_type",
        "task_parameters": {
            "action": "create",
            "customer_name": "Test Customer"
        },
        "timestamp": "2023-10-12T10:00:00Z"
    }
    
    response = client.post("/api/agent/task", json=test_request)
    
    # Should return an error for invalid agent type
    assert response.status_code in [400, 422]  # 400 Bad Request or 422 Validation Error


def test_multi_agent_task_empty_parameters():
    """
    Contract test for multi-agent task creation - test handling of empty task_parameters
    """
    test_request = {
        "session_id": "test-session-123",
        "agent_type": "invoice",
        "task_parameters": {},
        "timestamp": "2023-10-12T10:00:00Z"
    }
    
    response = client.post("/api/agent/task", json=test_request)
    
    # Should return an error for empty parameters
    assert response.status_code in [400, 422]  # 400 Bad Request or 422 Validation Error


if __name__ == "__main__":
    pytest.main([__file__])