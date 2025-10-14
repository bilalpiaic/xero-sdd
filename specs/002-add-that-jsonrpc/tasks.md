---
description: "Task list for Simple Chatbot with JSON-RPC Integration for Xero Accounts MCP Server Tools"
---

# Tasks: Simple Chatbot with JSON-RPC Integration for Xero Accounts MCP Server Tools

**Input**: Design documents from `/specs/002-add-that-jsonrpc/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: The constitution requires a TDD approach with pytest and Jest unit/integration tests - these will be included in the tasks below.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`
- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions
- **Web app**: `backend/src/`, `frontend/src/`
- Paths shown follow the structure defined in plan.md

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [X] T001 Create project structure per implementation plan in backend/ and frontend/
- [X] T002 Initialize Python project with FastAPI dependencies in backend/pyproject.toml
- [X] T003 [P] Configure linting and formatting tools (ruff, black) in backend/
- [X] T004 Initialize TypeScript/JavaScript project with NextJS dependencies in frontend/package.json
- [X] T005 [P] Configure linting and formatting tools (ESLint, Prettier) in frontend/

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T006 Setup database schema and migrations framework in backend/
- [X] T007 [P] Implement authentication/authorization framework using OAuth 2.0 with PKCE in backend/src/services/authentication.py
- [X] T008 [P] Setup API routing and middleware structure in backend/src/api/main.py
- [X] T009 Create base models/entities that all stories depend on in backend/src/models/
- [X] T010 Configure error handling and logging infrastructure in backend/src/services/data_validator.py
- [X] T011 Setup environment configuration management in backend/src/config/
- [X] T012 [P] Setup Redis for session management in backend/src/services/
- [X] T013 [P] Implement JSON-RPC protocol handler in backend/src/services/jsonrpc_handler.py
- [X] T014 [P] Implement JSON-RPC request/response models in backend/src/models/jsonrpc_request.py and backend/src/models/jsonrpc_response.py
- [X] T015 Setup Xero OAuth credentials management in backend/src/services/xero_integration.py
- [X] T016 [P] Initialize LangGraph multi-agent framework in backend/src/services/nlp_processor.py
- [X] T017 Setup frontend API client service in frontend/src/services/apiClient.ts

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Chat with Xero Assistant via JSON-RPC (Priority: P1) 🎯 MVP

**Goal**: Enable users to interact with a chatbot that connects to Xero via JSON-RPC protocol to perform simple accounting queries like retrieving accounts payable, creating invoices, etc.

**Independent Test**: The chatbot should be able to send and receive structured data via JSON-RPC to perform simple accounting queries (like "What was my revenue last month?") and provide accurate information.

### Tests for User Story 1 (Required by Constitution) ⚠️

**NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T018 [P] [US1] Contract test for chat API endpoint in backend/tests/contract/test_chat_api.py
- [X] T019 [P] [US1] Contract test for Xero connection validation endpoint in backend/tests/contract/test_xero_api.py
- [X] T020 [P] [US1] Integration test for chat user journey in backend/tests/integration/test_chat_journey.py
- [X] T021 [P] [US1] Unit test for JSONRPC request/response handling in backend/tests/unit/test_jsonrpc_handler.py
- [X] T022 [US1] Integration test for Xero authentication flow in backend/tests/integration/test_auth.py
- [X] T023 [P] [US1] Frontend integration test for chat interface in frontend/tests/integration/test_chatInterface.ts

### Implementation for User Story 1

- [X] T024 [P] [US1] Create UserSession model in backend/src/models/user_session.py
- [X] T025 [P] [US1] Create XeroData model in backend/src/models/xero_data.py
- [X] T026 [P] [US1] Create ChatMessage model in backend/src/models/chat_message.py
- [X] T027 [US1] Implement chat session service in backend/src/services/chat_service.py
- [X] T028 [US1] Implement Xero data retrieval service in backend/src/services/xero_integration.py
- [X] T029 [US1] Implement chat message processing in backend/src/services/nlp_processor.py
- [X] T030 [US1] Implement chat endpoint in backend/src/api/endpoints/chat.py
- [X] T031 [US1] Implement Xero validation endpoint in backend/src/api/endpoints/xero.py
- [X] T032 [US1] Implement authentication callback endpoint in backend/src/api/endpoints/auth.py
- [X] T033 [US1] Add validation and error handling for chat functionality
- [X] T034 [US1] Add logging for chat operations
- [X] T035 [US1] Implement basic chat interface components in frontend/src/components/ChatInterface.tsx
- [X] T036 [US1] Implement message bubble component in frontend/src/components/MessageBubble.tsx
- [X] T037 [US1] Implement home page with chat functionality in frontend/src/pages/index.tsx
- [X] T038 [US1] Connect frontend to chat API backend endpoints
- [X] T039 [US1] Add frontend loading and error states
- [X] T040 [US1] Implement basic Xero connection UI in frontend

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Multi-Agent Task Completion via JSON-RPC (Priority: P2)

**Goal**: Enable the chatbot to leverage multiple specialized agents communicating via JSON-RPC to handle complex accounting tasks like generating monthly financial reports.

**Independent Test**: Complex requests like "Prepare my monthly financial report" should be broken down into subtasks and completed using multiple specialized agents communicating via JSON-RPC.

### Tests for User Story 2 (Required by Constitution) ⚠️

- [X] T041 [P] [US2] Contract test for agent task endpoint in backend/tests/contract/test_agent_api.py
- [X] T042 [P] [US2] Integration test for multi-agent task completion in backend/tests/integration/test_multi_agent.py
- [X] T043 [P] [US2] Unit test for specialized agents in backend/tests/unit/test_agents.py
- [X] T044 [US2] Integration test for complex financial report generation in backend/tests/integration/test_report_generation.py

### Implementation for User Story 2

- [X] T045 [P] [US2] Create AgentTask model in backend/src/models/agent_task.py
- [X] T046 [US2] Implement specialized invoice agent in backend/src/services/agents/invoice_agent.py
- [X] T047 [US2] Implement specialized contact agent in backend/src/services/agents/contact_agent.py
- [X] T048 [US2] Implement specialized report agent in backend/src/services/agents/report_agent.py
- [X] T049 [US2] Implement specialized account agent in backend/src/services/agents/account_agent.py
- [X] T050 [US2] Implement agent coordinator using LangGraph in backend/src/services/agent_coordinator.py
- [X] T051 [US2] Implement agent task endpoint in backend/src/api/endpoints/chat.py
- [X] T052 [US2] Integrate agent functionality with chat service
- [ ] T053 [US2] Add UI for complex task progress in frontend/src/components/
- [ ] T054 [US2] Update frontend to handle multi-agent responses

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Structured Data Validation (Priority: P3)

**Goal**: Ensure all data exchanges through JSON-RPC are validated to maintain the integrity and accuracy of accounting information.

**Independent Test**: All data transmitted via JSON-RPC is validated according to predefined schemas before processing.

### Tests for User Story 3 (Required by Constitution) ⚠️

- [ ] T055 [P] [US3] Unit test for data validation schemas in backend/tests/unit/test_data_validator.py
- [ ] T056 [P] [US3] Integration test for JSON-RPC validation in backend/tests/integration/test_jsonrpc_validation.py
- [ ] T057 [US3] Test malformed JSON-RPC request handling in backend/tests/unit/test_jsonrpc_error_handling.py

### Implementation for User Story 3

- [ ] T058 [P] [US3] Create comprehensive data validation service in backend/src/services/data_validator.py
- [ ] T059 [US3] Implement JSON-RPC request/response schema validation
- [ ] T060 [US3] Add validation to all data exchange points
- [ ] T061 [US3] Implement error handling for validation failures
- [ ] T062 [US3] Add structured logging for validation events

**Checkpoint**: All user stories should now be independently functional

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [ ] T063 [P] Documentation updates in docs/
- [ ] T064 Code cleanup and refactoring
- [ ] T065 Performance optimization across all stories
- [ ] T066 [P] Additional unit tests in backend/tests/unit/ and frontend/tests/unit/
- [ ] T067 Security hardening (especially for financial data)
- [ ] T068 Session management improvements to ensure 24-hour inactivity cleanup
- [X] T069 [P] Frontend animations using Framer Motion in frontend/src/components/AnimatedLoading.tsx
- [ ] T070 Run quickstart.md validation
- [ ] T071 Error handling improvements for JSON-RPC timeouts and retries
- [ ] T072 Add circuit breaker pattern for Xero API calls
- [ ] T073 Data encryption for sensitive financial data
- [ ] T074 Implement 30-second timeout for JSON-RPC requests
- [ ] T075 Add retry mechanism with exponential backoff for authentication failures

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3)
- **Polish (Final Phase)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - May integrate with US1 but should be independently testable
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - May integrate with US1/US2 but should be independently testable

### Within Each User Story

- Tests (if included) MUST be written and FAIL before implementation
- Models before services
- Services before endpoints
- Core implementation before integration
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel (within Phase 2)
- Once Foundational phase completes, all user stories can start in parallel (if team capacity allows)
- All tests for a user story marked [P] can run in parallel
- Models within a story marked [P] can run in parallel
- Different user stories can be worked on in parallel by different team members

---

## Parallel Example: User Story 1

```bash
# Launch all tests for User Story 1 together:
Task: "Contract test for chat API endpoint in backend/tests/contract/test_chat_api.py"
Task: "Integration test for chat user journey in backend/tests/integration/test_chat_journey.py"

# Launch all models for User Story 1 together:
Task: "Create UserSession model in backend/src/models/user_session.py"
Task: "Create XeroData model in backend/src/models/xero_data.py"
Task: "Create ChatMessage model in backend/src/models/chat_message.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 → Test independently → Deploy/Demo
4. Add User Story 3 → Test independently → Deploy/Demo
5. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1
   - Developer B: User Story 2
   - Developer C: User Story 3
3. Stories complete and integrate independently

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Verify tests fail before implementing
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
