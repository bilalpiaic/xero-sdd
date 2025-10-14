"""
Chat API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, Request
from typing import Dict, Any
from pydantic import BaseModel, Field
import uuid
from ...services.chat_service import chat_service
from ...services.nlp_processor import nlp_processor
from ...services.data_validator import APIException
from ...services.rate_limiter import rate_limiter
from ...config.settings import settings
from ...services.redis_service import redis_service
from fastapi import status


router = APIRouter()


class ChatMessageRequest(BaseModel):
    """
    Request model for sending a chat message
    """
    sessionId: str = Field(..., description="The ID of the current session")
    message: str = Field(..., min_length=1, max_length=1000, description="The message content from the user")
    timestamp: str = Field(..., description="The time the message was sent")


class ChatMessageResponse(BaseModel):
    """
    Response model for chat messages
    """
    messageId: str
    response: str
    status: str  # "success" or "error"
    timestamp: str
    nextAction: str = None


@router.post("/chat/send", response_model=ChatMessageResponse)
async def send_chat_message(request: ChatMessageRequest, http_request: Request):
    """
    Send a message to the chatbot and receive a response with rate limiting
    """
    # Get client IP for rate limiting
    client_ip = http_request.client.host if http_request.client else "unknown"
    
    # Enforce rate limiting (10 requests per minute per client)
    rate_limiter.enforce_rate_limit(client_ip, window_minutes=1, max_requests=10)
    
    try:
        # Validate the session
        session_data = chat_service.get_session(request.sessionId)
        if not session_data:
            raise APIException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                error_code="INVALID_SESSION",
                detail="Invalid or expired session"
            )
        
        # Verify the session is still active
        if not chat_service.validate_session(request.sessionId):
            raise APIException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                error_code="SESSION_EXPIRED",
                detail="Session has expired"
            )
        
        # Get the user's Xero access token from session
        xero_access_token = session_data.get("auth_token")
        if not xero_access_token:
            raise APIException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                error_code="MISSING_XERO_TOKEN",
                detail="Missing Xero access token"
            )
        
        # Add user message to the conversation
        user_message_id = chat_service.add_message(
            session_id=request.sessionId,
            sender_type="user",
            sender_id=session_data["user_id"],
            content=request.message,
            message_type="text"
        )
        
        if not user_message_id:
            raise APIException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                error_code="MESSAGE_ADD_FAILED",
                detail="Failed to add message to session"
            )
        
        # Process the message with the NLP processor
        processing_result = await nlp_processor.process_query(
            user_query=request.message,
            session_id=request.sessionId,
            user_id=session_data["user_id"],
            xero_access_token=xero_access_token
        )
        
        if not processing_result["success"]:
            raise APIException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                error_code="PROCESSING_ERROR",
                detail=f"Failed to process query: {processing_result.get('error', 'Unknown error')}"
            )
        
        # Add bot response to the conversation
        bot_message_id = chat_service.add_message(
            session_id=request.sessionId,
            sender_type="bot",
            sender_id="xero_chatbot",
            content=processing_result["response"],
            message_type="text"
        )
        
        if not bot_message_id:
            raise APIException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                error_code="MESSAGE_ADD_FAILED",
                detail="Failed to add bot response to session"
            )
        
        # Prepare response
        response = ChatMessageResponse(
            messageId=bot_message_id,
            response=processing_result["response"],
            status="success",
            timestamp=request.timestamp,  # In a real implementation, this would be the actual response time
            nextAction=processing_result.get("execution_path", [])[-1] if processing_result.get("execution_path") else None
        )
        
        return response
        
    except APIException:
        # Re-raise API exceptions with proper formatting
        raise
    except Exception as e:
        # Handle any other errors
        raise APIException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            error_code="INTERNAL_ERROR",
            detail=f"Internal error processing chat message: {str(e)}"
        )


@router.get("/session/context")
async def get_session_context(session_id: str):
    """
    Get the current conversation context for a session
    """
    try:
        session_data = chat_service.get_session(session_id)
        if not session_data:
            raise APIException(
                status_code=status.HTTP_404_NOT_FOUND,
                error_code="SESSION_NOT_FOUND",
                detail="Session not found"
            )
        
        context = session_data.get("conversation_context", {})
        last_activity = session_data.get("last_activity", "")
        
        # Calculate remaining TTL in hours
        ttl_seconds = redis_service.client.ttl(session_id)
        ttl_hours = max(0, ttl_seconds // 3600) if ttl_seconds > 0 else 0
        
        return {
            "sessionId": session_id,
            "lastActivity": last_activity,
            "context": context,
            "ttlHours": ttl_hours
        }
    except APIException:
        raise
    except Exception as e:
        raise APIException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            error_code="INTERNAL_ERROR",
            detail=f"Error retrieving session context: {str(e)}"
        )


@router.delete("/session/context")
async def clear_session_context(session_id: str):
    """
    Clear the conversation context for a session
    """
    try:
        session_data = chat_service.get_session(session_id)
        if not session_data:
            raise APIException(
                status_code=status.HTTP_404_NOT_FOUND,
                error_code="SESSION_NOT_FOUND",
                detail="Session not found"
            )
        
        # Clear only the conversation context, not the entire session
        session_data["conversation_context"] = {}
        success = redis_service.set_session_data(session_id, session_data)
        
        if not success:
            raise APIException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                error_code="CONTEXT_CLEAR_FAILED",
                detail="Failed to clear session context"
            )
        
        return {"message": "Session context cleared successfully"}
    except APIException:
        raise
    except Exception as e:
        raise APIException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            error_code="INTERNAL_ERROR",
            detail=f"Error clearing session context: {str(e)}"
        )


class AgentTaskRequest(BaseModel):
    """
    Request model for creating an agent task
    """
    sessionId: str = Field(..., description="The ID of the current session")
    agentType: str = Field(..., description="The type of specialized agent", 
                          enum=["invoice", "contact", "report", "account"])
    parameters: Dict[str, Any] = Field(..., description="The parameters for the agent task")


class AgentTaskResponse(BaseModel):
    """
    Response model for agent tasks
    """
    taskId: str
    status: str  # "pending", "in_progress", "completed", "failed"
    result: Dict[str, Any] = None
    errorMessage: str = None


@router.post("/agent/task", response_model=AgentTaskResponse)
async def create_agent_task(request: AgentTaskRequest, http_request: Request):
    """
    Creates a new task for a specialized agent to process with rate limiting
    """
    # Get client IP for rate limiting
    client_ip = http_request.client.host if http_request.client else "unknown"
    
    # Enforce stricter rate limiting for agent tasks (5 requests per minute per client)
    rate_limiter.enforce_rate_limit(client_ip, window_minutes=1, max_requests=5)
    
    try:
        # Validate the session
        session_data = chat_service.get_session(request.sessionId)
        if not session_data:
            raise APIException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                error_code="INVALID_SESSION",
                detail="Invalid or expired session"
            )
        
        # Verify the session is still active
        if not chat_service.validate_session(request.sessionId):
            raise APIException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                error_code="SESSION_EXPIRED",
                detail="Session has expired"
            )
        
        # Get the user's Xero access token from session
        xero_access_token = session_data.get("auth_token")
        if not xero_access_token:
            raise APIException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                error_code="MISSING_XERO_TOKEN",
                detail="Missing Xero access token"
            )
        
        # Generate a task ID
        task_id = f"task_{uuid.uuid4().hex[:12]}"
        
        # Add the task to the session's context or queue
        # In a real implementation, this would go into a task queue
        context_updates = {
            "last_agent_task": {
                "taskId": task_id,
                "agentType": request.agentType,
                "timestamp": datetime.utcnow().isoformat(),
                "status": "in_progress"
            }
        }
        
        chat_service.update_session_context(request.sessionId, context_updates)
        
        # Execute the agent task
        from ...services.agent_coordinator import agent_coordinator
        
        result = await agent_coordinator.execute_agent_task(
            xero_access_token, 
            request.agentType, 
            request.parameters
        )
        
        # Update the task status based on result
        status = "completed" if result["success"] else "failed"
        
        # Update session context with task result
        result_updates = {
            "last_agent_task": {
                "taskId": task_id,
                "agentType": request.agentType,
                "timestamp": datetime.utcnow().isoformat(),
                "status": status,
                "result": result
            }
        }
        
        chat_service.update_session_context(request.sessionId, result_updates)
        
        # Prepare response
        response = AgentTaskResponse(
            taskId=task_id,
            status=status,
            result=result if result["success"] else None,
            errorMessage=result.get("error") if not result["success"] else None
        )
        
        return response
        
    except APIException:
        # Re-raise API exceptions with proper formatting
        raise
    except Exception as e:
        # Handle any other errors
        raise APIException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            error_code="INTERNAL_ERROR",
            detail=f"Internal error processing agent task: {str(e)}"
        )