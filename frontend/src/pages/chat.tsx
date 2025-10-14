import React, { useState, useEffect } from 'react';
import Head from 'next/head';
import ChatInterface from '../components/ChatInterface.tsx';
import { motion } from 'framer-motion';

const ChatPage: React.FC = () => {
  const [isClient, setIsClient] = useState(false);

  useEffect(() => {
    setIsClient(true);
  }, []);

  if (!isClient) {
    return (
      <div className="min-h-screen bg-gray-100 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading Xero Assistant...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-100">
      <Head>
        <title>Xero Assistant - Chat</title>
        <meta name="description" content="Chat with your Xero accounts assistant" />
      </Head>

      {/* Header */}
      <header className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 py-6 sm:px-6 lg:px-8 flex justify-between items-center">
          <motion.h1 
            initial={{ opacity: 0, y: -20 }}
            animate={{ opacity: 1, y: 0 }}
            className="text-3xl font-bold text-gray-900"
          >
            Xero Assistant
          </motion.h1>
          <nav>
            <ul className="flex space-x-4">
              <li>
                <a href="#" className="text-blue-600 hover:text-blue-800 font-medium">
                  Dashboard
                </a>
              </li>
              <li>
                <a href="#" className="text-gray-600 hover:text-gray-900">
                  Invoices
                </a>
              </li>
              <li>
                <a href="#" className="text-gray-600 hover:text-gray-900">
                  Reports
                </a>
              </li>
            </ul>
          </nav>
        </div>
      </header>

      {/* Main content */}
      <main className="max-w-7xl mx-auto px-4 py-6 sm:px-6 lg:px-8">
        <div className="bg-white rounded-lg shadow-xl overflow-hidden">
          <div className="p-6">
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ delay: 0.2 }}
            >
              <ChatInterface />
            </motion.div>
          </div>
        </div>

        {/* Quick actions */}
        <div className="mt-8 grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3">
          <motion.div
            whileHover={{ scale: 1.02 }}
            className="bg-white rounded-lg shadow p-6"
          >
            <h3 className="text-lg font-medium text-gray-900 mb-2">Quick Actions</h3>
            <ul className="space-y-2">
              <li>
                <button className="text-blue-600 hover:text-blue-800 text-left">
                  View Accounts Payable
                </button>
              </li>
              <li>
                <button className="text-blue-600 hover:text-blue-800 text-left">
                  Recent Invoices
                </button>
              </li>
              <li>
                <button className="text-blue-600 hover:text-blue-800 text-left">
                  Create New Invoice
                </button>
              </li>
            </ul>
          </motion.div>

          <motion.div
            whileHover={{ scale: 1.02 }}
            className="bg-white rounded-lg shadow p-6"
          >
            <h3 className="text-lg font-medium text-gray-900 mb-2">Popular Queries</h3>
            <ul className="space-y-2">
              <li>
                <button className="text-blue-600 hover:text-blue-800 text-left">
                  What is my cash balance?
                </button>
              </li>
              <li>
                <button className="text-blue-600 hover:text-blue-800 text-left">
                Show overdue invoices
                </button>
              </li>
              <li>
                <button className="text-blue-600 hover:text-blue-800 text-left">
                  Create invoice for client
                </button>
              </li>
            </ul>
          </motion.div>

          <motion.div
            whileHover={{ scale: 1.02 }}
            className="bg-white rounded-lg shadow p-6"
          >
            <h3 className="text-lg font-medium text-gray-900 mb-2">Need Help?</h3>
            <p className="text-gray-600 mb-4">
              Ask me about your Xero accounts, invoices, or financial reports.
            </p>
            <button className="bg-blue-600 hover:bg-blue-700 text-white font-medium py-2 px-4 rounded-lg transition duration-200">
              View Documentation
            </button>
          </motion.div>
        </div>
      </main>

      {/* Footer */}
      <footer className="bg-white mt-12">
        <div className="max-w-7xl mx-auto px-4 py-6 sm:px-6 lg:px-8">
          <div className="md:flex md:items-center md:justify-between">
            <div className="flex justify-center md:justify-start">
              <p className="text-center text-sm text-gray-500">
                &copy; 2025 Xero Assistant. All rights reserved.
              </p>
            </div>
            <div className="mt-4 md:mt-0 flex justify-center space-x-6">
              <a href="#" className="text-gray-400 hover:text-gray-500">
                Privacy Policy
              </a>
              <a href="#" className="text-gray-400 hover:text-gray-500">
                Terms of Service
              </a>
              <a href="#" className="text-gray-400 hover:text-gray-500">
                Contact Support
              </a>
            </div>
          </div>
        </div>
      </footer>
    </div>
  );
};

export default ChatPage;