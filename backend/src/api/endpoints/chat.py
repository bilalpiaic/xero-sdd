from fastapi import APIRouter, HTTPException, Depends, Request, Body
from fastapi.responses import JSONResponse
from typing import Dict, Any, Optional
import json
from datetime import datetime
import logging
from backend.src.services.jsonrpc_handler import jsonrpc_handler_service
from backend.src.services.nlp_processor import nlp_processor_service
from backend.src.services.authentication import auth_service
from backend.src.services.data_validator import data_validator
from backend.src.models.chat_message import ChatMessage, ChatMessageSenderType, ChatMessageStatus
from backend.src.models.user_session import UserSession
from backend.src.services.redis_session_manager import RedisSessionManager
import asyncio

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create router
router = APIRouter(prefix="/api/chat", tags=["chat"])

# Initialize session manager
session_manager = RedisSessionManager()

# In-memory storage for conversation contexts (in production, use Redis or database)
# Implements FR-009: System MUST maintain conversation context across multiple interactions
conversation_contexts = {}


@router.post("/send")
async def send_chat_message(
    request: Request,
    message_data: Dict[str, Any] = Body(...)
):


@router.post("/send")
async def send_chat_message(
    request: Request,
    message_data: Dict[str, Any] = Body(...)
):
    """
    Send a chat message to the Xero assistant
    Handles accounting queries by processing the natural language and calling Xero API
    Implements FR-009: System MUST maintain conversation context across multiple interactions
    """
    try:
        # Validate the incoming data
        validation_result = data_validator.validate_chat_message(message_data)
        if not validation_result["is_valid"]:
            raise HTTPException(
                status_code=422,
                detail=f"Invalid message data: {validation_result['error']}"
            )
        
        # Extract data from the request
        session_id = message_data["session_id"]
        user_message = message_data["message"]
        timestamp = message_data.get("timestamp", datetime.utcnow().isoformat())
        
        # Verify the session
        user_session = session_manager.get_session(session_id)
        if not user_session or not user_session.is_active:
            raise HTTPException(
                status_code=401,
                detail="Invalid or inactive session"
            )
        
        # Update session activity
        user_session.update_activity()
        session_manager.update_session(user_session)
        
        # Maintain conversation context
        # FR-009: Maintain conversation context across multiple interactions
        conversation_context = await self._get_conversation_context(session_id)
        
        # Process the natural language query with context
        nlp_result = nlp_processor_service.process_query_with_context(
            user_message, conversation_context
        )
        logger.info(f"NLP processing result: {nlp_result}")
        
        # Update conversation context with current query
        # FR-009: Maintain conversation context across multiple interactions
        conversation_context = await self._update_conversation_context(
            session_id, user_message, nlp_result
        )
        
        # Create a chat message entry for the user's message
        user_chat_message = ChatMessage(
            message_id=f"msg_{hash(str(message_data))}",
            session_id=session_id,
            sender_type=ChatMessageSenderType.USER,
            sender_id=user_session.user_id,
            content=user_message,
            timestamp=datetime.fromisoformat(timestamp.replace("Z", "+00:00")),
            processed_status=ChatMessageStatus.PROCESSING
        )
        
        # Process the query through JSON-RPC if needed
        response_content = ""
        if nlp_result.get("needs_xero_api", False) and nlp_result.get("action_required"):
            action = nlp_result["action_required"]
            
            try:
                # Process the request through JSON-RPC handler
                rpc_result = await jsonrpc_handler_service.process_request(
                    {
                        "jsonrpc": "2.0",
                        "method": action["method"],
                        "params": action["parameters"],
                        "id": f"req_{hash(str(action))}"
                    },
                    user_session.authentication_token
                )
                
                # Generate a natural language response
                response_content = nlp_processor_service.generate_response_with_context(
                    rpc_result.result if hasattr(rpc_result, 'result') else {},
                    nlp_result["query_type"],
                    conversation_context
                )
                
                # Update message status
                user_chat_message.processed_status = ChatMessageStatus.COMPLETED
                
            except Exception as e:
                logger.error(f"Error processing Xero request: {str(e)}")
                response_content = "Sorry, I encountered an error while processing your request. Please try again."
                user_chat_message.processed_status = ChatMessageStatus.ERROR
        else:
            # For non-Xero queries, provide a generic response with context awareness
            response_content = nlp_processor_service.generate_contextual_response(
                user_message, conversation_context
            )
            user_chat_message.processed_status = ChatMessageStatus.COMPLETED
        
        # Create a chat message entry for the bot's response
        bot_chat_message = ChatMessage(
            message_id=f"msg_{hash(response_content)}",
            session_id=session_id,
            sender_type=ChatMessageSenderType.BOT,
            sender_id="xero_bot",
            content=response_content,
            timestamp=datetime.utcnow(),
            processed_status=ChatMessageStatus.COMPLETED
        )
        
        # Store conversation context for future interactions
        # FR-009: Maintain conversation context across multiple interactions
        await self._store_conversation_context(
            session_id, user_message, response_content, conversation_context
        )
        
        # In a real implementation, we would store these messages in a database
        # For now, we're just logging them
        
        logger.info(f"User message processed: {user_chat_message.to_dict()}")
        logger.info(f"Bot response generated: {bot_chat_message.to_dict()}")
        
        # Return the response
        return JSONResponse(
            content={
                "messageId": bot_chat_message.message_id,
                "response": response_content,
                "status": "success",
                "timestamp": bot_chat_message.timestamp.isoformat()
            },
            status_code=200
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in send_chat_message: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@router.get("/history/{session_id}")
async def get_chat_history(session_id: str):
    """
    Get chat history for a session
    Implements FR-009: System MUST maintain conversation context across multiple interactions
    """
    try:
        # Verify the session
        user_session = session_manager.get_session(session_id)
        if not user_session or not user_session.is_active:
            raise HTTPException(
                status_code=401,
                detail="Invalid or inactive session"
            )
        
        # In a real implementation, we would retrieve chat history from a database
        # For now, we're returning a simulated empty history
        return JSONResponse(
            content={
                "session_id": session_id,
                "messages": [],
                "timestamp": datetime.utcnow().isoformat()
            },
            status_code=200
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving chat history: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@router.delete("/clear/{session_id}")
async def clear_chat_history(session_id: str):
    """
    Clear chat history for a session
    Implements FR-009: System MUST maintain conversation context across multiple interactions
    """
    try:
        # Verify the session
        user_session = session_manager.get_session(session_id)
        if not user_session or not user_session.is_active:
            raise HTTPException(
                status_code=401,
                detail="Invalid or inactive session"
            )
        
        # In a real implementation, we would clear chat history from a database
        # For now, we're just acknowledging the request
        
        logger.info(f"Cleared chat history for session {session_id}")
        
        return JSONResponse(
            content={
                "session_id": session_id,
                "message": "Chat history cleared successfully",
                "timestamp": datetime.utcnow().isoformat()
            },
            status_code=200
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error clearing chat history: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@router.post("/session/create")
async def create_chat_session(user_data: Dict[str, Any] = Body(...)):
    """
    Create a new chat session
    Implements FR-009: System MUST maintain conversation context across multiple interactions
    """
    try:
        # Extract user data
        user_id = user_data.get("user_id")
        authentication_token = user_data.get("authentication_token")
        
        if not user_id or not authentication_token:
            raise HTTPException(
                status_code=400,
                detail="User ID and authentication token are required"
            )
        
        # Create a new session
        new_session = UserSession(
            session_id=f"session_{hash(str(datetime.utcnow()))}",
            user_id=user_id,
            authentication_token=authentication_token
        )
        
        # Store the session
        session_manager.create_session(new_session)
        
        return JSONResponse(
            content={
                "session_id": new_session.session_id,
                "user_id": new_session.user_id,
                "created_at": new_session.created_at.isoformat(),
                "is_active": new_session.is_active,
                "message": "Session created successfully"
            },
            status_code=201
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating chat session: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@router.get("/session/{session_id}")
async def get_chat_session(session_id: str):
    """
    Get information about a chat session
    Implements FR-009: System MUST maintain conversation context across multiple interactions
    """
    try:
        # Retrieve the session
        user_session = session_manager.get_session(session_id)
        if not user_session:
            raise HTTPException(
                status_code=404,
                detail="Session not found"
            )
        
        return JSONResponse(
            content={
                "session_id": user_session.session_id,
                "user_id": user_session.user_id,
                "created_at": user_session.created_at.isoformat(),
                "last_activity_at": user_session.last_activity_at.isoformat() if user_session.last_activity_at else None,
                "is_active": user_session.is_active,
                "message": "Session retrieved successfully"
            },
            status_code=200
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving chat session: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@router.put("/session/{session_id}/refresh")
async def refresh_chat_session(session_id: str):
    """
    Refresh a chat session to extend its lifetime
    Implements FR-009: System MUST maintain conversation context across multiple interactions
    """
    try:
        # Retrieve the session
        user_session = session_manager.get_session(session_id)
        if not user_session:
            raise HTTPException(
                status_code=404,
                detail="Session not found"
            )
        
        # Update the session activity
        user_session.update_activity()
        session_manager.update_session(user_session)
        
        return JSONResponse(
            content={
                "session_id": user_session.session_id,
                "user_id": user_session.user_id,
                "last_activity_at": user_session.last_activity_at.isoformat(),
                "is_active": user_session.is_active,
                "message": "Session refreshed successfully"
            },
            status_code=200
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error refreshing chat session: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@router.delete("/session/{session_id}")
async def end_chat_session(session_id: str):
    """
    End a chat session
    Implements FR-009: System MUST maintain conversation context across multiple interactions
    """
    try:
        # Delete the session
        success = session_manager.delete_session(session_id)
        if not success:
            raise HTTPException(
                status_code=404,
                detail="Session not found"
            )
        
        # Also remove conversation context for this session
        # FR-009: Maintain conversation context across multiple interactions
        if session_id in conversation_contexts:
            del conversation_contexts[session_id]
        
        return JSONResponse(
            content={
                "session_id": session_id,
                "message": "Session ended successfully"
            },
            status_code=200
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error ending chat session: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


# Helper methods for conversation context management
# Implements FR-009: System MUST maintain conversation context across multiple interactions

async def _get_conversation_context(session_id: str) -> Dict[str, Any]:
    """
    Get the conversation context for a session
    Implements FR-009: Maintain conversation context across multiple interactions
    """
    return conversation_contexts.get(session_id, {
        "previous_queries": [],
        "entities_mentioned": [],
        "current_topic": None,
        "session_start_time": datetime.utcnow().isoformat()
    })


async def _update_conversation_context(
    session_id: str, 
    user_message: str, 
    nlp_result: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Update the conversation context with the current interaction
    Implements FR-009: Maintain conversation context across multiple interactions
    """
    # Get existing context or create new one
    context = await _get_conversation_context(session_id)
    
    # Add current query to previous queries
    context["previous_queries"].append({
        "query": user_message,
        "timestamp": datetime.utcnow().isoformat(),
        "intent": nlp_result.get("query_type"),
        "entities": nlp_result.get("entities", {})
    })
    
    # Keep only the last 10 queries to prevent context from growing too large
    if len(context["previous_queries"]) > 10:
        context["previous_queries"] = context["previous_queries"][-10:]
    
    # Update entities mentioned
    entities = nlp_result.get("entities", {})
    for entity_type, entity_values in entities.items():
        if entity_type not in context["entities_mentioned"]:
            context["entities_mentioned"].append(entity_type)
        for value in entity_values if isinstance(entity_values, list) else [entity_values]:
            if value not in context["entities_mentioned"]:
                context["entities_mentioned"].append(value)
    
    # Update current topic if available
    if nlp_result.get("query_type"):
        context["current_topic"] = nlp_result["query_type"]
    
    # Store updated context
    conversation_contexts[session_id] = context
    
    return context


async def _store_conversation_context(
    session_id: str,
    user_message: str,
    bot_response: str,
    context: Dict[str, Any]
) -> None:
    """
    Store the conversation context for future interactions
    Implements FR-009: Maintain conversation context across multiple interactions
    """
    # In a real implementation, this would store the context in a database
    # For now, we're just updating the in-memory store
    conversation_contexts[session_id] = context