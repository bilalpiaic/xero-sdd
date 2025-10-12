# Implementation Plan: Simple Chatbot with JSON-RPC Integration for Xero Accounts MCP Server Tools

**Branch**: `002-add-that-jsonrpc` | **Date**: 2025-10-12 | **Spec**: [specs/002-add-that-jsonrpc/spec.md](spec.md)
**Input**: Feature specification from `/specs/002-add-that-jsonrpc/spec.md`

**Note**: This template is filled in by the `/sp.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

This feature implements a chatbot that connects to Xero Accounts via JSON-RPC protocol to enable business users to perform accounting tasks with structured, reliable data exchange. The solution leverages multiple specialized agents for handling complex accounting tasks and includes proper error handling, data validation, and security measures.

## Technical Context

**Language/Version**: Python 3.11, TypeScript/JavaScript for frontend  
**Primary Dependencies**: FastAPI (backend), NextJS (frontend), OpenAI SDK, Xero Python SDK, JSON-RPC libraries  
**Storage**: Session data and conversation context in encrypted format (PostgreSQL or similar)  
**Testing**: pytest for backend, Jest for frontend, integration tests with Xero API mocks  
**Target Platform**: Web application (Linux server deployment)  
**Performance Goals**: Response time <3 seconds for 95% of simple queries under 10 concurrent users, 90% success rate for JSON-RPC requests under normal load conditions (up to 50 concurrent requests), <500ms for internal service calls  
**Constraints**: Must support OAuth 2.0 authentication, JSON-RPC protocol, 30-second timeout for requests, secure credential storage  
**Scale/Scope**: Support for multiple concurrent users, conversation context retention for 24 hours of inactivity

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

Based on the Simple Chatbot Xero Integration Constitution:

- ✅ API-First Design: All features will implement well-defined API contracts (JSON-RPC protocol)
- ✅ Secure Integration: OAuth 2.0 authentication and encryption for sensitive data required
- ✅ Test-First (NON-NEGOTIABLE): TDD approach enforced with pytest and Jest unit/integration tests
- ✅ Observability: Structured logging, metrics collection, and tracing for debuggability
- ✅ MCP Server Protocol Compliance: JSON-RPC protocol compliance for communication with Xero
- ✅ User Experience Centricity: Focus on helpful, concise, accessible chatbot responses

*Re-evaluation after Phase 1 design:*
- ✅ All constitution principles continue to be satisfied
- ✅ Multi-agent architecture implemented with LangGraph for better task handling
- ✅ Security measures (JWT, encryption, OAuth 2.0 with PKCE) properly designed
- ✅ Proper observability with structured logging and metrics built into architecture
- ✅ User experience enhanced with frontend animations using Framer Motion

## Project Structure

### Documentation (this feature)

```
specs/002-add-that-jsonrpc/
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output (/sp.plan command)
├── data-model.md        # Phase 1 output (/sp.plan command)
├── quickstart.md        # Phase 1 output (/sp.plan command)
├── contracts/           # Phase 1 output (/sp.plan command)
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root)

```
backend/
├── src/
│   ├── models/
│   │   ├── user_session.py
│   │   ├── xero_data.py
│   │   ├── chat_message.py
│   │   ├── agent_task.py
│   │   ├── jsonrpc_request.py
│   │   └── jsonrpc_response.py
│   ├── services/
│   │   ├── xero_integration.py
│   │   ├── jsonrpc_handler.py
│   │   ├── nlp_processor.py
│   │   ├── authentication.py
│   │   └── data_validator.py
│   └── api/
│       ├── endpoints/
│       │   ├── chat.py
│       │   ├── xero.py
│       │   └── auth.py
│       └── main.py
└── tests/
    ├── unit/
    ├── integration/
    └── contract/

frontend/
├── src/
│   ├── components/
│   │   ├── ChatInterface.tsx
│   │   ├── MessageBubble.tsx
│   │   └── AnimatedLoading.tsx
│   ├── pages/
│   │   ├── index.tsx
│   │   └── chat.tsx
│   └── services/
│       ├── apiClient.ts
│       └── authService.ts
├── public/
└── tests/
    ├── unit/
    └── integration/

contracts/
├── xero_integration.jsonrpc.yaml
├── chatbot_api.json
└── authentication_api.json
```

**Structure Decision**: Web application with separate backend (FastAPI) and frontend (NextJS) to allow independent development, testing, and scaling. JSON-RPC contracts defined separately for clear interface boundaries.

## Complexity Tracking

*Fill ONLY if Constitution Check has violations that must be justified*

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| [None] | [No violations identified] | [All constitution principles satisfied] |
