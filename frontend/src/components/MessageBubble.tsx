/**
 * Message bubble component for displaying chat messages
 */
import React from 'react';
import { motion } from 'framer-motion';

interface MessageBubbleProps {
  content: string;
  sender: 'user' | 'bot';
  timestamp: Date;
}

const MessageBubble: React.FC<MessageBubbleProps> = ({ content, sender, timestamp }) => {
  const isUser = sender === 'user';
  
  // Format timestamp as HH:MM
  const formattedTime = timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  
  return (
    <motion.div
      className={`flex ${isUser ? 'justify-end' : 'justify-start'}`}
      layout
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
    >
      <div
        className={`max-w-[80%] rounded-2xl px-4 py-3 ${
          isUser 
            ? 'bg-blue-600 text-white rounded-tr-none' 
            : 'bg-gray-200 text-gray-800 rounded-tl-none'
        }`}
      >
        <div className="whitespace-pre-wrap break-words">
          {content}
        </div>
        <div 
          className={`text-xs mt-1 ${isUser ? 'text-blue-200' : 'text-gray-500'} text-right`}
        >
          {formattedTime}
        </div>
      </div>
    </motion.div>
  );
};

export default MessageBubble;