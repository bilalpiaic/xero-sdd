/**
 * Animated loading component using Framer Motion
 */
import React from 'react';
import { motion } from 'framer-motion';

interface AnimatedLoadingProps {
  message?: string;
  size?: 'small' | 'medium' | 'large';
}

const AnimatedLoading: React.FC<AnimatedLoadingProps> = ({ 
  message = 'Loading...', 
  size = 'medium' 
}) => {
  const sizeClasses = {
    small: 'w-6 h-6',
    medium: 'w-10 h-10',
    large: 'w-16 h-16'
  };

  const spinnerSize = sizeClasses[size];

  return (
    <div className="flex flex-col items-center justify-center">
      <motion.div
        className={`border-4 border-blue-200 border-t-blue-600 ${spinnerSize} rounded-full`}
        animate={{ rotate: 360 }}
        transition={{
          duration: 1,
          repeat: Infinity,
          ease: "linear"
        }}
      />
      {message && (
        <motion.p 
          className="mt-3 text-gray-600"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
        >
          {message}
        </motion.p>
      )}
    </div>
  );
};

export default AnimatedLoading;