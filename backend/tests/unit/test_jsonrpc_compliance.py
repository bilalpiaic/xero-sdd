import pytest
import json
from unittest.mock import AsyncMock, patch
from backend.src.services.jsonrpc_validator import JSONRPC2Validator, validate_jsonrpc2_request


class TestJSONRPC2Validator:
    """
    Test suite for JSON-RPC 2.0 specification validation
    """
    
    def test_validate_request_format_single_request(self):
        """Test validation of a single JSON-RPC request"""
        valid_request = {
            "jsonrpc": "2.0",
            "method": "test_method",
            "params": {"test": "value"},
            "id": 1
        }
        
        assert JSONRPC2Validator.validate_request_format(valid_request) == True
    
    def test_validate_request_format_notification(self):
        """Test validation of a JSON-RPC notification (no id)"""
        notification = {
            "jsonrpc": "2.0",
            "method": "test_method",
            "params": {"test": "value"}
        }
        
        assert JSONRPC2Validator.validate_request_format(notification) == True
    
    def test_validate_request_format_response_success(self):
        """Test validation of a JSON-RPC successful response"""
        response = {
            "jsonrpc": "2.0",
            "result": {"data": "value"},
            "id": 1
        }
        
        assert JSONRPC2Validator.validate_request_format(response) == True
    
    def test_validate_request_format_response_error(self):
        """Test validation of a JSON-RPC error response"""
        response = {
            "jsonrpc": "2.0",
            "error": {"code": -32600, "message": "Invalid Request"},
            "id": 1
        }
        
        assert JSONRPC2Validator.validate_request_format(response) == True
    
    def test_validate_request_format_invalid_version(self):
        """Test validation fails with wrong JSON-RPC version"""
        invalid_request = {
            "jsonrpc": "1.0",
            "method": "test_method",
            "params": {"test": "value"},
            "id": 1
        }
        
        assert JSONRPC2Validator.validate_request_format(invalid_request) == False
    
    def test_validate_request_format_missing_method(self):
        """Test validation fails for request without method"""
        invalid_request = {
            "jsonrpc": "2.0",
            "params": {"test": "value"},
            "id": 1
        }
        
        assert JSONRPC2Validator.validate_request_format(invalid_request) == False
    
    def test_validate_request_format_both_result_and_error(self):
        """Test validation fails for response with both result and error"""
        invalid_response = {
            "jsonrpc": "2.0",
            "result": {"data": "value"},
            "error": {"code": -32600, "message": "Error"},
            "id": 1
        }
        
        assert JSONRPC2Validator.validate_request_format(invalid_response) == False
    
    def test_validate_request_format_batch_request(self):
        """Test validation of a batch JSON-RPC request"""
        batch_request = [
            {
                "jsonrpc": "2.0",
                "method": "test_method1",
                "params": {"test": "value1"},
                "id": 1
            },
            {
                "jsonrpc": "2.0",
                "method": "test_method2",
                "params": {"test": "value2"},
                "id": 2
            }
        ]
        
        assert JSONRPC2Validator.validate_request_format(batch_request) == True
    
    def test_validate_method_name_valid(self):
        """Test validation of a valid method name"""
        assert JSONRPC2Validator.validate_method_name("valid_method_name") == True
        assert JSONRPC2Validator.validate_method_name("method.with.dots") == True
        assert JSONRPC2Validator.validate_method_name("method-with-dashes") == True
    
    def test_validate_method_name_invalid(self):
        """Test validation fails for invalid method names"""
        # Empty method name
        assert JSONRPC2Validator.validate_method_name("") == False
        # System method (should not be used by applications)
        assert JSONRPC2Validator.validate_method_name("rpc.system") == False
    
    def test_validate_id_type_valid(self):
        """Test validation of valid ID types"""
        assert JSONRPC2Validator.validate_id_type(123) == True      # integer
        assert JSONRPC2Validator.validate_id_type(45.67) == True   # float
        assert JSONRPC2Validator.validate_id_type("string_id") == True  # string
        assert JSONRPC2Validator.validate_id_type(None) == True     # null
    
    def test_validate_id_type_invalid(self):
        """Test validation fails for invalid ID types"""
        assert JSONRPC2Validator.validate_id_type([]) == False      # array
        assert JSONRPC2Validator.validate_id_type({}) == False      # object
        assert JSONRPC2Validator.validate_id_type(True) == False    # boolean


class TestValidateJSONRPC2Request:
    """
    Test suite for the main validation function
    """
    
    @pytest.mark.asyncio
    async def test_valid_request(self):
        """Test validation of a valid request"""
        valid_request = {
            "jsonrpc": "2.0",
            "method": "test_method",
            "params": {"test": "value"},
            "id": 1
        }
        
        is_valid, error_msg = await validate_jsonrpc2_request(valid_request)
        assert is_valid == True
        assert error_msg == ""
    
    @pytest.mark.asyncio
    async def test_invalid_method_name(self):
        """Test validation fails for invalid method name"""
        invalid_request = {
            "jsonrpc": "2.0",
            "method": "rpc.system.method",  # System method
            "params": {"test": "value"},
            "id": 1
        }
        
        is_valid, error_msg = await validate_jsonrpc2_request(invalid_request)
        assert is_valid == False
        assert "is invalid" in error_msg


# Run tests if executed directly
if __name__ == "__main__":
    pytest.main([__file__])