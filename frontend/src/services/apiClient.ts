/**
 * API client service for the frontend to communicate with the backend
 */
import axios, { AxiosInstance, AxiosRequestConfig, AxiosResponse } from 'axios';

// Get base URL from environment or default to development URL
const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000';

class ApiClient {
  private client: AxiosInstance;

  constructor() {
    this.client = axios.create({
      baseURL: API_BASE_URL,
      timeout: 30000, // 30 second timeout as per requirements
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // Add request interceptor to include auth token if available
    this.client.interceptors.request.use(
      (config) => {
        const token = localStorage.getItem('auth_token');
        if (token) {
          config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
      },
      (error) => {
        return Promise.reject(error);
      }
    );

    // Add response interceptor for error handling
    this.client.interceptors.response.use(
      (response) => response,
      (error) => {
        // Handle specific error cases
        if (error.response?.status === 401) {
          // Clear auth tokens and redirect to login if unauthorized
          localStorage.removeItem('auth_token');
          localStorage.removeItem('refresh_token');
          window.location.href = '/login';
        }
        return Promise.reject(error);
      }
    );
  }

  // Chat API methods
  async sendMessage(sessionId: string, message: string): Promise<AxiosResponse> {
    return this.client.post('/api/chat/send', {
      sessionId,
      message,
      timestamp: new Date().toISOString()
    });
  }

  // Xero connection methods
  async validateXeroConnection(): Promise<AxiosResponse> {
    return this.client.get('/api/xero/validate-connection');
  }

  // Auth methods
  async handleXeroAuthCallback(code: string, state: string): Promise<AxiosResponse> {
    return this.client.post('/api/auth/callback', {
      code,
      state,
      redirectUri: process.env.NEXT_PUBLIC_XERO_REDIRECT_URI
    });
  }

  // Agent task methods
  async createAgentTask(sessionId: string, agentType: string, parameters: any): Promise<AxiosResponse> {
    return this.client.post('/api/agent/task', {
      sessionId,
      agentType,
      parameters
    });
  }

  // Additional methods for agent coordination
  async getAgentTaskStatus(taskId: string): Promise<AxiosResponse> {
    // Note: In a real implementation, you would have an endpoint to get task status
    // For now, this is a placeholder
    return this.client.get(`/api/agent/task/${taskId}/status`);
  }

  // Session context methods
  async getSessionContext(): Promise<AxiosResponse> {
    return this.client.get('/api/session/context');
  }

  async clearSessionContext(): Promise<AxiosResponse> {
    return this.client.delete('/api/session/context');
  }

  // Generic request method
  async request(config: AxiosRequestConfig): Promise<AxiosResponse> {
    return this.client.request(config);
  }
}

// Export a single instance of the API client
export const apiClient = new ApiClient();
export default apiClient;