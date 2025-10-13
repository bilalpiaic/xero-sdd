from typing import Dict, Any, Union, List
from datetime import datetime
from jsonschema import validate, ValidationError
import re


class DataValidationService:
    """
    Service for validating all data exchanges via JSON-RPC against predefined schemas
    Implements FR-011: System MUST validate all data exchanged via JSON-RPC against predefined schemas
    """
    
    # Predefined schemas for different data types
    SCHEMAS = {
        "jsonrpc_request": {
            "type": "object",
            "properties": {
                "jsonrpc": {"type": "string", "pattern": "^2\\.0$"},
                "method": {"type": "string"},
                "params": {"type": ["object", "array", "null"]},
                "id": {"type": ["string", "number", "null"]}
            },
            "required": ["jsonrpc", "method"],
            "additionalProperties": True
        },
        "jsonrpc_response": {
            "type": "object",
            "properties": {
                "jsonrpc": {"type": "string", "pattern": "^2\\.0$"},
                "result": {"type": "object"},
                "error": {
                    "type": "object",
                    "properties": {
                        "code": {"type": "number"},
                        "message": {"type": "string"}
                    },
                    "required": ["code", "message"]
                },
                "id": {"type": ["string", "number", "null"]}
            },
            "required": ["jsonrpc", "id"],
            "anyOf": [
                {"required": ["result"]},
                {"required": ["error"]}
            ],
            "additionalProperties": True
        },
        "chat_message": {
            "type": "object",
            "properties": {
                "session_id": {"type": "string", "minLength": 1},
                "message": {"type": "string", "minLength": 1, "maxLength": 1000},
                "timestamp": {"type": "string", "format": "date-time"}
            },
            "required": ["session_id", "message"],
            "additionalProperties": False
        },
        "xero_invoice": {
            "type": "object",
            "properties": {
                "type": {"type": "string", "enum": ["ACCREC", "ACCPAY"]},
                "contact_id": {"type": "string", "minLength": 1},
                "line_items": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "description": {"type": "string", "minLength": 1},
                            "quantity": {"type": "number", "minimum": 0},
                            "unit_amount": {"type": "number", "minimum": 0}
                        },
                        "required": ["description", "quantity", "unit_amount"]
                    }
                },
                "date": {"type": "string", "format": "date"},
                "due_date": {"type": "string", "format": "date"}
            },
            "required": ["type", "contact_id", "line_items"],
            "additionalProperties": True
        },
        "user_session": {
            "type": "object",
            "properties": {
                "session_id": {"type": "string", "minLength": 1},
                "user_id": {"type": "string", "minLength": 1},
                "created_at": {"type": "string", "format": "date-time"},
                "last_activity_at": {"type": "string", "format": "date-time"},
                "authentication_token": {"type": "string", "minLength": 1},
                "is_active": {"type": "boolean"}
            },
            "required": ["session_id", "user_id"],
            "additionalProperties": False
        }
    }
    
    def validate_jsonrpc_request(self, data: Dict[str, Any]) -> Dict[str, Union[bool, str]]:
        """
        Validate a JSON-RPC request against the predefined schema
        Implements FR-011: validate all data exchanged via JSON-RPC
        """
        return self.validate_data(data, "jsonrpc_request")
    
    def validate_jsonrpc_response(self, data: Dict[str, Any]) -> Dict[str, Union[bool, str]]:
        """
        Validate a JSON-RPC response against the predefined schema
        Implements FR-011: validate all data exchanged via JSON-RPC
        """
        return self.validate_data(data, "jsonrpc_response")
    
    def validate_chat_message(self, data: Dict[str, Any]) -> Dict[str, Union[bool, str]]:
        """
        Validate a chat message against the predefined schema
        Implements FR-011: validate all data exchanged
        """
        return self.validate_data(data, "chat_message")
    
    def validate_xero_invoice(self, data: Dict[str, Any]) -> Dict[str, Union[bool, str]]:
        """
        Validate a Xero invoice against the predefined schema
        Implements FR-011: validate all data exchanged
        """
        return self.validate_data(data, "xero_invoice")
    
    def validate_user_session(self, data: Dict[str, Any]) -> Dict[str, Union[bool, str]]:
        """
        Validate a user session against the predefined schema
        Implements FR-011: validate all data exchanged
        """
        return self.validate_data(data, "user_session")
    
    def validate_data(self, data: Dict[str, Any], schema_name: str) -> Dict[str, Union[bool, str]]:
        """
        Validate provided data against the specified schema
        """
        if schema_name not in self.SCHEMAS:
            return {"is_valid": False, "error": f"Unknown schema: {schema_name}"}
        
        try:
            validate(instance=data, schema=self.SCHEMAS[schema_name])
            return {"is_valid": True, "error": None}
        except ValidationError as e:
            return {"is_valid": False, "error": str(e)}
    
    def validate_xero_operation_params(self, method: str, params: Dict[str, Any]) -> Dict[str, Union[bool, str]]:
        """
        Validate parameters for specific Xero operations
        """
        # Different validation rules for different operations
        validation_rules = {
            "getInvoices": {
                "optional": ["status", "page", "order"],
                "constraints": {
                    "status": lambda x: x in ["DRAFT", "SUBMITTED", "AUTHORISED", "DELETED", "VOIDED"]
                }
            },
            "getContacts": {
                "optional": ["page", "order"],
            },
            "createInvoice": {
                "required": ["type", "contact_id", "line_items"],
                "constraints": {
                    "type": lambda x: x in ["ACCREC", "ACCPAY"]
                }
            },
            "getAccounts": {
                "optional": ["page", "order"],
            }
        }
        
        if method not in validation_rules:
            # If no specific validation rules for this method, just return valid
            return {"is_valid": True, "error": None}
        
        rules = validation_rules[method]
        
        # Check required fields
        if "required" in rules:
            for field in rules["required"]:
                if field not in params:
                    return {"is_valid": False, "error": f"Required field '{field}' missing for method {method}"}
        
        # Apply constraints
        if "constraints" in rules:
            for field, constraint in rules["constraints"].items"]:
                if field in params:
                    try:
                        if not constraint(params[field]):
                            return {"is_valid": False, "error": f"Constraint failed for field '{field}' in method {method}"}
                    except Exception:
                        return {"is_valid": False, "error": f"Invalid value for field '{field}' in method {method}"}
        
        return {"is_valid": True, "error": None}
    
    def validate_financial_data(self, data: Dict[str, Any]) -> Dict[str, Union[bool, str]]:
        """
        Validate financial data for common constraints like currency format, amounts, etc.
        """
        errors = []
        
        # Validate amounts (should be positive numbers)
        if "amount" in data:
            try:
                amount = float(data["amount"])
                if amount < 0:
                    errors.append("Amount should be a positive number")
            except (ValueError, TypeError):
                errors.append("Amount should be a valid number")
        
        if "total" in data:
            try:
                total = float(data["total"])
                if total < 0:
                    errors.append("Total should be a positive number")
            except (ValueError, TypeError):
                errors.append("Total should be a valid number")
        
        # Validate dates (should follow ISO format or be valid dates)
        for key in ["date", "due_date", "created_at", "updated_at"]:
            if key in data and data[key]:
                try:
                    datetime.fromisoformat(data[key].replace("Z", "+00:00"))
                except ValueError:
                    errors.append(f"Field '{key}' should be a valid ISO date format")
        
        # Validate currency codes (ISO 4217 format)
        if "currency_code" in data:
            currency = data["currency_code"]
            if not re.match(r"^[A-Z]{3}$", currency):
                errors.append("Currency code should be in ISO 4217 format (3 uppercase letters)")
        
        if errors:
            return {"is_valid": False, "error": "; ".join(errors)}
        
        return {"is_valid": True, "error": None}
    
    def validate_business_query(self, query: str) -> Dict[str, Union[bool, str]]:
        """
        Validate business queries to ensure they are appropriate
        """
        # Check for potentially harmful patterns
        harmful_patterns = [
            r"(drop|delete|truncate|exec|execute|system|shell|cmd)\s",  # SQL/command injection patterns
            r"<script",  # XSS patterns
            r"javascript:",  # XSS patterns
        ]
        
        for pattern in harmful_patterns:
            if re.search(pattern, query, re.IGNORECASE):
                return {"is_valid": False, "error": "Query contains potentially harmful patterns"}
        
        # Check length
        if len(query) > 1000:
            return {"is_valid": False, "error": "Query too long (max 1000 characters)"}
        
        # Check for empty content
        if not query.strip():
            return {"is_valid": False, "error": "Query cannot be empty"}
        
        return {"is_valid": True, "error": None}


# Global instance of the data validation service
data_validator = DataValidationService()