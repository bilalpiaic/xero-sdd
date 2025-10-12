# Quickstart Guide: Simple Chatbot with JSON-RPC Integration for Xero Accounts MCP Server Tools

## Overview
This guide will help you set up and run the Simple Chatbot with JSON-RPC Integration for Xero Accounts locally.

## Prerequisites
- Python 3.11+
- Node.js 18+ and npm/yarn
- Docker and Docker Compose (for running services like Redis, PostgreSQL)
- Xero Developer Account and Application credentials

## Setup Instructions

### 1. Clone and Navigate to Project
```bash
git clone [repository-url]
cd [repository-name]
```

### 2. Backend Setup
```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Frontend Setup
```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install
# or
yarn install
```

### 4. Environment Configuration
Create `.env` files in both backend and frontend with the following variables:

**Backend (.env):**
```env
# Xero API Credentials
XERO_CLIENT_ID=your_xero_client_id
XERO_CLIENT_SECRET=your_xero_client_secret
XERO_REDIRECT_URI=http://localhost:3000/api/auth/callback

# JWT Secret for session management
JWT_SECRET=your_jwt_secret

# Redis Configuration
REDIS_URL=redis://localhost:6379

# Database Configuration (if using)
DATABASE_URL=postgresql://username:password@localhost/dbname

# OpenAI API Key
OPENAI_API_KEY=your_openai_api_key

# Other Configuration
ENCRYPTION_KEY=your_encryption_key
```

**Frontend (.env.local):**
```env
# Backend API URL
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000

# Xero Configuration
NEXT_PUBLIC_XERO_CLIENT_ID=your_xero_client_id
NEXT_PUBLIC_XERO_REDIRECT_URI=http://localhost:3000/api/auth/callback
```

### 5. Run Services
Run Redis and PostgreSQL using Docker:

```bash
docker run --name redis -p 6379:6379 -d redis:alpine
docker run --name postgres -p 5432:5432 -e POSTGRES_PASSWORD=password -e POSTGRES_DB=chatbot -d postgres:13
```

### 6. Run the Applications

**Backend:**
```bash
cd backend
source venv/bin/activate  # Activate virtual environment
uvicorn src.api.main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm run dev
# or
yarn dev
```

The backend will run on `http://localhost:8000` and the frontend on `http://localhost:3000`.

## Getting Xero API Credentials

1. Go to [Xero Developer Portal](https://developer.xero.com/)
2. Sign in or create an account
3. Create a new application (Private or Public, depending on your needs)
4. Note down the Client ID and Client Secret
5. Add `http://localhost:3000/api/auth/callback` as a redirect URI

## Running Tests

**Backend Tests:**
```bash
cd backend
source venv/bin/activate
pytest
```

**Frontend Tests:**
```bash
cd frontend
npm test
# or
yarn test
```

## API Documentation
The API endpoints are documented in the OpenAPI spec at `contracts/chatbot_api.yaml`.

## Architecture Overview

- **Backend**: FastAPI application handling API requests, Xero integration, and multi-agent processing
- **Frontend**: NextJS application providing the chat interface with smooth animations
- **Data Storage**: PostgreSQL for persistent data, Redis for session management
- **Authentication**: OAuth 2.0 with PKCE flow for Xero integration
- **Multi-Agent System**: LangGraph coordinating specialized agents for different accounting tasks

## Key Components

1. **JSON-RPC Handler**: Implements communication with Xero using JSON-RPC protocol
2. **Multi-Agent Framework**: Uses LangGraph to coordinate specialized agents
3. **Session Management**: Handles user sessions with 24-hour inactivity timeout
4. **Data Encryption**: Encrypts sensitive financial data at rest and in transit
5. **Conversation Context**: Maintains conversation history and context

## Troubleshooting

1. **Xero Authentication Issues**: Ensure your redirect URI matches exactly between Xero app settings and your environment variables.

2. **Redis Connection Issues**: Verify Redis is running on localhost:6379 and your REDIS_URL is set correctly.

3. **Database Connection Issues**: Check your database credentials in the environment variables.

4. **CORS Issues**: Ensure your frontend URL is added to the backend's CORS allowlist.

## Next Steps
After successfully setting up the development environment, you might want to:
- Explore the API endpoints using the documentation
- Run the integration tests to verify all components work together
- Review the data models in `data-model.md` to understand the data flow
- Look at the task breakdown in `tasks.md` (once generated) for implementation details