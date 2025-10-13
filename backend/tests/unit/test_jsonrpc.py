import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from backend.src.services.jsonrpc_server import process_xero_request, simulate_xero_api_call
from backend.src.services.jsonrpc_validator import JSONRPC2Validator


@pytest.mark.asyncio
async def test_process_xero_request_success():
    """
    Unit test for successful processing of a Xero request via JSON-RPC
    """
    # Test data
    method = "getInvoices"
    params = {"status": "AUTHORISED"}
    access_token = "test_access_token"
    
    # Call the function
    result = await process_xero_request(method, params, access_token)
    
    # Verify the result is a Success response
    assert hasattr(result, 'result')  # Success objects have a result attribute
    assert result.result is not None
    # Check that the result contains expected fields
    assert "method" in result.result
    assert "params" in result.result
    assert result.result["method"] == method
    assert result.result["params"] == params


@pytest.mark.asyncio
async def test_process_xero_request_error():
    """
    Unit test for handling errors in Xero request processing
    """
    # Test with error in the simulated API call
    with patch('backend.src.services.jsonrpc_server.simulate_xero_api_call') as mock_call:
        # Make the mock raise an exception
        mock_call.side_effect = Exception("API Error")
        
        # Call the function
        result = await process_xero_request("testMethod", {}, "test_token")
        
        # Verify the result is an Error response
        assert hasattr(result, 'message')  # Error objects have a message attribute
        assert result.code == -32603  # Internal error code


@pytest.mark.asyncio
async def test_health_check():
    """
    Unit test for the health check method
    """
    from backend.src.services.jsonrpc_server import health_check
    
    # Call the function
    result = await health_check()
    
    # Verify the result is a Success response
    assert hasattr(result, 'result')  # Success objects have a result attribute
    assert result.result is not None
    assert "status" in result.result
    assert result.result["status"] == "healthy"


@pytest.mark.asyncio
async def test_get_request_status_found():
    """
    Unit test for getting the status of a pending request
    """
    from backend.src.services.jsonrpc_server import get_request_status, pending_requests
    
    # Add a test request to the pending requests
    test_request_id = "test_request_123"
    test_request_data = {
        "method": "testMethod",
        "params": {"param": "value"},
        "access_token": "test_token",
        "status": "processing"
    }
    pending_requests[test_request_id] = test_request_data
    
    try:
        # Call the function
        result = await get_request_status(test_request_id)
        
        # Verify the result is a Success response
        assert hasattr(result, 'result')  # Success objects have a result attribute
        assert result.result is not None
        assert result.result == test_request_data
    finally:
        # Clean up
        if test_request_id in pending_requests:
            del pending_requests[test_request_id]


@pytest.mark.asyncio
async def test_get_request_status_not_found():
    """
    Unit test for getting the status of a non-existent request
    """
    from backend.src.services.jsonrpc_server import get_request_status
    
    # Call the function with a non-existent request ID
    result = await get_request_status("non_existent_request")
    
    # Verify the result is an Error response
    assert hasattr(result, 'message')  # Error objects have a message attribute
    assert result.code == -32000  # Application specific error code


def test_jsonrpc_validator_validate_request_format():
    """
    Unit test for JSON-RPC request format validation
    """
    # Valid request
    valid_request = {
        "jsonrpc": "2.0",
        "method": "test_method",
        "params": {"test": "value"},
        "id": 1
    }
    
    assert JSONRPC2Validator.validate_request_format(valid_request) == True
    
    # Invalid version
    invalid_request = {
        "jsonrpc": "1.0",
        "method": "test_method",
        "params": {"test": "value"},
        "id": 1
    }
    
    assert JSONRPC2Validator.validate_request_format(invalid_request) == False
    
    # Missing method
    missing_method_request = {
        "jsonrpc": "2.0",
        "params": {"test": "value"},
        "id": 1
    }
    
    assert JSONRPC2Validator.validate_request_format(missing_method_request) == False


def test_jsonrpc_validator_validate_method_name():
    """
    Unit test for JSON-RPC method name validation
    """
    # Valid method name
    assert JSONRPC2Validator.validate_method_name("valid_method") == True
    
    # Invalid method name (system method)
    assert JSONRPC2Validator.validate_method_name("rpc.disallowed") == False
    
    # Empty method name
    assert JSONRPC2Validator.validate_method_name("") == False


def test_jsonrpc_validator_validate_id_type():
    """
    Unit test for JSON-RPC ID type validation
    """
    # Valid ID types
    assert JSONRPC2Validator.validate_id_type(123) == True      # integer
    assert JSONRPC2Validator.validate_id_type(45.67) == True   # float
    assert JSONRPC2Validator.validate_id_type("string_id") == True  # string
    assert JSONRPC2Validator.validate_id_type(None) == True     # null
    
    # Invalid ID types
    assert JSONRPC2Validator.validate_id_type([]) == False      # array
    assert JSONRPC2Validator.validate_id_type({}) == False      # object


@pytest.mark.asyncio
async def test_simulate_xero_api_call():
    """
    Unit test for the simulate_xero_api_call function
    """
    # Test data
    method = "getInvoices"
    params = {"status": "AUTHORISED"}
    access_token = "test_access_token"
    
    # Call the function
    result = await simulate_xero_api_call(method, params, access_token)
    
    # Verify the result
    assert isinstance(result, dict)
    assert result["method"] == method
    assert result["params"] == params
    assert "result" in result
    assert "timestamp" in result


if __name__ == "__main__":
    pytest.main([__file__])