"""
Unit tests for malformed JSON-RPC request handling
"""
import pytest
from src.services.data_validator import DataValidator, APIException
from fastapi import status


def test_malformed_jsonrpc_missing_jsonrpc_field():
    """Test handling of JSON-RPC request missing the jsonrpc field"""
    validator = DataValidator()
    
    malformed_request = {
        # Missing "jsonrpc" field
        "method": "testMethod",
        "params": {"param1": "value1"},
        "id": "test-id"
    }
    
    with pytest.raises(APIException) as exc_info:
        validator.validate_jsonrpc_request(malformed_request)
    
    assert exc_info.value.status_code == status.HTTP_400_BAD_REQUEST
    assert "MISSING_REQUIRED_FIELD" in exc_info.value.detail or "jsonrpc" in exc_info.value.detail


def test_malformed_jsonrpc_invalid_version():
    """Test handling of JSON-RPC request with invalid version"""
    validator = DataValidator()
    
    malformed_request = {
        "jsonrpc": "1.0",  # Invalid version (should be "2.0")
        "method": "testMethod",
        "params": {"param1": "value1"},
        "id": "test-id"
    }
    
    with pytest.raises(APIException) as exc_info:
        validator.validate_jsonrpc_request(malformed_request)
    
    assert exc_info.value.status_code == status.HTTP_400_BAD_REQUEST


def test_malformed_jsonrpc_missing_method():
    """Test handling of JSON-RPC request missing the method field"""
    validator = DataValidator()
    
    malformed_request = {
        "jsonrpc": "2.0",
        # Missing "method" field
        "params": {"param1": "value1"},
        "id": "test-id"
    }
    
    with pytest.raises(APIException) as exc_info:
        validator.validate_jsonrpc_request(malformed_request)
    
    assert exc_info.value.status_code == status.HTTP_400_BAD_REQUEST


def test_malformed_jsonrpc_empty_method():
    """Test handling of JSON-RPC request with empty method field"""
    validator = DataValidator()
    
    malformed_request = {
        "jsonrpc": "2.0",
        "method": "",  # Empty method
        "params": {"param1": "value1"},
        "id": "test-id"
    }
    
    with pytest.raises(APIException) as exc_info:
        validator.validate_jsonrpc_request(malformed_request)
    
    assert exc_info.value.status_code == status.HTTP_400_BAD_REQUEST


def test_malformed_jsonrpc_invalid_params_type():
    """Test handling of JSON-RPC request with invalid params type"""
    validator = DataValidator()
    
    malformed_request = {
        "jsonrpc": "2.0",
        "method": "testMethod",
        "params": "invalid_params_type",  # Should be object or array
        "id": "test-id"
    }
    
    with pytest.raises(APIException) as exc_info:
        validator.validate_jsonrpc_request(malformed_request)
    
    assert exc_info.value.status_code == status.HTTP_400_BAD_REQUEST


def test_malformed_jsonrpc_response_missing_id():
    """Test handling of JSON-RPC response missing id field"""
    validator = DataValidator()
    
    malformed_response = {
        "jsonrpc": "2.0",
        "result": {"data": "test result"}
        # Missing "id" field
    }
    
    with pytest.raises(APIException) as exc_info:
        validator.validate_jsonrpc_response(malformed_response)
    
    assert exc_info.value.status_code == status.HTTP_502_BAD_GATEWAY


def test_malformed_jsonrpc_response_missing_both_result_and_error():
    """Test handling of JSON-RPC response missing both result and error"""
    validator = DataValidator()
    
    malformed_response = {
        "jsonrpc": "2.0",
        "id": "test-id"
        # Missing both "result" and "error"
    }
    
    with pytest.raises(APIException) as exc_info:
        validator.validate_jsonrpc_response(malformed_response)
    
    assert exc_info.value.status_code == status.HTTP_502_BAD_GATEWAY


def test_malformed_jsonrpc_response_with_both_result_and_error():
    """Test handling of JSON-RPC response with both result and error"""
    validator = DataValidator()
    
    malformed_response = {
        "jsonrpc": "2.0",
        "result": {"data": "test result"},
        "error": {"code": -32601, "message": "Method not found"},
        "id": "test-id"
    }
    
    with pytest.raises(APIException) as exc_info:
        validator.validate_jsonrpc_response(malformed_response)
    
    assert exc_info.value.status_code == status.HTTP_502_BAD_GATEWAY


def test_malformed_jsonrpc_response_invalid_error_structure():
    """Test handling of JSON-RPC response with invalid error structure"""
    validator = DataValidator()
    
    malformed_response = {
        "jsonrpc": "2.0",
        "error": {
            # Invalid error structure - missing required fields
        },
        "id": "test-id"
    }
    
    with pytest.raises(APIException) as exc_info:
        validator.validate_jsonrpc_response(malformed_response)
    
    assert exc_info.value.status_code == status.HTTP_502_BAD_GATEWAY


def test_malformed_jsonrpc_response_error_missing_code():
    """Test handling of JSON-RPC response with error missing code"""
    validator = DataValidator()
    
    malformed_response = {
        "jsonrpc": "2.0",
        "error": {
            "message": "Method not found"
            # Missing "code"
        },
        "id": "test-id"
    }
    
    with pytest.raises(APIException) as exc_info:
        validator.validate_jsonrpc_response(malformed_response)
    
    assert exc_info.value.status_code == status.HTTP_502_BAD_GATEWAY


def test_malformed_jsonrpc_response_error_missing_message():
    """Test handling of JSON-RPC response with error missing message"""
    validator = DataValidator()
    
    malformed_response = {
        "jsonrpc": "2.0",
        "error": {
            "code": -32601
            # Missing "message"
        },
        "id": "test-id"
    }
    
    with pytest.raises(APIException) as exc_info:
        validator.validate_jsonrpc_response(malformed_response)
    
    assert exc_info.value.status_code == status.HTTP_502_BAD_GATEWAY


def test_malformed_jsonrpc_string_instead_of_object():
    """Test handling of JSON-RPC request that's a string instead of object"""
    validator = DataValidator()
    
    # This would be handled at the JSON parsing level, but we can simulate the issue
    # by creating a request that doesn't conform to the expected structure
    malformed_request = "this is not a valid JSON-RPC object"
    
    # Since our validator expects a dictionary, this would cause a TypeError in real scenario
    # For this test, we'll ensure that the validation handles non-dict inputs
    with pytest.raises((TypeError, AttributeError)):
        # The validation function expects a dict, so passing a string should cause an error
        validator.validate_jsonrpc_request(malformed_request)