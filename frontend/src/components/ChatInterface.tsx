/**
 * Chat interface component for interacting with the Xero chatbot
 */
import React, { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import MessageBubble from './MessageBubble';
import { apiClient } from '../../services/apiClient';

interface Message {
  id: string;
  content: string;
  sender: 'user' | 'bot';
  timestamp: Date;
}

interface ChatInterfaceProps {
  sessionId?: string;
}

const ChatInterface: React.FC<ChatInterfaceProps> = ({ sessionId: propSessionId }) => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [sessionId, setSessionId] = useState<string | undefined>(propSessionId);
  const [xeroConnected, setXeroConnected] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // On component mount, validate Xero connection if we have a session
  useEffect(() => {
    const validateConnection = async () => {
      if (sessionId) {
        try {
          const response = await apiClient.validateXeroConnection();
          setXeroConnected(response.data.isValid);
        } catch (err) {
          console.error('Error validating Xero connection:', err);
          setError('Failed to validate Xero connection');
          setXeroConnected(false);
        }
      }
    };

    validateConnection();
  }, [sessionId]);

  // Scroll to bottom of messages when new messages are added
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSendMessage = async () => {
    if (!inputValue.trim() || isLoading) return;

    // Add user message to the chat
    const userMessage: Message = {
      id: Date.now().toString(),
      content: inputValue,
      sender: 'user',
      timestamp: new Date(),
    };

    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setIsLoading(true);
    setError(null);

    try {
      // If we don't have a session ID yet, we need to create one
      let currentSessionId = sessionId;
      if (!currentSessionId) {
        // For now, we'll generate a temporary session ID
        // In a real app, you'd likely require the user to authenticate first
        currentSessionId = `temp_session_${Date.now()}`;
        setSessionId(currentSessionId);
      }

      // Send the message to the backend
      const response = await apiClient.sendMessage(currentSessionId, inputValue);

      // Add bot response to the chat
      const botMessage: Message = {
        id: response.data.messageId,
        content: response.data.response,
        sender: 'bot',
        timestamp: new Date(response.data.timestamp),
      };

      setMessages(prev => [...prev, botMessage]);
    } catch (err) {
      console.error('Error sending message:', err);
      setError('Error sending message. Please try again.');

      // Add error message to chat
      const errorMessage: Message = {
        id: `error_${Date.now()}`,
        content: 'Sorry, I encountered an error processing your request. Please try again.',
        sender: 'bot',
        timestamp: new Date(),
      };

      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  return (
    <div className="flex flex-col h-full bg-gray-50 rounded-lg shadow-md">
      <div className="p-4 border-b bg-blue-600 text-white rounded-t-lg">
        <h2 className="text-xl font-semibold">Xero Chat Assistant</h2>
        <div className="flex items-center text-sm mt-1">
          <div className={`w-3 h-3 rounded-full mr-2 ${xeroConnected ? 'bg-green-400' : 'bg-red-400'}`}></div>
          <span>{xeroConnected ? 'Xero Connected' : 'Xero Disconnected'}</span>
        </div>
      </div>

      <div 
        data-testid="chat-messages-container"
        className="flex-1 overflow-y-auto p-4 space-y-4 max-h-[400px]"
      >
        <AnimatePresence>
          {messages.map((message) => (
            <motion.div
              key={message.id}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0 }}
              transition={{ duration: 0.3 }}
            >
              <MessageBubble
                content={message.content}
                sender={message.sender}
                timestamp={message.timestamp}
              />
            </motion.div>
          ))}
        </AnimatePresence>
        
        {isLoading && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="flex justify-start"
          >
            <div className="bg-gray-200 rounded-2xl px-4 py-3 max-w-[80%]">
              <div className="flex space-x-2">
                <div className="w-2 h-2 bg-gray-500 rounded-full animate-bounce"></div>
                <div className="w-2 h-2 bg-gray-500 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                <div className="w-2 h-2 bg-gray-500 rounded-full animate-bounce" style={{ animationDelay: '0.4s' }}></div>
              </div>
            </div>
          </motion.div>
        )}
        
        <div ref={messagesEndRef} />
      </div>

      {error && (
        <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 m-4 rounded relative" role="alert">
          {error}
        </div>
      )}

      <div className="p-4 border-t">
        <div className="flex">
          <textarea
            role="textbox"
            aria-label="Message input"
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Ask about your Xero account..."
            className="flex-1 border rounded-l-lg p-3 resize-none h-12 max-h-32 focus:outline-none focus:ring-2 focus:ring-blue-500"
            disabled={isLoading || !xeroConnected}
          />
          <button
            role="button"
            aria-label="Send"
            onClick={handleSendMessage}
            disabled={isLoading || !xeroConnected || !inputValue.trim()}
            className={`bg-blue-600 text-white px-6 rounded-r-lg font-medium ${
              (isLoading || !xeroConnected || !inputValue.trim()) 
                ? 'opacity-50 cursor-not-allowed' 
                : 'hover:bg-blue-700'
            }`}
          >
            Send
          </button>
        </div>
        <p className="text-xs text-gray-500 mt-2">
          {xeroConnected 
            ? "Connected to Xero. Ask about invoices, contacts, reports, etc." 
            : "Connect to Xero to start chatting"}
        </p>
      </div>
    </div>
  );
};

export default ChatInterface;