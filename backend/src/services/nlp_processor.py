"""
NLP Processor (simplified version without LangGraph due to dependency conflicts)
"""
from typing import Dict, Any, List, Optional
from ..config.settings import settings
import openai
from .xero_integration import xero_service
from .data_validator import APIException, DataValidator
from fastapi import status


class NLPProcessor:
    """
    Simplified Natural Language Processing service without LangGraph
    """
    
    def __init__(self):
        # Agent routing logic
        self.agent_routing_rules = {
            "invoice": ["create invoice", "generate invoice", "make invoice", "send invoice", "invoice"],
            "contact": ["contact", "customer", "supplier", "client"],
            "report": ["report", "financial", "analysis", "statement", "summary"],
            "account": ["account", "balance", "transaction", "ledger"],
            "general": []  # Default for general queries
        }
        
    def _route_agent(self, user_query: str) -> str:
        """
        Determine which agent should handle the user query
        """
        query_lower = user_query.lower()
        
        # Check each agent type's keywords
        for agent_type, keywords in self.agent_routing_rules.items():
            if agent_type == "general":
                continue  # Skip general for keyword matching
            
            for keyword in keywords:
                if keyword in query_lower:
                    return agent_type
        
        # Default to general agent
        return "general"
    
    async def _process_invoice_query(self, user_query: str) -> str:
        """
        Process invoice-related queries
        """
        return f"Processing invoice request: {user_query}"
    
    async def _process_contact_query(self, user_query: str) -> str:
        """
        Process contact-related queries
        """
        return f"Processing contact request: {user_query}"
    
    async def _process_report_query(self, user_query: str) -> str:
        """
        Process report-related queries
        """
        return f"Processing report request: {user_query}"
    
    async def _process_account_query(self, user_query: str) -> str:
        """
        Process account-related queries
        """
        return f"Processing account request: {user_query}"
    
    async def _process_general_query(self, user_query: str) -> str:
        """
        Process general queries
        """
        return f"Processing general request: {user_query}"
    
    async def process_query(self, user_query: str, session_id: str, user_id: str, xero_access_token: str) -> Dict[str, Any]:
        """
        Process a user query through the appropriate agent
        """
        try:
            # Validate inputs
            if not user_query or not isinstance(user_query, str) or len(user_query.strip()) == 0:
                raise APIException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    error_code="INVALID_USER_QUERY",
                    detail="User query must be a non-empty string"
                )
            
            if not session_id or not isinstance(session_id, str):
                raise APIException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    error_code="INVALID_SESSION_ID",
                    detail="Session ID must be a valid string"
                )
            
            if not user_id or not isinstance(user_id, str):
                raise APIException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    error_code="INVALID_USER_ID",
                    detail="User ID must be a valid string"
                )
            
            if not xero_access_token or not isinstance(xero_access_token, str):
                raise APIException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    error_code="INVALID_XERO_TOKEN",
                    detail="Xero access token must be a valid string"
                )
            
            # Route the query to the appropriate agent
            agent_type = self._route_agent(user_query)
            
            # Process with the appropriate agent
            if agent_type == "invoice":
                response = await self._process_invoice_query(user_query)
            elif agent_type == "contact":
                response = await self._process_contact_query(user_query)
            elif agent_type == "report":
                response = await self._process_report_query(user_query)
            elif agent_type == "account":
                response = await self._process_account_query(user_query)
            else:
                response = await self._process_general_query(user_query)
            
            # Return the processed result
            return {
                "success": True,
                "response": response,
                "execution_path": [f"routed_to_{agent_type}_agent", f"{agent_type}_agent_executed"],
                "intermediate_steps": [{
                    "agent": agent_type + "_agent",
                    "action": f"processed_{agent_type}_query",
                    "result": response
                }],
                "error": None,
                "session_id": session_id
            }
            
        except APIException:
            # Re-raise API exceptions as they are already properly formatted
            raise
        except Exception as e:
            raise APIException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                error_code="NLP_PROCESSING_ERROR",
                detail=f"Error processing query with NLP: {str(e)}"
            )
    
    async def determine_intent(self, user_query: str) -> str:
        """
        Determine the intent of the user query without processing it
        """
        return self._route_agent(user_query)


# Global instance
nlp_processor = NLPProcessor()