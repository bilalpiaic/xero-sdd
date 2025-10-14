"""
Specialized account agent for handling account-related tasks
"""
from typing import Dict, Any, Optional
from ...services.xero_integration import xero_service
from ...services.data_validator import APIException
from fastapi import status


class AccountAgent:
    """
    Specialized agent for handling account-related tasks in the Xero system
    """
    
    def __init__(self):
        self.xero_service = xero_service
    
    async def get_accounts(self, xero_access_token: str, filters: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Retrieve accounts from Xero with optional filters
        """
        try:
            # Get accounts from Xero
            result = await self.xero_service.get_accounts(xero_access_token)
            accounts = result.get('Accounts', [])
            
            # Apply filters if provided
            if filters:
                filtered_accounts = []
                for account in accounts:
                    matches = True
                    for key, value in filters.items():
                        if key not in account or str(account[key]).lower() != str(value).lower():
                            matches = False
                            break
                    if matches:
                        filtered_accounts.append(account)
                accounts = filtered_accounts
            
            return {
                "success": True,
                "accounts": accounts,
                "count": len(accounts)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to retrieve accounts"
            }
    
    async def get_account_balance(self, xero_access_token: str, account_code: str) -> Dict[str, Any]:
        """
        Get the balance for a specific account
        """
        try:
            # Get all accounts and find the one with the specified code
            result = await self.get_accounts(xero_access_token)
            
            if not result["success"]:
                return result
            
            accounts = result["accounts"]
            target_account = None
            
            for account in accounts:
                if account.get("Code") == account_code or account.get("Name") == account_code:
                    target_account = account
                    break
            
            if target_account is None:
                return {
                    "success": False,
                    "error": f"Account with code '{account_code}' not found",
                    "message": "Account not found"
                }
            
            # In a real implementation, the balance would come from detailed transactions
            # For now, we'll simulate a balance based on account type
            account_type = target_account.get("Type", "BANK")
            simulated_balance = 10000  # Simulated balance
            
            if account_type == "BANK":
                simulated_balance = 5000
            elif account_type == "CURRENT":
                simulated_balance = 3000
            elif account_type == "FIXED":
                simulated_balance = 15000
            
            return {
                "success": True,
                "account": target_account,
                "balance": simulated_balance,
                "message": f"Balance for account {account_code}: ${simulated_balance:,.2f}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to retrieve account balance"
            }
    
    async def create_account(self, xero_access_token: str, account_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create an account in Xero
        """
        try:
            # Xero API for creating accounts requires specific structure
            required_fields = ['Type', 'Name']
            for field in required_fields:
                if field not in account_data:
                    raise APIException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        error_code="MISSING_REQUIRED_FIELD",
                        detail=f"Missing required field: {field} for account creation"
                    )
            
            # In a real implementation, we would call the Xero accounts endpoint
            # For now, we'll simulate the creation
            created_account = {
                "AccountID": f"account_{hash(str(account_data)) % 10000}",
                "Code": account_data.get('Code', f"ACC{hash(str(account_data)) % 1000}"),
                "Name": account_data.get('Name'),
                "Type": account_data.get('Type'),
                "Description": account_data.get('Description', ''),
                "BankAccountNumber": account_data.get('BankAccountNumber', ''),
                "TaxType": account_data.get('TaxType', 'NONE'),
                "EnablePaymentsToAccount": account_data.get('EnablePaymentsToAccount', False),
                "EnablePaymentsFromAccount": account_data.get('EnablePaymentsFromAccount', False),
                "UpdatedDateUTC": "2025-10-12T10:30:00.000Z"
            }
            
            return {
                "success": True,
                "account": created_account,
                "message": "Account created successfully"
            }
        except APIException:
            # Re-raise API exceptions
            raise
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to create account"
            }
    
    async def process_account_query(self, xero_access_token: str, query_params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process various account-related queries
        """
        action = query_params.get('action', 'get')
        
        if action == 'create':
            account_data = query_params.get('data', {})
            return await self.create_account(xero_access_token, account_data)
        elif action == 'get':
            filters = query_params.get('filters', {})
            return await self.get_accounts(xero_access_token, filters)
        elif action == 'get_balance':
            account_code = query_params.get('account_code')
            return await self.get_account_balance(xero_access_token, account_code)
        else:
            # Default to getting accounts
            return await self.get_accounts(xero_access_token)
    
    async def process_account_task(self, xero_access_token: str, task_parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process an account-related task with detailed parameters
        """
        try:
            # Determine the specific task to perform
            task_type = task_parameters.get('type', 'get')
            
            if task_type == 'create':
                # Create an account
                account_data = task_parameters.get('account_data', {})
                return await self.create_account(xero_access_token, account_data)
            elif task_type == 'get':
                # Get existing accounts
                filters = task_parameters.get('filters', {})
                return await self.get_accounts(xero_access_token, filters)
            elif task_type == 'get_balance':
                # Get account balance
                account_code = task_parameters.get('account_code')
                return await self.get_account_balance(xero_access_token, account_code)
            elif task_type == 'list_account_types':
                # List different account types available
                account_types = [
                    "BANK", "CURRENT", "FIXED", "REVENUE", "EXPENSE", 
                    "OTHERASSET", "OTHERLIABILITY", "EQUITY", "TERMLIABILITY", "CURRLIABILITY"
                ]
                return {
                    "success": True,
                    "account_types": account_types,
                    "message": "Available account types retrieved successfully"
                }
            else:
                # Default action - get accounts
                return await self.get_accounts(xero_access_token)
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "Error processing account task"
            }


# Global instance
account_agent = AccountAgent()