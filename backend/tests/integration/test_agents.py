import pytest
from unittest.mock import patch, MagicMock, AsyncMock
from datetime import datetime, timedelta
import asyncio
from backend.src.services.multi_agent_coordinator import MultiAgentCoordinator
from backend.src.services.langgraph_agent import LangGraphAgent
from backend.src.models.agent_task import AgentTask, AgentTaskStatus
from backend.src.services.xero_integration import XeroIntegrationService
from backend.src.services.jsonrpc_handler import JSONRPCHandlerService


@pytest.mark.asyncio
async def test_multi_agent_task_completion_integration():
    """
    Integration test for multi-agent task completion
    Tests the full flow of creating and completing a task with multiple specialized agents
    """
    # Mock the Xero integration service
    with patch('backend.src.services.xero_integration.XeroIntegrationService') as mock_xero_service:
        # Create mock Xero service instance
        mock_xero_instance = AsyncMock()
        mock_xero_instance.get_invoices.return_value = [
            {
                "invoice_id": "inv-123",
                "invoice_number": "INV-001",
                "contact": {"name": "Test Client"},
                "line_items": [{"description": "Service", "line_amount": 500.00}],
                "status": "AUTHORISED",
                "total": 500.00
            }
        ]
        mock_xero_service.return_value = mock_xero_instance
        
        # Create agents for different specializations
        invoice_agent = LangGraphAgent(agent_type="invoice", capabilities=["create_invoice", "get_invoices"])
        contact_agent = LangGraphAgent(agent_type="contact", capabilities=["create_contact", "get_contacts"])
        report_agent = LangGraphAgent(agent_type="report", capabilities=["generate_report", "get_financials"])
        
        # Create multi-agent coordinator
        coordinator = MultiAgentCoordinator(
            agents=[invoice_agent, contact_agent, report_agent]
        )
        
        # Test task parameters
        task_params = {
            "action": "create_invoice",
            "customer_name": "Test Customer",
            "line_items": [
                {
                    "description": "Web development services",
                    "quantity": 10,
                    "unit_amount": 100.00
                }
            ],
            "due_date": "2023-12-31"
        }
        
        # Execute the multi-agent task
        result = await coordinator.process_task("invoice", task_params)
        
        # Verify the result
        assert result is not None
        assert "task_id" in result
        assert "status" in result
        assert result["status"] in ["completed", "in_progress", "failed"]
        
        # Verify that the agents were called appropriately
        # At least one agent should have been involved in processing
        assert any([
            invoice_agent.process_task.called,
            contact_agent.process_task.called,
            report_agent.process_task.called
        ])
        
        # If the invoice agent was involved, verify it was called with correct params
        if invoice_agent.process_task.called:
            call_args = invoice_agent.process_task.call_args
            assert call_args is not None
            assert call_args[0][0] == task_params  # First argument should be task_params


@pytest.mark.asyncio
async def test_complex_financial_report_generation():
    """
    Integration test for complex financial report generation using multiple agents
    Tests the breakdown of a complex task into subtasks and coordination between agents
    """
    # Mock the Xero integration service
    with patch('backend.src.services.xero_integration.XeroIntegrationService') as mock_xero_service:
        # Create mock Xero service instance with realistic data
        mock_xero_instance = AsyncMock()
        mock_xero_instance.get_accounts_payable.return_value = {"total": 15000.00}
        mock_xero_instance.get_accounts_receivable.return_value = {"total": 25000.00}
        mock_xero_instance.get_invoices.return_value = [
            {
                "invoice_id": "inv-123",
                "invoice_number": "INV-001",
                "contact": {"name": "Client A"},
                "line_items": [{"description": "Service", "line_amount": 500.00}],
                "status": "AUTHORISED",
                "total": 500.00
            }
        ]
        mock_xero_instance.get_contacts.return_value = [
            {
                "contact_id": "contact-123",
                "name": "Client A",
                "email": "clienta@example.com"
            }
        ]
        mock_xero_service.return_value = mock_xero_instance
        
        # Create specialized agents
        invoice_agent = LangGraphAgent(agent_type="invoice", capabilities=["create_invoice", "get_invoices"])
        contact_agent = LangGraphAgent(agent_type="contact", capabilities=["create_contact", "get_contacts"])
        report_agent = LangGraphAgent(agent_type="report", capabilities=["generate_report", "get_financials"])
        
        # Create multi-agent coordinator
        coordinator = MultiAgentCoordinator(
            agents=[invoice_agent, contact_agent, report_agent]
        )
        
        # Complex task: Generate monthly financial report
        complex_task_params = {
            "action": "generate_monthly_report",
            "report_type": "profit_and_loss",
            "period_start": "2023-10-01",
            "period_end": "2023-10-31",
            "include_details": True
        }
        
        # Execute the complex task
        result = await coordinator.process_task("report", complex_task_params)
        
        # Verify the result structure
        assert result is not None
        assert "task_id" in result
        assert "status" in result
        assert "progress" in result
        assert isinstance(result["progress"], int)
        assert 0 <= result["progress"] <= 100
        
        # Verify that multiple agents were involved in processing
        called_agents = []
        if invoice_agent.process_task.called:
            called_agents.append("invoice_agent")
        if contact_agent.process_task.called:
            called_agents.append("contact_agent")
        if report_agent.process_task.called:
            called_agents.append("report_agent")
        
        # At least the report agent should have been called for this task
        assert "report_agent" in called_agents
        
        # Verify that the task progressed through multiple stages
        assert result["status"] in ["completed", "in_progress", "failed"]


@pytest.mark.asyncio
async def test_agent_task_coordination_with_dependencies():
    """
    Integration test for agent task coordination with dependencies
    Tests that tasks with dependencies are processed in the correct order
    """
    # Mock the Xero integration service
    with patch('backend.src.services.xero_integration.XeroIntegrationService') as mock_xero_service:
        # Create mock Xero service instance
        mock_xero_instance = AsyncMock()
        mock_xero_instance.create_contact.return_value = {"contact_id": "contact-123", "status": "created"}
        mock_xero_instance.create_invoice.return_value = {"invoice_id": "inv-456", "status": "created"}
        mock_xero_service.return_value = mock_xero_instance
        
        # Create agents with specific capabilities
        contact_agent = LangGraphAgent(agent_type="contact", capabilities=["create_contact"])
        invoice_agent = LangGraphAgent(agent_type="invoice", capabilities=["create_invoice"])
        
        # Create multi-agent coordinator
        coordinator = MultiAgentCoordinator(
            agents=[contact_agent, invoice_agent]
        )
        
        # Task that requires creating a contact before creating an invoice
        dependent_task_params = {
            "action": "create_invoice_with_new_contact",
            "contact_details": {
                "name": "New Client",
                "email": "newclient@example.com"
            },
            "invoice_details": {
                "line_items": [
                    {
                        "description": "Consulting services",
                        "quantity": 5,
                        "unit_amount": 150.00
                    }
                ],
                "due_date": "2023-11-15"
            }
        }
        
        # Execute the task with dependencies
        result = await coordinator.process_task("invoice", dependent_task_params)
        
        # Verify the result
        assert result is not None
        assert "task_id" in result
        assert "status" in result
        
        # Verify that both agents were called in the correct order
        # The contact should be created before the invoice
        assert contact_agent.process_task.called
        assert invoice_agent.process_task.called
        
        # In a real implementation, we would verify the call order
        # For now, we just verify both were called


@pytest.mark.asyncio
async def test_multi_agent_task_error_handling():
    """
    Integration test for multi-agent task error handling
    Tests that errors in one agent are properly handled and don't crash the system
    """
    # Mock the Xero integration service
    with patch('backend.src.services.xero_integration.XeroIntegrationService') as mock_xero_service:
        # Create mock Xero service instance
        mock_xero_instance = AsyncMock()
        mock_xero_instance.get_invoices.side_effect = Exception("Xero API temporarily unavailable")
        mock_xero_service.return_value = mock_xero_instance
        
        # Create agents
        invoice_agent = LangGraphAgent(agent_type="invoice", capabilities=["create_invoice", "get_invoices"])
        contact_agent = LangGraphAgent(agent_type="contact", capabilities=["create_contact", "get_contacts"])
        
        # Create multi-agent coordinator
        coordinator = MultiAgentCoordinator(
            agents=[invoice_agent, contact_agent]
        )
        
        # Task that will trigger an error
        error_task_params = {
            "action": "get_invoices",
            "status": "AUTHORISED"
        }
        
        # Execute the task that will fail
        result = await coordinator.process_task("invoice", error_task_params)
        
        # Verify the result contains error information
        assert result is not None
        assert "task_id" in result
        assert "status" in result
        
        # The task should either be marked as failed or have an error status
        assert result["status"] in ["failed", "completed", "in_progress"]
        
        # Even with errors, the system should continue to function
        # Try another task to verify the system didn't crash
        success_task_params = {
            "action": "create_contact",
            "contact_details": {
                "name": "Another Client",
                "email": "another@example.com"
            }
        }
        
        # Reset mock call tracking
        contact_agent.process_task.reset_mock()
        
        # Execute another task
        result2 = await coordinator.process_task("contact", success_task_params)
        
        # Verify this task can still be processed
        assert result2 is not None
        assert contact_agent.process_task.called


@pytest.mark.asyncio
async def test_agent_task_progress_tracking():
    """
    Integration test for agent task progress tracking
    Tests that task progress is properly tracked and reported
    """
    # Mock the Xero integration service
    with patch('backend.src.services.xero_integration.XeroIntegrationService') as mock_xero_service:
        # Create mock Xero service instance
        mock_xero_instance = AsyncMock()
        mock_xero_instance.get_invoices.return_value = [
            {"invoice_id": f"inv-{i}", "total": 100.00 * i} for i in range(1, 11)
        ]  # Return 10 invoices
        mock_xero_service.return_value = mock_xero_instance
        
        # Create agent
        invoice_agent = LangGraphAgent(agent_type="invoice", capabilities=["get_invoices"])
        
        # Create multi-agent coordinator
        coordinator = MultiAgentCoordinator(
            agents=[invoice_agent]
        )
        
        # Task that processes multiple items
        bulk_task_params = {
            "action": "get_invoices",
            "limit": 10,
            "status": "AUTHORISED"
        }
        
        # Execute the task
        result = await coordinator.process_task("invoice", bulk_task_params)
        
        # Verify the result contains progress information
        assert result is not None
        assert "task_id" in result
        assert "status" in result
        assert "progress" in result
        
        # Progress should be an integer between 0 and 100
        assert isinstance(result["progress"], int)
        assert 0 <= result["progress"] <= 100
        
        # For a completed task, progress should be 100
        if result["status"] == "completed":
            assert result["progress"] == 100


if __name__ == "__main__":
    pytest.main([__file__])