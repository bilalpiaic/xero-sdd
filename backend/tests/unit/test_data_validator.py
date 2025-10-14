"""
Unit tests for data validation schemas
"""
import pytest
from src.services.data_validator import DataValidator, APIException
from fastapi import status


def test_jsonrpc_request_validation_success():
    """Unit test for successful JSON-RPC request validation"""
    validator = DataValidator()
    
    valid_request = {
        "jsonrpc": "2.0",
        "method": "testMethod",
        "params": {"param1": "value1"},
        "id": "test-id"
    }
    
    result = validator.validate_jsonrpc_request(valid_request)
    assert result is True


def test_jsonrpc_request_validation_missing_jsonrpc():
    """Unit test for JSON-RPC request validation with missing jsonrpc version"""
    validator = DataValidator()
    
    invalid_request = {
        # Missing "jsonrpc": "2.0"
        "method": "testMethod",
        "params": {"param1": "value1"},
        "id": "test-id"
    }
    
    with pytest.raises(APIException) as exc_info:
        validator.validate_jsonrpc_request(invalid_request)
    
    assert exc_info.value.status_code == status.HTTP_400_BAD_REQUEST
    assert "MISSING_REQUIRED_FIELD" in exc_info.value.detail or "jsonrpc" in exc_info.value.detail


def test_jsonrpc_request_validation_invalid_jsonrpc_version():
    """Unit test for JSON-RPC request validation with invalid jsonrpc version"""
    validator = DataValidator()
    
    invalid_request = {
        "jsonrpc": "1.0",  # Invalid version
        "method": "testMethod",
        "params": {"param1": "value1"},
        "id": "test-id"
    }
    
    with pytest.raises(APIException) as exc_info:
        validator.validate_jsonrpc_request(invalid_request)
    
    assert exc_info.value.status_code == status.HTTP_400_BAD_REQUEST


def test_jsonrpc_request_validation_missing_method():
    """Unit test for JSON-RPC request validation with missing method"""
    validator = DataValidator()
    
    invalid_request = {
        "jsonrpc": "2.0",
        # Missing "method"
        "params": {"param1": "value1"},
        "id": "test-id"
    }
    
    with pytest.raises(APIException) as exc_info:
        validator.validate_jsonrpc_request(invalid_request)
    
    assert exc_info.value.status_code == status.HTTP_400_BAD_REQUEST


def test_jsonrpc_response_validation_success():
    """Unit test for successful JSON-RPC response validation"""
    validator = DataValidator()
    
    valid_response = {
        "jsonrpc": "2.0",
        "result": {"data": "test result"},
        "id": "test-id"
    }
    
    result = validator.validate_jsonrpc_response(valid_response)
    assert result is True


def test_jsonrpc_response_validation_with_error():
    """Unit test for JSON-RPC response validation with error"""
    validator = DataValidator()
    
    valid_error_response = {
        "jsonrpc": "2.0",
        "error": {
            "code": -32601,
            "message": "Method not found"
        },
        "id": "test-id"
    }
    
    result = validator.validate_jsonrpc_response(valid_error_response)
    assert result is True


def test_jsonrpc_response_validation_missing_both_result_and_error():
    """Unit test for JSON-RPC response validation missing both result and error"""
    validator = DataValidator()
    
    invalid_response = {
        "jsonrpc": "2.0",
        # Missing both "result" and "error"
        "id": "test-id"
    }
    
    with pytest.raises(APIException) as exc_info:
        validator.validate_jsonrpc_response(invalid_response)
    
    assert exc_info.value.status_code == status.HTTP_502_BAD_GATEWAY


def test_jsonrpc_response_validation_with_both_result_and_error():
    """Unit test for JSON-RPC response validation with both result and error"""
    validator = DataValidator()
    
    invalid_response = {
        "jsonrpc": "2.0",
        "result": {"data": "test"},
        "error": {"code": -32601, "message": "Method not found"},
        "id": "test-id"
    }
    
    with pytest.raises(APIException) as exc_info:
        validator.validate_jsonrpc_response(invalid_response)
    
    assert exc_info.value.status_code == status.HTTP_502_BAD_GATEWAY


def test_jsonrpc_response_validation_invalid_error_structure():
    """Unit test for JSON-RPC response validation with invalid error structure"""
    validator = DataValidator()
    
    invalid_response = {
        "jsonrpc": "2.0",
        "error": {
            # Missing "code" or "message"
            "data": "invalid error structure"
        },
        "id": "test-id"
    }
    
    with pytest.raises(APIException) as exc_info:
        validator.validate_jsonrpc_response(invalid_response)
    
    assert exc_info.value.status_code == status.HTTP_502_BAD_GATEWAY


def test_jsonrpc_response_validation_missing_id():
    """Unit test for JSON-RPC response validation missing id"""
    validator = DataValidator()
    
    invalid_response = {
        "jsonrpc": "2.0",
        "result": {"data": "test result"}
        # Missing "id"
    }
    
    with pytest.raises(APIException) as exc_info:
        validator.validate_jsonrpc_response(invalid_response)
    
    assert exc_info.value.status_code == status.HTTP_502_BAD_GATEWAY