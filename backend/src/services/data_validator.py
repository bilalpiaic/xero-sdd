"""
Comprehensive data validation and error handling service for the Xero Chatbot application
"""
import logging
import re
from typing import Any, Dict, Optional
from fastapi import HTTPException, status
from pydantic import BaseModel, ValidationError
from datetime import datetime
import traceback
import json
from jsonschema import ValidationError as SchemaValidationError
from cryptography.fernet import Fernet
from ..config.settings import settings


class ErrorDetails(BaseModel):
    """Model for error details"""
    error_code: str
    message: str
    timestamp: datetime = datetime.utcnow()
    details: Optional[Dict[str, Any]] = None


class APIException(HTTPException):
    """Custom API exception with detailed error information"""
    
    def __init__(
        self, 
        status_code: int, 
        error_code: str, 
        detail: str, 
        headers: Optional[Dict[str, Any]] = None
    ):
        error_details = ErrorDetails(
            error_code=error_code,
            message=detail
        )
        super().__init__(status_code=status_code, detail=error_details.model_dump())
        self.headers = headers


class DataValidator:
    """
    Comprehensive service class for validating data according to predefined schemas
    """
    
    # Cache compiled schemas for performance
    _compiled_schemas = {}
    
    # Encryption instance for sensitive financial data
    _fernet = None
    
    @classmethod
    def _get_fernet(cls):
        """
        Get Fernet instance for encryption/decryption
        """
        if cls._fernet is None:
            # Use the encryption key from settings or fallback to a default
            encryption_key = getattr(settings, 'encryption_key', 'default_encryption_key_32_chars_long')
            # Ensure the key is 32 bytes
            key = encryption_key.ljust(32)[:32].encode()
            cls._fernet = Fernet(key)
        return cls._fernet
    
    @classmethod
    def encrypt_sensitive_data(cls, data: str) -> str:
        """
        Encrypt sensitive financial data
        """
        try:
            fernet = cls._get_fernet()
            encrypted_data = fernet.encrypt(data.encode())
            return encrypted_data.decode()
        except Exception as e:
            logger.error(f"Error encrypting sensitive data: {str(e)}")
            # In case of encryption failure, return the original data
            # In a production system, you might want to raise an exception instead
            return data
    
    @classmethod
    def decrypt_sensitive_data(cls, encrypted_data: str) -> str:
        """
        Decrypt sensitive financial data
        """
        try:
            fernet = cls._get_fernet()
            decrypted_data = fernet.decrypt(encrypted_data.encode())
            return decrypted_data.decode()
        except Exception as e:
            logger.error(f"Error decrypting sensitive data: {str(e)}")
            # In case of decryption failure, return the encrypted data
            return encrypted_data
    
    # JSON-RPC request schema
    JSONRPC_REQUEST_SCHEMA = {
        "type": "object",
        "properties": {
            "jsonrpc": {"type": "string", "const": "2.0"},
            "method": {"type": "string", "minLength": 1},
            "params": {"anyOf": [{"type": "object"}, {"type": "array"}]},
            "id": {"anyOf": [{"type": "string"}, {"type": "number"}]}
        },
        "required": ["jsonrpc", "method", "id"],
        "additionalProperties": False
    }
    
    # JSON-RPC response schema
    JSONRPC_RESPONSE_SCHEMA = {
        "type": "object",
        "properties": {
            "jsonrpc": {"type": "string", "const": "2.0"},
            "id": {"anyOf": [{"type": "string"}, {"type": "number"}]}
        },
        "required": ["jsonrpc", "id"],
        "allOf": [
            {
                "oneOf": [
                    {
                        "properties": {
                            "result": {}
                        },
                        "required": ["result"]
                    },
                    {
                        "properties": {
                            "error": {
                                "type": "object",
                                "properties": {
                                    "code": {"type": "integer"},
                                    "message": {"type": "string"},
                                    "data": {}
                                },
                                "required": ["code", "message"]
                            }
                        },
                        "required": ["error"]
                    }
                ]
            }
        ],
        "additionalProperties": False
    }
    
    @classmethod
    def _get_compiled_schema(cls, schema_name: str):
        """
        Get a compiled schema for performance optimization
        """
        if schema_name not in cls._compiled_schemas:
            import jsonschema
            cls._compiled_schemas[schema_name] = jsonschema.Draft7Validator(cls.__dict__[schema_name])
        return cls._compiled_schemas[schema_name]
    
    @classmethod
    def validate_jsonrpc_request(cls, request_data: Dict[str, Any]) -> bool:
        """
        Validate a JSON-RPC request against the required schema
        """
        try:
            validator = cls._get_compiled_schema('JSONRPC_REQUEST_SCHEMA')
            validator.validate(request_data)
            return True
        except SchemaValidationError as e:
            raise APIException(
                status_code=status.HTTP_400_BAD_REQUEST,
                error_code="INVALID_JSONRPC_REQUEST",
                detail=f"JSON-RPC request validation failed: {e.message}"
            )
    
    @classmethod
    def validate_jsonrpc_response(cls, response_data: Dict[str, Any]) -> bool:
        """
        Validate a JSON-RPC response against the required schema
        """
        try:
            validator = cls._get_compiled_schema('JSONRPC_RESPONSE_SCHEMA')
            validator.validate(response_data)
            return True
        except SchemaValidationError as e:
            raise APIException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                error_code="INVALID_JSONRPC_RESPONSE",
                detail=f"JSON-RPC response validation failed: {e.message}"
            )
    
    @staticmethod
    def validate_xero_data(data: Dict[str, Any]) -> bool:
        """
        Validate Xero-specific data structures
        """
        # Validate basic Xero data structure
        required_fields = ['xero_id', 'data_type', 'raw_data']
        for field in required_fields:
            if field not in data:
                raise APIException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    error_code="MISSING_XERO_FIELD",
                    detail=f"Missing required Xero field: {field}"
                )
        
        # Validate data_type is one of the allowed types
        allowed_data_types = ['contact', 'invoice', 'transaction', 'report', 'account']
        if data['data_type'] not in allowed_data_types:
            raise APIException(
                status_code=status.HTTP_400_BAD_REQUEST,
                error_code="INVALID_XERO_DATA_TYPE",
                detail=f"Invalid Xero data type: {data['data_type']}. Must be one of: {allowed_data_types}"
            )
        
        # Validate xero_id format (should be a valid GUID)
        xero_id = data['xero_id']
        if not isinstance(xero_id, str) or not re.match(r'^[a-fA-F0-9]{8}-[a-fA-F0-9]{4}-[a-fA-F0-9]{4}-[a-fA-F0-9]{4}-[a-fA-F0-9]{12}, xero_id):
            raise APIException(
                status_code=status.HTTP_400_BAD_REQUEST,
                error_code="INVALID_XERO_ID",
                detail=f"Invalid Xero ID format: {xero_id}"
            )
        
        return True
    
    @staticmethod
    def validate_chat_message(message_data: Dict[str, Any]) -> bool:
        """
        Validate chat message data structure
        """
        required_fields = ['session_id', 'sender_type', 'content']
        for field in required_fields:
            if field not in message_data:
                raise APIException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    error_code="MISSING_CHAT_MESSAGE_FIELD",
                    detail=f"Missing required chat message field: {field}"
                )
        
        # Validate content length
        content = message_data['content']
        if not isinstance(content, str) or len(content) < 1 or len(content) > 1000:
            raise APIException(
                status_code=status.HTTP_400_BAD_REQUEST,
                error_code="INVALID_CHAT_MESSAGE_CONTENT",
                detail="Chat message content must be between 1 and 1000 characters"
            )
        
        # Validate sender_type
        sender_type = message_data['sender_type']
        if sender_type not in ['user', 'bot']:
            raise APIException(
                status_code=status.HTTP_400_BAD_REQUEST,
                error_code="INVALID_CHAT_SENDER_TYPE",
                detail=f"Invalid sender type: {sender_type}. Must be 'user' or 'bot'"
            )
        
        return True
    
    @staticmethod
    def validate_session_data(session_data: Dict[str, Any]) -> bool:
        """
        Validate session data structure
        """
        required_fields = ['user_id', 'auth_token']
        for field in required_fields:
            if field not in session_data:
                raise APIException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    error_code="MISSING_SESSION_FIELD",
                    detail=f"Missing required session field: {field}"
                )
        
        # Validate user_id format if it's expected to follow a specific pattern
        user_id = session_data['user_id']
        if not isinstance(user_id, str) or len(user_id) < 1:
            raise APIException(
                status_code=status.HTTP_400_BAD_REQUEST,
                error_code="INVALID_USER_ID",
                detail="User ID must be a non-empty string"
            )
        
        return True
    
    @staticmethod
    def validate_agent_task(task_data: Dict[str, Any]) -> bool:
        """
        Validate agent task data structure
        """
        required_fields = ['session_id', 'agent_type', 'task_parameters']
        for field in required_fields:
            if field not in task_data:
                raise APIException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    error_code="MISSING_AGENT_TASK_FIELD",
                    detail=f"Missing required agent task field: {field}"
                )
        
        # Validate agent_type
        agent_type = task_data['agent_type']
        allowed_agent_types = ['invoice', 'contact', 'report', 'account']
        if agent_type not in allowed_agent_types:
            raise APIException(
                status_code=status.HTTP_400_BAD_REQUEST,
                error_code="INVALID_AGENT_TYPE",
                detail=f"Invalid agent type: {agent_type}. Must be one of: {allowed_agent_types}"
            )
        
        # Validate task_parameters is a dict
        task_params = task_data['task_parameters']
        if not isinstance(task_params, dict):
            raise APIException(
                status_code=status.HTTP_400_BAD_REQUEST,
                error_code="INVALID_TASK_PARAMETERS",
                detail="Task parameters must be a dictionary"
            )
        
        return True
    
    @classmethod
    def validate_financial_data(cls, data: Dict[str, Any]) -> bool:
        """
        Validate financial data structures for accuracy and format
        """
        # Check if data contains monetary values that should be positive
        monetary_fields = ['amount', 'balance', 'total', 'value']
        for field in monetary_fields:
            if field in data:
                value = data[field]
                if isinstance(value, (int, float)) and value < 0:
                    # For some financial values, negative might be valid (e.g., loss), 
                    # but we'll log it for review
                    logger.warning(f"Negative value detected in financial field {field}: {value}")
        
        # Validate that required financial data is present and properly formatted
        if 'currency' in data:
            currency = data['currency']
            # ISO 4217 currency code format (3 uppercase letters)
            if not re.match(r'^[A-Z]{3}
    
    @staticmethod
    def validate_all_data_points(data: Dict[str, Any], data_type: str) -> Dict[str, list]:
        """
        Validate all data points and return a report of validation results
        """
        validation_report = {
            "passed": [],
            "failed": []
        }
        
        # Apply specific validators based on data type
        try:
            if data_type == "jsonrpc_request":
                result = DataValidator.validate_jsonrpc_request(data)
                validation_report["passed"].append("JSON-RPC request validation") if result else validation_report["failed"].append("JSON-RPC request validation")
            elif data_type == "jsonrpc_response":
                result = DataValidator.validate_jsonrpc_response(data)
                validation_report["passed"].append("JSON-RPC response validation") if result else validation_report["failed"].append("JSON-RPC response validation")
            elif data_type == "xero_data":
                result = DataValidator.validate_xero_data(data)
                validation_report["passed"].append("Xero data validation") if result else validation_report["failed"].append("Xero data validation")
            elif data_type == "chat_message":
                result = DataValidator.validate_chat_message(data)
                validation_report["passed"].append("Chat message validation") if result else validation_report["failed"].append("Chat message validation")
            elif data_type == "session_data":
                result = DataValidator.validate_session_data(data)
                validation_report["passed"].append("Session data validation") if result else validation_report["failed"].append("Session data validation")
            elif data_type == "agent_task":
                result = DataValidator.validate_agent_task(data)
                validation_report["passed"].append("Agent task validation") if result else validation_report["failed"].append("Agent task validation")
            elif data_type == "financial_data":
                result = DataValidator.validate_financial_data(data)
                validation_report["passed"].append("Financial data validation") if result else validation_report["failed"].append("Financial data validation")
            else:
                # Generic validation
                if isinstance(data, dict):
                    validation_report["passed"].append("Generic dict validation")
                else:
                    validation_report["failed"].append("Generic dict validation")
        except APIException as e:
            validation_report["failed"].append(f"Validation error: {e.detail}")
        
        return validation_report


# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger instance with the given name
    """
    return logging.getLogger(name)


def log_api_call(endpoint: str, method: str, user_id: Optional[str] = None):
    """
    Log API calls for monitoring and debugging
    """
    logger.info(f"API Call: {method} {endpoint} - User: {user_id or 'Anonymous'}")


def log_error(error: Exception, context: str = ""):
    """
    Log error with context and traceback
    """
    logger.error(
        f"Error in {context}: {str(error)}\n"
        f"Traceback: {traceback.format_exc()}"
    )


def log_validation_result(is_valid: bool, validator_name: str, data: Any):
    """
    Log validation result
    """
    status = "PASSED" if is_valid else "FAILED"
    logger.info(f"Validation {status} for {validator_name}: {str(data)[:100]}...")


def log_validation_report(report: Dict[str, list], data_type: str):
    """
    Log a comprehensive validation report
    """
    logger.info(f"Validation report for {data_type}:")
    logger.info(f"  Passed: {len(report['passed'])} checks - {', '.join(report['passed'])}")
    logger.info(f"  Failed: {len(report['failed'])} checks - {', '.join(report['failed'])}"), currency):
                raise APIException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    error_code="INVALID_CURRENCY_CODE",
                    detail=f"Invalid currency code format: {currency}. Must be 3 uppercase letters (e.g., USD, EUR)"
                )
        
        return True
    
    @classmethod
    def sanitize_financial_data(cls, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Sanitize financial data by encrypting sensitive fields and validating structure
        """
        # Fields that should be encrypted for security
        sensitive_fields = [
            'bank_account_number', 
            'credit_card_number', 
            'social_security_number',
            'tax_id',
            'password',
            'auth_token'
        ]
        
        sanitized_data = data.copy()
        
        # Encrypt sensitive fields
        for field in sensitive_fields:
            if field in sanitized_data:
                original_value = sanitized_data[field]
                if isinstance(original_value, str) and len(original_value) > 0:
                    sanitized_data[field] = cls.encrypt_sensitive_data(original_value)
        
        # Validate the sanitized data
        cls.validate_financial_data(sanitized_data)
        
        return sanitized_data
    
    @staticmethod
    def validate_all_data_points(data: Dict[str, Any], data_type: str) -> Dict[str, list]:
        """
        Validate all data points and return a report of validation results
        """
        validation_report = {
            "passed": [],
            "failed": []
        }
        
        # Apply specific validators based on data type
        try:
            if data_type == "jsonrpc_request":
                result = DataValidator.validate_jsonrpc_request(data)
                validation_report["passed"].append("JSON-RPC request validation") if result else validation_report["failed"].append("JSON-RPC request validation")
            elif data_type == "jsonrpc_response":
                result = DataValidator.validate_jsonrpc_response(data)
                validation_report["passed"].append("JSON-RPC response validation") if result else validation_report["failed"].append("JSON-RPC response validation")
            elif data_type == "xero_data":
                result = DataValidator.validate_xero_data(data)
                validation_report["passed"].append("Xero data validation") if result else validation_report["failed"].append("Xero data validation")
            elif data_type == "chat_message":
                result = DataValidator.validate_chat_message(data)
                validation_report["passed"].append("Chat message validation") if result else validation_report["failed"].append("Chat message validation")
            elif data_type == "session_data":
                result = DataValidator.validate_session_data(data)
                validation_report["passed"].append("Session data validation") if result else validation_report["failed"].append("Session data validation")
            elif data_type == "agent_task":
                result = DataValidator.validate_agent_task(data)
                validation_report["passed"].append("Agent task validation") if result else validation_report["failed"].append("Agent task validation")
            elif data_type == "financial_data":
                result = DataValidator.validate_financial_data(data)
                validation_report["passed"].append("Financial data validation") if result else validation_report["failed"].append("Financial data validation")
            else:
                # Generic validation
                if isinstance(data, dict):
                    validation_report["passed"].append("Generic dict validation")
                else:
                    validation_report["failed"].append("Generic dict validation")
        except APIException as e:
            validation_report["failed"].append(f"Validation error: {e.detail}")
        
        return validation_report


# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger instance with the given name
    """
    return logging.getLogger(name)


def log_api_call(endpoint: str, method: str, user_id: Optional[str] = None):
    """
    Log API calls for monitoring and debugging
    """
    logger.info(f"API Call: {method} {endpoint} - User: {user_id or 'Anonymous'}")


def log_error(error: Exception, context: str = ""):
    """
    Log error with context and traceback
    """
    logger.error(
        f"Error in {context}: {str(error)}\n"
        f"Traceback: {traceback.format_exc()}"
    )


def log_validation_result(is_valid: bool, validator_name: str, data: Any):
    """
    Log validation result
    """
    status = "PASSED" if is_valid else "FAILED"
    logger.info(f"Validation {status} for {validator_name}: {str(data)[:100]}...")


def log_validation_report(report: Dict[str, list], data_type: str):
    """
    Log a comprehensive validation report
    """
    logger.info(f"Validation report for {data_type}:")
    logger.info(f"  Passed: {len(report['passed'])} checks - {', '.join(report['passed'])}")
    logger.info(f"  Failed: {len(report['failed'])} checks - {', '.join(report['failed'])}")