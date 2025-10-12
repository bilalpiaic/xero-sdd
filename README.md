# Simple Chatbot with JSON-RPC Integration for Xero Accounts MCP Server Tools

This project implements a chatbot that connects to Xero Accounts via JSON-RPC protocol to enable business users to perform accounting tasks with structured, reliable data exchange. The solution leverages multiple specialized agents for handling complex accounting tasks and includes proper error handling, data validation, and security measures.

## Architecture

The application follows a microservices architecture with separate backend and frontend:

- **Backend**: FastAPI application handling API requests, Xero integration, and multi-agent processing
- **Frontend**: NextJS application providing the chat interface with smooth animations
- **Data Storage**: PostgreSQL for persistent data, Redis for session management
- **Authentication**: OAuth 2.0 with PKCE flow for Xero integration
- **Multi-Agent System**: LangGraph coordinating specialized agents for different accounting tasks

## Setup

### Prerequisites
- Python 3.11+
- Node.js 18+ and npm/yarn
- Docker and Docker Compose (for running services like Redis, PostgreSQL)
- Xero Developer Account and Application credentials

### Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Frontend Setup
```bash
cd frontend
npm install
```

### Environment Configuration
Create `.env` files in both backend and frontend with the required variables.

## Development

### Running the Backend
```bash
cd backend
source venv/bin/activate
uvicorn src.api.main:app --reload --port 8000
```

### Running the Frontend
```bash
cd frontend
npm run dev
```

## Project Structure
```
backend/
├── src/
│   ├── models/
│   ├── services/
│   └── api/
│       └── endpoints/
└── tests/
    ├── unit/
    ├── integration/
    └── contract/

frontend/
├── src/
│   ├── components/
│   ├── pages/
│   └── services/
├── public/
└── tests/
    ├── unit/
    └── integration/
```

## Features

1. **Chat with Xero Assistant**: Interact with a chatbot that connects to Xero via JSON-RPC protocol to perform accounting tasks
2. **Multi-Agent Task Completion**: Complex accounting tasks are handled by specialized agents communicating via JSON-RPC
3. **Structured Data Validation**: All data exchanges through JSON-RPC are validated according to predefined schemas

## Testing

The project follows a Test-First (NON-NEGOTIABLE) approach with comprehensive testing at all levels:
- Unit tests for individual components
- Integration tests for service interactions
- Contract tests for API specifications
- End-to-end tests for complete workflows