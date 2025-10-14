/**
 * Integration tests for the chat interface component
 */
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import ChatInterface from '../../../src/components/ChatInterface';
import { apiClient } from '../../../src/services/apiClient';

// Mock the API client
vi.mock('../../../src/services/apiClient', () => ({
  apiClient: {
    sendMessage: vi.fn(),
    validateXeroConnection: vi.fn(),
  }
}));

describe('ChatInterface Component', () => {
  beforeEach(() => {
    // Reset mocks before each test
    vi.clearAllMocks();
  });

  it('renders the chat interface correctly', () => {
    render(<ChatInterface />);
    
    // Check if the main elements are present
    expect(screen.getByRole('textbox', { name: /message input/i })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /send/i })).toBeInTheDocument();
    expect(screen.getByTestId('chat-messages-container')).toBeInTheDocument();
  });

  it('allows user to type and send a message', async () => {
    // Mock the API response for sending a message
    (apiClient.sendMessage as vi.MockedFunction<any>).mockResolvedValue({
      data: {
        messageId: 'msg-123',
        response: 'This is a test response',
        status: 'success',
        timestamp: new Date().toISOString()
      }
    });

    render(<ChatInterface />);
    
    // Find the input and button
    const input = screen.getByRole('textbox', { name: /message input/i });
    const sendButton = screen.getByRole('button', { name: /send/i });
    
    // Type a message
    fireEvent.change(input, { target: { value: 'Test message' } });
    expect(input).toHaveValue('Test message');
    
    // Click the send button
    fireEvent.click(sendButton);
    
    // Wait for the mock API call to complete
    await waitFor(() => {
      expect(apiClient.sendMessage).toHaveBeenCalledWith(
        expect.any(String), // sessionId
        'Test message'
      );
    });
  });

  it('displays received messages in the chat', async () => {
    // Mock the API response
    (apiClient.sendMessage as vi.MockedFunction<any>).mockResolvedValue({
      data: {
        messageId: 'msg-123',
        response: 'Hello! How can I help you with Xero?',
        status: 'success',
        timestamp: new Date().toISOString()
      }
    });

    render(<ChatInterface />);
    
    const input = screen.getByRole('textbox', { name: /message input/i });
    const sendButton = screen.getByRole('button', { name: /send/i });
    
    fireEvent.change(input, { target: { value: 'Hi, can you help me with Xero?' } });
    fireEvent.click(sendButton);
    
    // Wait for the message and response to appear
    await waitFor(() => {
      expect(screen.getByText('Hi, can you help me with Xero?')).toBeInTheDocument();
      expect(screen.getByText('Hello! How can I help you with Xero?')).toBeInTheDocument();
    });
  });

  it('shows error state when message sending fails', async () => {
    // Mock a failed API response
    (apiClient.sendMessage as vi.MockedFunction<any>).mockRejectedValue(
      new Error('Failed to send message')
    );

    render(<ChatInterface />);
    
    const input = screen.getByRole('textbox', { name: /message input/i });
    const sendButton = screen.getByRole('button', { name: /send/i });
    
    fireEvent.change(input, { target: { value: 'This will fail' } });
    fireEvent.click(sendButton);
    
    // Wait for the error state to be displayed
    await waitFor(() => {
      expect(screen.getByText(/error sending message/i)).toBeInTheDocument();
    });
  });

  it('validates Xero connection on component mount', async () => {
    // Mock the validation response
    (apiClient.validateXeroConnection as vi.MockedFunction<any>).mockResolvedValue({
      data: { isValid: true }
    });

    render(<ChatInterface />);
    
    // Wait for the component to validate the connection
    await waitFor(() => {
      expect(apiClient.validateXeroConnection).toHaveBeenCalled();
    });
  });

  it('shows connection status to the user', async () => {
    // Mock the validation response
    (apiClient.validateXeroConnection as vi.MockedFunction<any>).mockResolvedValue({
      data: { isValid: true }
    });

    render(<ChatInterface />);
    
    // Wait for the connection status to be displayed
    await waitFor(() => {
      expect(screen.getByText(/xero connected/i)).toBeInTheDocument();
    });
  });

  it('disables input when Xero connection is invalid', async () => {
    // Mock an invalid connection
    (apiClient.validateXeroConnection as vi.MockedFunction<any>).mockResolvedValue({
      data: { isValid: false }
    });

    render(<ChatInterface />);
    
    // Wait for the component to handle the invalid connection
    await waitFor(() => {
      const input = screen.getByRole('textbox', { name: /message input/i });
      expect(input).toBeDisabled();
    });
  });
});