# Data Model: Simple Chatbot with JSON-RPC Integration for Xero Accounts MCP Server Tools

**Feature**: Simple Chatbot with JSON-RPC Integration for Xero Accounts MCP Server Tools  
**Date**: 2025-10-12  
**Status**: Completed

## Overview

This document defines the data model for the chatbot system, representing the core entities and their relationships based on the feature specification requirements.

## Core Entities

### 1. UserSession
Represents an active conversation with the chatbot, containing context, authentication tokens, and conversation history.

**Attributes**:
- `session_id` (string, required): Unique identifier for the session
- `user_id` (string, required): Reference to the authenticated user
- `created_at` (datetime, required): Timestamp when session started
- `last_activity_at` (datetime, required): Timestamp of last activity
- `authentication_token` (string, required): OAuth 2.0 token for Xero API access
- `conversation_context` (object, required): JSON object storing conversation context
- `is_active` (boolean, required): Whether the session is currently active

**Validation Rules**:
- Session expires after 24 hours of inactivity
- Authentication token must be valid for Xero API
- Conversation context size limited to 10MB

**State Transitions**:
- `created` → `active` when user starts interaction
- `active` → `inactive` after 24 hours of inactivity
- `inactive` → `expired` after 7 days of inactivity

### 2. XeroData
Represents data retrieved from Xero API (contacts, invoices, transactions, reports, accounts).

**Attributes**:
- `data_id` (string, required): Unique identifier for the Xero data
- `data_type` (string, required): Type of data (contact, invoice, transaction, report, account)
- `xero_id` (string, required): The ID of the data in Xero API
- `raw_data` (object, required): The raw data from Xero API
- `normalized_data` (object, required): Normalized representation of Xero data
- `last_synced_at` (datetime, required): Timestamp when data was last updated
- `owner_user_id` (string, required): Reference to the user who owns this data

**Validation Rules**:
- Data must conform to Xero API schema
- Sensitive fields must be encrypted
- Data must be refreshed within 1 hour for accuracy

**State Transitions**:
- `syncing` → `synced` when data is successfully retrieved from Xero
- `synced` → `outdated` after 1 hour
- `outdated` → `syncing` when refresh is requested

### 3. ChatMessage
Represents a single message in the conversation between user and bot, including content, timestamp, and metadata.

**Attributes**:
- `message_id` (string, required): Unique identifier for the message
- `session_id` (string, required): Reference to the session this message belongs to
- `sender_type` (string, required): "user" or "bot"
- `sender_id` (string, required): ID of the sender (user_id or bot_id)
- `content` (string, required): The text content of the message
- `timestamp` (datetime, required): When the message was sent
- `message_type` (string, required): "text", "command", "system", etc.
- `processed_status` (string, required): "pending", "processing", "completed", "error"

**Validation Rules**:
- Content must be between 1 and 1000 characters
- Session must be active when message is created
- Timestamp must be current or past

**State Transitions**:
- `pending` → `processing` when AI processes the message
- `processing` → `completed` when processing succeeds
- `processing` → `error` when processing fails

### 4. AgentTask
Represents a specific task assigned to a specialized agent, containing the required parameters and expected output.

**Attributes**:
- `task_id` (string, required): Unique identifier for the task
- `session_id` (string, required): Reference to the session this task belongs to
- `agent_type` (string, required): Type of specialized agent (invoice, contact, report, etc.)
- `task_parameters` (object, required): Parameters for the task
- `status` (string, required): "pending", "in_progress", "completed", "failed"
- `created_at` (datetime, required): When the task was created
- `completed_at` (datetime, optional): When the task was completed
- `result` (object, optional): Result of the task execution
- `error_message` (string, optional): Error details if task failed

**Validation Rules**:
- Agent type must be a valid and registered agent type
- Task parameters must conform to agent-specific schema
- Result must conform to expected schema if task completed successfully

**State Transitions**:
- `pending` → `in_progress` when agent starts processing
- `in_progress` → `completed` when agent finishes successfully
- `in_progress` → `failed` when agent processing fails

### 5. JSONRPCRequest
Represents a structured request following the JSON-RPC protocol format for communication with Xero.

**Attributes**:
- `request_id` (string, required): Unique identifier for the request
- `method` (string, required): The method name as per Xero API
- `params` (object, required): The parameters for the method
- `xero_access_token` (string, required): The token to access Xero API
- `timestamp` (datetime, required): When the request was created
- `status` (string, required): "pending", "sent", "received", "failed"
- `response_expected` (boolean, required): Whether a response is expected

**Validation Rules**:
- Method must be a valid Xero API method
- Params must conform to the method's required schema
- Request must timeout after 30 seconds

**State Transitions**:
- `pending` → `sent` when request is sent to Xero
- `sent` → `received` when response is received
- `sent` → `failed` when timeout or error occurs

### 6. JSONRPCResponse
Represents a structured response following the JSON-RPC protocol format received from Xero.

**Attributes**:
- `response_id` (string, required): Unique identifier for the response
- `request_id` (string, required): Reference to the original request
- `result` (object, optional): The result from Xero API if successful
- `error` (object, optional): Error information if the request failed
- `timestamp` (datetime, required): When the response was received
- `status` (string, required): "success", "error", "timeout"

**Validation Rules**:
- Either result or error must be present (not both)
- Must correspond to a valid sent request
- Should arrive within 30-second timeout period

## Relationships

```
UserSession (1) ←→ (N) ChatMessage
UserSession (1) ←→ (N) AgentTask
UserSession (1) ←→ (N) JSONRPCRequest
XeroData (1) ←→ (N) ChatMessage (via context)
AgentTask (1) ←→ (1) JSONRPCRequest (for some tasks)
JSONRPCRequest (1) ←→ (1) JSONRPCResponse
```

## Data Validation

All data exchanges must be validated against predefined schemas as specified in FR-011 of the feature specification. The system must validate all data exchanged via JSON-RPC against predefined schemas.

## Security Considerations

- All financial data must be encrypted at rest and in transit (FR-016)
- Authentication tokens must be securely stored
- Sensitive fields in XeroData must be handled according to security requirements
- Session data must be cleared after 24 hours of inactivity (FR-018)