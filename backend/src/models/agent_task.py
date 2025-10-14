"""
Data model for AgentTask entity
"""
from sqlalchemy import Column, String, DateTime, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import func
from ..config.database import Base
from datetime import datetime
import uuid


class AgentTask(Base):
    """
    Represents a specific task assigned to a specialized agent, 
    containing the required parameters and expected output.
    """
    __tablename__ = "agent_tasks"

    task_id = Column(String, primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    session_id = Column(String, nullable=False, index=True)  # Reference to the session this task belongs to
    agent_type = Column(String, nullable=False)  # Type of specialized agent (invoice, contact, report, etc.)
    task_parameters = Column(JSONB, nullable=False)  # Parameters for the task
    status = Column(String, default="pending")  # "pending", "in_progress", "completed", "failed"
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)  # When the task was completed
    result = Column(JSONB, nullable=True)  # Result of the task execution
    error_message = Column(Text, nullable=True)  # Error details if task failed
    
    def __repr__(self):
        return f"<AgentTask(task_id='{self.task_id}', agent_type='{self.agent_type}', status='{self.status}')>"