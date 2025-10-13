// apiClient.ts
// Service for making API calls to the backend

// Base URL for API calls
const BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000';

// Types for API responses
interface SendMessageResponse {
  messageId: string;
  response: string;
  status: string;
  timestamp: string;
}

interface CreateSessionResponse {
  sessionId: string;
  userId: string;
  createdAt: string;
  isActive: boolean;
  message: string;
}

interface MessageData {
  sessionId: string;
  message: string;
  timestamp: string;
}

interface SessionData {
  userId: string;
  authToken: string;
}

/**
 * Send a message to the chat endpoint
 * @param messageData - The message data to send
 * @returns Promise with the response from the server
 */
export async function sendMessage(messageData: MessageData): Promise<SendMessageResponse> {
  try {
    const response = await fetch(`${BASE_URL}/api/chat/send`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(messageData),
    });

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    const data: SendMessageResponse = await response.json();
    return data;
  } catch (error) {
    console.error('Error sending message:', error);
    throw new Error('Failed to send message. Please try again.');
  }
}

/**
 * Create a new chat session
 * @param sessionData - The session data to create
 * @returns Promise with the created session information
 */
export async function createSession(sessionData: SessionData): Promise<CreateSessionResponse> {
  try {
    const response = await fetch(`${BASE_URL}/api/chat/session/create`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(sessionData),
    });

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    const data: CreateSessionResponse = await response.json();
    return data;
  } catch (error) {
    console.error('Error creating session:', error);
    throw new Error('Failed to create session. Please try again.');
  }
}

/**
 * Get chat history for a session
 * @param sessionId - The session ID to get history for
 * @returns Promise with the chat history
 */
export async function getChatHistory(sessionId: string): Promise<any> {
  try {
    const response = await fetch(`${BASE_URL}/api/chat/history/${sessionId}`, {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
      },
    });

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error getting chat history:', error);
    throw new Error('Failed to get chat history. Please try again.');
  }
}

/**
 * Clear chat history for a session
 * @param sessionId - The session ID to clear history for
 * @returns Promise with the result of clearing history
 */
export async function clearChatHistory(sessionId: string): Promise<any> {
  try {
    const response = await fetch(`${BASE_URL}/api/chat/clear/${sessionId}`, {
      method: 'DELETE',
      headers: {
        'Content-Type': 'application/json',
      },
    });

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error clearing chat history:', error);
    throw new Error('Failed to clear chat history. Please try again.');
  }
}

/**
 * Initiate Xero OAuth login
 * @returns Promise with the authorization URL
 */
export async function initiateXeroLogin(): Promise<{ authUrl: string }> {
  try {
    const response = await fetch(`${BASE_URL}/api/auth/xero/login`, {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
      },
    });

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error initiating Xero login:', error);
    throw new Error('Failed to initiate Xero login. Please try again.');
  }
}

/**
 * Refresh Xero access token
 * @param refreshToken - The refresh token to use
 * @returns Promise with the new access token
 */
export async function refreshXeroToken(refreshToken: string): Promise<any> {
  try {
    const response = await fetch(`${BASE_URL}/api/auth/xero/refresh`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ refresh_token: refreshToken }),
    });

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error refreshing Xero token:', error);
    throw new Error('Failed to refresh Xero token. Please try again.');
  }
}

/**
 * Logout from Xero session
 * @param sessionId - The session ID to logout
 * @returns Promise with the logout result
 */
export async function logoutXeroUser(sessionId: string): Promise<any> {
  try {
    const response = await fetch(`${BASE_URL}/api/auth/xero/logout/${sessionId}`, {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
      },
    });

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error logging out user:', error);
    throw new Error('Failed to logout user. Please try again.');
  }
}

// Export all functions as a default object for easy importing
export default {
  sendMessage,
  createSession,
  getChatHistory,
  clearChatHistory,
  initiateXeroLogin,
  refreshXeroToken,
  logoutXeroUser,
};