---
description: "Task list for Simple Chatbot with JSON-RPC Integration for Xero Accounts MCP Server Tools"
---

# Tasks: Simple Chatbot with JSON-RPC Integration for Xero Accounts MCP Server Tools

**Input**: Design documents from `/specs/002-add-that-jsonrpc/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: The feature specification includes Test-First (NON-NEGOTIABLE) principle which requires TDD approach with comprehensive testing.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`
- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions
- **Web app**: `backend/src/`, `frontend/src/`

<!-- 
  ============================================================================
  IMPORTANT: The tasks below are the actual generated tasks for the feature.
  ============================================================================ -->

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [X] T001 Create project structure with backend/ and frontend/ directories
- [X] T002 [P] Initialize Python project with FastAPI dependencies in backend/
- [X] T003 [P] Initialize NextJS project with TypeScript in frontend/
- [X] T004 [P] Configure linting and formatting tools (backend and frontend)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

### Database & Session Management Setup
- [X] T005 Setup Redis for session management with 24-hour TTL configuration
- [X] T006 Setup PostgreSQL with encrypted data storage for persistent data
- [X] T007 Create base database models following data-model.md specifications

### Security & Authentication Framework
- [X] T008 [P] Implement OAuth 2.0 with PKCE flow for Xero integration in backend
- [ ] T009 [P] Implement JWT-based session management in backend
- [ ] T010 [P] Implement data encryption at rest and in transit (FR-016)

### Core Services & Libraries
- [ ] T011 [P] Install and configure jsonrpcserver/jsonrpcclient libraries for JSON-RPC communication
- [ ] T011a [P] Implement JSON-RPC 2.0 specification validation middleware
- [ ] T011b Create test suite for JSON-RPC compliance validation
- [ ] T012 [P] Install and configure Xero Python SDK
- [ ] T013 [P] Install and configure OpenAI SDK and LangGraph for multi-agent system
- [ ] T014 [P] Setup structured logging and metrics collection infrastructure
- [ ] T015 Configure error handling and circuit breaker pattern for Xero API calls

### Base API Structure
- [ ] T016 Create base API structure with authentication middleware in backend
- [ ] T017 Setup environment configuration management with secure credential handling
- [ ] T017a [P] Create comprehensive test suite framework with pytest and Jest for all components
- [ ] T017b [P] Implement contract testing framework for API validation
- [ ] T017c Setup test coverage requirements (>90% for all components)
- [ ] T018 Setup API response validation against schemas (FR-011)

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Chat with Xero Assistant via JSON-RPC (Priority: P1) 🎯 MVP

**Goal**: Enable basic chat functionality that connects to Xero via JSON-RPC to perform simple accounting queries

**Independent Test**: The chatbot should be able to send and receive structured data via JSON-RPC to perform simple accounting queries (like "What was my revenue last month?") and provide accurate information.

### Tests for User Story 1 (TDD approach) ⚠️

**NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [ ] T019 [P] [US1] Contract test for chat endpoint in backend/tests/contract/test_chat.py
- [ ] T020 [P] [US1] Integration test for simple accounting queries in backend/tests/integration/test_xero_queries.py
- [ ] T021 [P] [US1] Unit test for JSON-RPC request handling in backend/tests/unit/test_jsonrpc.py

### Implementation for User Story 1

#### Backend Models
- [ ] T022 [P] [US1] Create UserSession model in backend/src/models/user_session.py (from data-model.md)
- [ ] T023 [P] [US1] Create ChatMessage model in backend/src/models/chat_message.py (from data-model.md)
- [ ] T024 [P] [US1] Create JSONRPCRequest model in backend/src/models/jsonrpc_request.py (from data-model.md)
- [ ] T025 [P] [US1] Create JSONRPCResponse model in backend/src/models/jsonrpc_response.py (from data-model.md)
- [ ] T026 [P] [US1] Create XeroData model in backend/src/models/xero_data.py (from data-model.md)

#### Backend Services
- [ ] T027 [US1] Implement JSON-RPC handler service in backend/src/services/jsonrpc_handler.py (FR-001)
- [ ] T028 [P] [US1] Implement Xero integration service in backend/src/services/xero_integration.py (FR-002, FR-012)
- [ ] T029 [P] [US1] Implement authentication service in backend/src/services/authentication.py (FR-002)
- [ ] T030 [P] [US1] Implement data validation service in backend/src/services/data_validator.py (FR-011)
- [ ] T031 [P] [US1] Implement NLP processor service in backend/src/services/nlp_processor.py (FR-003)

#### Backend API Endpoints
- [ ] T032 [US1] Implement chat endpoint in backend/src/api/endpoints/chat.py (handles accounting queries)
- [ ] T033 [US1] Implement Xero authentication endpoint in backend/src/api/endpoints/auth.py (FR-002)
- [ ] T034 [US1] Implement session management endpoint in backend/src/api/endpoints/chat.py (FR-009)

#### Frontend Components
- [ ] T035 [P] [US1] Create ChatInterface component in frontend/src/components/ChatInterface.tsx
- [ ] T036 [P] [US1] Create MessageBubble component in frontend/src/components/MessageBubble.tsx
- [ ] T037 [US1] Create chat page in frontend/src/pages/chat.tsx (with simple accounting query interface)
- [ ] T038 [P] [US1] Create API client service in frontend/src/services/apiClient.ts

#### Integration & Error Handling
- [ ] T039 [US1] Add JSON-RPC error handling with user-friendly messages (FR-013, FR-014)
- [ ] T040 [US1] Implement 30-second timeout for JSON-RPC requests (FR-017)
- [ ] T041 [US1] Add conversation context maintenance (FR-009)

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Multi-Agent Task Completion via JSON-RPC (Priority: P2)

**Goal**: Enable the chatbot to leverage multiple specialized agents communicating via JSON-RPC for complex accounting tasks

**Independent Test**: Complex requests like "Prepare my monthly financial report" should be broken down into subtasks and completed using multiple specialized agents communicating via JSON-RPC.

### Tests for User Story 2 (TDD approach) ⚠️

- [ ] T042 [P] [US2] Contract test for multi-agent endpoint in backend/tests/contract/test_agents.py
- [ ] T043 [P] [US2] Integration test for multi-agent task completion in backend/tests/integration/test_agents.py

### Implementation for User Story 2

#### Backend Models
- [ ] T044 [P] [US2] Create AgentTask model in backend/src/models/agent_task.py (from data-model.md)

#### Backend Services
- [ ] T045 [US2] Implement multi-agent coordination service using LangGraph in backend/src/services/agent_coordinator.py (FR-006)
- [ ] T046 [P] [US2] Create invoice-specific agent in backend/src/services/agents/invoice_agent.py
- [ ] T047 [P] [US2] Create contact-specific agent in backend/src/services/agents/contact_agent.py
- [ ] T048 [P] [US2] Create report-specific agent in backend/src/services/agents/report_agent.py
- [ ] T049 [P] [US2] Create account-specific agent in backend/src/services/agents/account_agent.py

#### Backend API Endpoints
- [ ] T050 [US2] Implement agent task endpoint in backend/src/api/endpoints/agent_task.py

#### Frontend Components
- [ ] T051 [US2] Enhance ChatInterface for multi-agent interaction in frontend/src/components/ChatInterface.tsx
- [ ] T052 [P] [US2] Create AgentTask status component in frontend/src/components/AgentTaskStatus.tsx

#### Integration & Error Handling
- [ ] T053 [US2] Add retry mechanism with exponential backoff for authentication failures (FR-015)
- [ ] T054 [US2] Implement complex task breakdown and coordination using agents

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Structured Data Validation (Priority: P3)

**Goal**: Ensure all data exchanges through JSON-RPC are validated according to predefined schemas

**Independent Test**: All data transmitted via JSON-RPC is validated according to predefined schemas before processing.

### Tests for User Story 3 (TDD approach) ⚠️

- [ ] T055 [P] [US3] Contract test for data validation endpoints in backend/tests/contract/test_validation.py
- [ ] T056 [P] [US3] Integration test for JSON-RPC data validation in backend/tests/integration/test_validation.py

### Implementation for User Story 3

#### Backend Services
- [ ] T057 [US3] Enhance data validation service with schema validation in backend/src/services/data_validator.py (FR-011)
- [ ] T058 [US3] Add validation for all JSON-RPC requests and responses in backend/src/services/jsonrpc_handler.py
- [ ] T059 [US3] Implement schema management for Xero API data in backend/src/services/xero_integration.py
- [ ] T060 [US3] Add comprehensive input sanitization in backend/src/services/nlp_processor.py

#### Backend API Endpoints
- [ ] T061 [US3] Add validation endpoints for schema testing in backend/src/api/endpoints/validation.py

#### Frontend Components
- [ ] T062 [US3] Add client-side validation feedback in frontend/src/components/ChatInterface.tsx

#### Security & Compliance
- [ ] T063 [US3] Add audit logging for all data exchanges (FR-010)
- [ ] T064 [US3] Implement session cleanup after 24 hours of inactivity (FR-018)

**Checkpoint**: All user stories should now be independently functional

---

[Additional user story phases would continue following the same pattern]

---

## Phase N: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [ ] T065 [P] Documentation updates in frontend/public/docs/ and backend/docs/
- [ ] T066 Code cleanup and refactoring across all components
- [ ] T067 Performance optimization across all stories (3-second response time target)
- [ ] T067a [P] Add performance tests for all requirements (FR-004, SC-004)
- [ ] T067b Add security tests for all authentication and data handling components
- [ ] T067c Implement compliance tests for JSON-RPC protocol adherence
- [ ] T068 [P] Additional unit tests in backend/tests/unit/ and frontend/tests/unit/
- [ ] T069 Security hardening and penetration testing checklist
- [ ] T069a Run JSON-RPC protocol compliance tests with mock Xero server
- [ ] T069b Validate all JSON-RPC communication follows MCP server protocol specifications
- [ ] T070 Run quickstart.md validation to ensure setup works end-to-end

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User stories can then proceed in priority order (P1 → P2 → P3)
- **Polish (Final Phase)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - Builds on US1's foundational components
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - Works with all existing components

### Within Each User Story

- Tests (if included) MUST be written and FAIL before implementation
- Models before services
- Services before endpoints
- Core implementation before integration
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel (within Phase 2)
- Once Foundational phase completes, different user stories should be worked on sequentially by priority
- All tests for a user story marked [P] can run in parallel
- Models within a story marked [P] can run in parallel
- Services within a story marked [P] can run in parallel

---

## Parallel Example: User Story 1

```bash
# Launch all tests for User Story 1 together (TDD approach):
T019: Contract test for chat endpoint in backend/tests/contract/test_chat.py
T020: Integration test for simple accounting queries in backend/tests/integration/test_xero_queries.py
T021: Unit test for JSON-RPC request handling in backend/tests/unit/test_jsonrpc.py

# Launch all models for User Story 1 together:
T022: Create UserSession model in backend/src/models/user_session.py
T023: Create ChatMessage model in backend/src/models/chat_message.py
T024: Create JSONRPCRequest model in backend/src/models/jsonrpc_request.py
T025: Create JSONRPCResponse model in backend/src/models/jsonrpc_response.py
T026: Create XeroData model in backend/src/models/xero_data.py
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1 (the core chat functionality)
4. **STOP and TEST**: Verify the chatbot can perform simple accounting queries via JSON-RPC
5. Deploy/demo if ready

### Incremental Delivery

1. Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 → Test independently → Deploy/Demo
4. Add User Story 3 → Test independently → Deploy/Demo
5. Each story adds value without breaking previous stories

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Verify tests fail before implementing (TDD approach)
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence