"""
Unit tests for specialized agents
"""
import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from src.services.nlp_processor import NLPProcessor


@pytest.mark.asyncio
async def test_invoice_agent_unit():
    """Unit test for the specialized invoice agent"""
    processor = NLPProcessor()
    
    # Test the invoice agent processing
    user_query = "Create an invoice for John Doe for $100"
    result = await processor.process_query(
        user_query=user_query,
        session_id="test_session",
        user_id="test_user",
        xero_access_token="test_token"
    )
    
    # Verify the result structure
    assert "success" in result
    assert "response" in result
    assert "execution_path" in result
    
    # Verify that the correct agent was used based on the query
    assert result["success"] is True
    assert "invoice" in result["response"].lower()


@pytest.mark.asyncio
async def test_contact_agent_unit():
    """Unit test for the specialized contact agent"""
    processor = NLPProcessor()
    
    # Test the contact agent processing
    user_query = "Add a new customer named Jane Smith"
    result = await processor.process_query(
        user_query=user_query,
        session_id="test_session",
        user_id="test_user",
        xero_access_token="test_token"
    )
    
    # Verify the result structure
    assert "success" in result
    assert "response" in result
    assert "execution_path" in result
    
    # Verify that the correct agent was used based on the query
    assert result["success"] is True
    assert "contact" in result["response"].lower()


@pytest.mark.asyncio
async def test_report_agent_unit():
    """Unit test for the specialized report agent"""
    processor = NLPProcessor()
    
    # Test the report agent processing
    user_query = "Generate a profit and loss statement"
    result = await processor.process_query(
        user_query=user_query,
        session_id="test_session",
        user_id="test_user",
        xero_access_token="test_token"
    )
    
    # Verify the result structure
    assert "success" in result
    assert "response" in result
    assert "execution_path" in result
    
    # Verify that the correct agent was used based on the query
    assert result["success"] is True
    assert "report" in result["response"].lower()


@pytest.mark.asyncio
async def test_account_agent_unit():
    """Unit test for the specialized account agent"""
    processor = NLPProcessor()
    
    # Test the account agent processing
    user_query = "Show me my bank account balance"
    result = await processor.process_query(
        user_query=user_query,
        session_id="test_session",
        user_id="test_user",
        xero_access_token="test_token"
    )
    
    # Verify the result structure
    assert "success" in result
    assert "response" in result
    assert "execution_path" in result
    
    # Verify that the correct agent was used based on the query
    assert result["success"] is True
    assert "account" in result["response"].lower()


@pytest.mark.asyncio
async def test_agent_routing_logic():
    """Unit test for the agent routing logic"""
    processor = NLPProcessor()
    
    # Test invoice-related query routing
    invoice_query = "Create an invoice for consulting services"
    invoice_agent = processor._route_agent(invoice_query)
    assert invoice_agent == "invoice"
    
    # Test contact-related query routing
    contact_query = "Update customer information for ABC Corp"
    contact_agent = processor._route_agent(contact_query)
    assert contact_agent == "contact"
    
    # Test report-related query routing
    report_query = "Generate a balance sheet"
    report_agent = processor._route_agent(report_query)
    assert report_agent == "report"
    
    # Test account-related query routing
    account_query = "Check my account balance"
    account_agent = processor._route_agent(account_query)
    assert account_agent == "account"
    
    # Test general query routing
    general_query = "Hello, how are you?"
    general_agent = processor._route_agent(general_query)
    assert general_agent == "general"


@pytest.mark.asyncio
async def test_determine_intent():
    """Unit test for intent determination"""
    processor = NLPProcessor()
    
    # Test different intents
    invoice_intent = await processor.determine_intent("I need to create an invoice")
    assert invoice_intent == "invoice"
    
    contact_intent = await processor.determine_intent("Show me my contacts")
    assert contact_intent == "contact"
    
    report_intent = await processor.determine_intent("Generate financial report")
    assert report_intent == "report"
    
    account_intent = await processor.determine_intent("What's my account balance?")
    assert account_intent == "account"
    
    general_intent = await processor.determine_intent("Just saying hi")
    assert general_intent == "general"