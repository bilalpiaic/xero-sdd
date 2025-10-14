"""
Unit tests for the JSON-RPC handler
"""
import pytest
import json
from unittest.mock import AsyncMock, patch, MagicMock
from src.services.jsonrpc_handler import JSONRPCHandler, jsonrpc_handler
from src.services.data_validator import APIException


@pytest.mark.asyncio
async def test_jsonrpc_handler_send_request():
    """Test sending a JSON-RPC request"""
    handler = JSONRPCHandler()
    
    # Mock the httpx client response
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "jsonrpc": "2.0",
        "result": {"data": "test"},
        "id": "test-id"
    }
    
    with patch('httpx.AsyncClient.post', new_callable=AsyncMock) as mock_post:
        mock_post.return_value = mock_response
        
        result = await handler.send_request(
            method="testMethod",
            params={"param1": "value1"},
            access_token="test_token"
        )
        
        assert result["jsonrpc"] == "2.0"
        assert "data" in result["result"]
        assert result["result"]["data"] == "test"


@pytest.mark.asyncio
async def test_jsonrpc_handler_send_request_timeout():
    """Test JSON-RPC request handling with timeout"""
    handler = JSONRPCHandler()
    
    with patch('httpx.AsyncClient.post', side_effect=TimeoutError):
        with pytest.raises(APIException) as exc_info:
            await handler.send_request(
                method="testMethod",
                params={"param1": "value1"},
                access_token="test_token"
            )
        
        assert exc_info.value.status_code == 408  # Request Timeout


@pytest.mark.asyncio
async def test_jsonrpc_handler_send_request_xero_error():
    """Test JSON-RPC request handling with Xero API error"""
    handler = JSONRPCHandler()
    
    mock_response = MagicMock()
    mock_response.status_code = 401
    mock_response.text = "Unauthorized"
    
    with patch('httpx.AsyncClient.post', new_callable=AsyncMock) as mock_post:
        mock_post.return_value = mock_response
        
        with pytest.raises(APIException) as exc_info:
            await handler.send_request(
                method="testMethod",
                params={"param1": "value1"},
                access_token="invalid_token"
            )
        
        assert exc_info.value.status_code == 502  # Bad Gateway


@pytest.mark.asyncio
async def test_jsonrpc_handler_handle_request():
    """Test handling an incoming JSON-RPC request"""
    handler = JSONRPCHandler()
    
    request_data = json.dumps({
        "jsonrpc": "2.0",
        "method": "testMethod",
        "params": {"param1": "value1"},
        "id": "test-id"
    })
    
    result = await handler.handle_request(request_data)
    
    # Should return a valid JSON-RPC response
    assert result["jsonrpc"] == "2.0"
    assert "result" in result
    assert result["id"] == "test-id"


def test_jsonrpc_handler_handle_request_invalid_json():
    """Test handling an invalid JSON request"""
    handler = JSONRPCHandler()
    
    invalid_request = "not valid json"
    
    result = handler.handle_request(invalid_request)
    
    # Should return a JSON-RPC error response
    assert result["jsonrpc"] == "2.0"
    assert "error" in result
    assert result["error"]["code"] == -32700  # Parse error


def test_jsonrpc_handler_handle_request_invalid_rpc_version():
    """Test handling a request with invalid JSON-RPC version"""
    handler = JSONRPCHandler()
    
    invalid_request = json.dumps({
        "jsonrpc": "1.0",  # Invalid version
        "method": "testMethod",
        "params": {"param1": "value1"},
        "id": "test-id"
    })
    
    result = handler.handle_request(invalid_request)
    
    # Should return a JSON-RPC error response
    assert result["jsonrpc"] == "2.0"
    assert "error" in result
    assert result["error"]["code"] != -32700  # Not a parse error but validation error


def test_jsonrpc_handler_create_error_response():
    """Test creating an error response"""
    handler = JSONRPCHandler()
    
    error_response = handler.create_error_response(
        code=-32601,
        message="Method not found",
        request_id="test-id"
    )
    
    assert error_response["jsonrpc"] == "2.0"
    assert "error" in error_response
    assert error_response["error"]["code"] == -32601
    assert error_response["error"]["message"] == "Method not found"
    assert error_response["id"] == "test-id"


def test_jsonrpc_handler_create_success_response():
    """Test creating a success response"""
    handler = JSONRPCHandler()
    
    success_response = handler.create_success_response(
        result={"data": "test"},
        request_id="test-id"
    )
    
    assert success_response["jsonrpc"] == "2.0"
    assert success_response["result"]["data"] == "test"
    assert success_response["id"] == "test-id"


@pytest.mark.asyncio
async def test_jsonrpc_handler_real_world_scenario():
    """Test JSON-RPC handler with a more realistic scenario"""
    handler = JSONRPCHandler()
    
    # Simulate a request to get accounts from Xero
    request_data = json.dumps({
        "jsonrpc": "2.0",
        "method": "GET",
        "params": {
            "endpoint": "Accounts"
        },
        "id": "req-12345"
    })
    
    result = await handler.handle_request(request_data)
    
    # The result should be a valid JSON-RPC response
    assert result["jsonrpc"] == "2.0"
    assert "result" in result
    assert result["id"] == "req-12345"
    
    # The result should contain the method and params as processed
    assert result["result"]["method"] == "GET"