/**
 * Task progress component for displaying complex task status
 */
import React from 'react';
import { motion } from 'framer-motion';

interface TaskProgressProps {
  status: 'pending' | 'in_progress' | 'completed' | 'failed';
  message?: string;
  progress?: number; // 0-100 percentage
}

const TaskProgress: React.FC<TaskProgressProps> = ({ 
  status, 
  message = 'Processing your request...', 
  progress = 0 
}) => {
  const getStatusColor = () => {
    switch (status) {
      case 'completed': return 'text-green-600 bg-green-100';
      case 'failed': return 'text-red-600 bg-red-100';
      case 'in_progress': return 'text-blue-600 bg-blue-100';
      default: return 'text-gray-600 bg-gray-100';
    }
  };

  const getStatusIcon = () => {
    switch (status) {
      case 'completed':
        return (
          <motion.div
            initial={{ scale: 0 }}
            animate={{ scale: 1 }}
            className="w-6 h-6 text-green-500"
          >
            ✓
          </motion.div>
        );
      case 'failed':
        return (
          <motion.div
            initial={{ scale: 0, rotate: 0 }}
            animate={{ scale: 1, rotate: 360 }}
            className="w-6 h-6 text-red-500"
          >
            ✕
          </motion.div>
        );
      case 'in_progress':
        return (
          <motion.div
            animate={{ rotate: 360 }}
            transition={{ duration: 1, repeat: Infinity, ease: "linear" }}
            className="w-5 h-5 border-2 border-blue-500 border-t-transparent rounded-full"
          />
        );
      default:
        return <div className="w-5 h-5 rounded-full bg-gray-300" />;
    }
  };

  return (
    <motion.div 
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      className={`flex items-center p-4 rounded-lg border ${getStatusColor()} mb-4`}
    >
      <div className="mr-3 flex-shrink-0">
        {getStatusIcon()}
      </div>
      <div className="flex-1 min-w-0">
        <p className="font-medium truncate">{message}</p>
        {status === 'in_progress' && progress !== undefined && (
          <div className="mt-2 w-full bg-white bg-opacity-50 rounded-full h-2">
            <motion.div 
              className="bg-blue-500 h-2 rounded-full"
              initial={{ width: "0%" }}
              animate={{ width: `${progress}%` }}
              transition={{ duration: 0.5 }}
            />
          </div>
        )}
        {status === 'in_progress' && (
          <p className="text-xs opacity-75 mt-1">{progress}% complete</p>
        )}
      </div>
    </motion.div>
  );
};

export default TaskProgress;