"""
Integration tests for the chat user journey
"""
import pytest
from fastapi.testclient import TestClient
from src.api.main import app
from unittest.mock import patch, MagicMock
from src.services.nlp_processor import nlp_processor
from src.services.xero_integration import xero_service


@pytest.fixture
def client():
    """Test client for the API"""
    return TestClient(app)


@pytest.mark.asyncio
async def test_full_chat_journey_integration():
    """Integration test for a complete chat journey"""
    # Mock services to avoid external dependencies
    with patch.object(nlp_processor, 'process_query') as mock_process_query, \
         patch.object(xero_service, 'validate_xero_connection') as mock_validate_connection:
        
        # Setup mocks
        mock_validate_connection.return_value = True
        mock_process_query.return_value = {
            "success": True,
            "response": "Your accounts payable total $15,000 as of Oct 12, 2025",
            "execution_path": ["general_agent_executed"],
            "intermediate_steps": [],
            "error": None,
            "session_id": "test_session_123"
        }
        
        # Create a test client
        client = TestClient(app)
        
        # Step 1: Validate Xero connection
        response = client.get("/api/xero/validate-connection")
        assert response.status_code == 200
        data = response.json()
        assert data["isValid"] is True
        
        # Step 2: Send a chat message
        chat_request = {
            "sessionId": "test_session_123",
            "message": "What are my accounts payable?",
            "timestamp": "2025-10-12T10:30:00Z"
        }
        
        response = client.post("/api/chat/send", json=chat_request)
        assert response.status_code == 200
        
        # Check response structure
        data = response.json()
        assert "messageId" in data
        assert "response" in data
        assert "status" in data
        assert data["status"] == "success"
        assert "accounts payable" in data["response"].lower()


@pytest.mark.asyncio
async def test_chat_journey_with_invoice_creation():
    """Integration test for chat journey involving invoice creation"""
    with patch.object(nlp_processor, 'process_query') as mock_process_query, \
         patch.object(xero_service, 'validate_xero_connection') as mock_validate_connection:
        
        # Setup mocks
        mock_validate_connection.return_value = True
        mock_process_query.return_value = {
            "success": True,
            "response": "Invoice created successfully with ID INV-001",
            "execution_path": ["invoice_agent_executed"],
            "intermediate_steps": [],
            "error": None,
            "session_id": "test_session_123"
        }
        
        # Create a test client
        client = TestClient(app)
        
        # Validate connection first
        response = client.get("/api/xero/validate-connection")
        assert response.status_code == 200
        
        # Send invoice creation request
        chat_request = {
            "sessionId": "test_session_123",
            "message": "Create an invoice for John Doe for $100",
            "timestamp": "2025-10-12T10:35:00Z"
        }
        
        response = client.post("/api/chat/send", json=chat_request)
        assert response.status_code == 200
        
        # Check response
        data = response.json()
        assert data["status"] == "success"
        assert "invoice" in data["response"].lower()
        assert "created" in data["response"].lower()


@pytest.mark.asyncio
async def test_chat_journey_error_handling():
    """Integration test for error handling in chat journey"""
    with patch.object(nlp_processor, 'process_query') as mock_process_query, \
         patch.object(xero_service, 'validate_xero_connection') as mock_validate_connection:
        
        # Setup mocks to simulate an error
        mock_validate_connection.return_value = True
        mock_process_query.side_effect = Exception("Processing error")
        
        # Create a test client
        client = TestClient(app)
        
        # Validate connection
        response = client.get("/api/xero/validate-connection")
        assert response.status_code == 200
        
        # Send a message that will cause an error
        chat_request = {
            "sessionId": "test_session_123",
            "message": "What are my accounts payable?",
            "timestamp": "2025-10-12T10:40:00Z"
        }
        
        response = client.post("/api/chat/send", json=chat_request)
        # Should return an error status
        assert response.status_code == 500