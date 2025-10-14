"""
Agent coordinator for managing specialized agents
"""
from typing import Dict, Any, List
from ..services.agents.invoice_agent import invoice_agent
from ..services.agents.contact_agent import contact_agent
from ..services.agents.report_agent import report_agent
from ..services.agents.account_agent import account_agent
from ..services.data_validator import APIException, DataValidator
from fastapi import status


class AgentCoordinator:
    """
    Coordinator for managing specialized agents in the Xero system
    """
    
    def __init__(self):
        self.agents = {
            "invoice": invoice_agent,
            "contact": contact_agent,
            "report": report_agent,
            "account": account_agent
        }
    
    async def route_task_to_agent(self, agent_type: str, xero_access_token: str, task_parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Route a task to the appropriate specialized agent
        """
        # Validate the agent task before routing
        task_data = {
            "session_id": "temp_session",  # In a real scenario, this would be passed
            "agent_type": agent_type,
            "task_parameters": task_parameters
        }
        
        DataValidator.validate_agent_task(task_data)
        
        if agent_type not in self.agents:
            return {
                "success": False,
                "error": f"Unknown agent type: {agent_type}",
                "message": "Agent type not supported"
            }
        
        agent = self.agents[agent_type]
        
        try:
            # Call the appropriate agent's processing method
            if agent_type == "invoice":
                return await agent.process_invoice_task(xero_access_token, task_parameters)
            elif agent_type == "contact":
                return await agent.process_contact_task(xero_access_token, task_parameters)
            elif agent_type == "report":
                return await agent.process_report_task(xero_access_token, task_parameters)
            elif agent_type == "account":
                return await agent.process_account_task(xero_access_token, task_parameters)
            else:
                return {
                    "success": False,
                    "error": f"Agent {agent_type} not properly configured",
                    "message": "Agent not properly configured"
                }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": f"Error processing task with {agent_type} agent"
            }
    
    async def coordinate_complex_task(self, xero_access_token: str, task_description: str, task_parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Coordinate complex tasks that might require multiple agents
        """
        try:
            # Determine which agents might be needed based on the task description
            required_agents = self._determine_required_agents(task_description)
            
            results = []
            errors = []
            
            # Process with each required agent
            for agent_type in required_agents:
                agent_result = await self.route_task_to_agent(agent_type, xero_access_token, task_parameters)
                
                if agent_result["success"]:
                    results.append({
                        "agent": agent_type,
                        "result": agent_result
                    })
                else:
                    errors.append({
                        "agent": agent_type,
                        "error": agent_result["error"]
                    })
            
            # Consolidate results
            return {
                "success": len(results) > 0,  # Consider successful if at least one agent succeeded
                "results": results,
                "errors": errors,
                "processed_by_agents": [r["agent"] for r in results],
                "message": f"Task processed by {len(results)} agents successfully"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "Error coordinating complex task"
            }
    
    def _determine_required_agents(self, task_description: str) -> List[str]:
        """
        Determine which agents are required based on the task description
        """
        task_lower = task_description.lower()
        required_agents = set()
        
        # Determine agents based on keywords in the task description
        if any(keyword in task_lower for keyword in ["invoice", "bill", "create invoice", "send invoice"]):
            required_agents.add("invoice")
        
        if any(keyword in task_lower for keyword in ["contact", "customer", "supplier", "client", "vendor"]):
            required_agents.add("contact")
        
        if any(keyword in task_lower for keyword in ["report", "financial", "statement", "profit", "loss", "balance sheet", "cash flow"]):
            required_agents.add("report")
        
        if any(keyword in task_lower for keyword in ["account", "balance", "bank", "transaction"]):
            required_agents.add("account")
        
        # If no specific agent is identified, default to a general query handler
        if not required_agents:
            # For now, return report agent as a default for financial queries
            required_agents.add("report")
        
        return list(required_agents)
    
    async def execute_agent_task(self, xero_access_token: str, agent_type: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a specific task with the designated agent
        """
        return await self.route_task_to_agent(agent_type, xero_access_token, parameters)


# Global instance
agent_coordinator = AgentCoordinator()