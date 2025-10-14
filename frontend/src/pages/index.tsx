/**
 * Home page with chat functionality
 */
import React, { useState, useEffect } from 'react';
import Head from 'next/head';
import ChatInterface from '../components/ChatInterface.tsx';
import { motion } from 'framer-motion';

const HomePage: React.FC = () => {
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [isInitializing, setIsInitializing] = useState(true);

  // Simulate session initialization
  useEffect(() => {
    // In a real app, this would check for an existing session or create a new one
    // For now, we'll just create a temporary session ID after a short delay
    const timer = setTimeout(() => {
      setSessionId(`session_${Date.now()}`);
      setIsInitializing(false);
    }, 500);

    return () => clearTimeout(timer);
  }, []);

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <Head>
        <title>Xero Chat Assistant</title>
        <meta name="description" content="Chat with your Xero account" />
        <link rel="icon" href="/favicon.ico" />
      </Head>

      <main className="container mx-auto px-4 py-8">
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
          className="text-center mb-10"
        >
          <h1 className="text-4xl font-bold text-gray-800 mb-4">Xero Chat Assistant</h1>
          <p className="text-lg text-gray-600 max-w-2xl mx-auto">
            Interact with your Xero account using natural language. Ask about invoices, 
            contacts, reports, and more.
          </p>
        </motion.div>

        {isInitializing ? (
          <motion.div 
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="flex justify-center items-center h-64"
          >
            <div className="text-center">
              <div className="inline-block animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-blue-500 mb-4"></div>
              <p className="text-gray-600">Initializing chat session...</p>
            </div>
          </motion.div>
        ) : (
          <motion.div
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.4, delay: 0.1 }}
            className="max-w-4xl mx-auto bg-white rounded-xl shadow-xl overflow-hidden"
          >
            <div className="p-1 bg-gradient-to-r from-blue-500 to-indigo-600">
              <div className="bg-white p-6 rounded-xl">
                <ChatInterface sessionId={sessionId || undefined} />
              </div>
            </div>
          </motion.div>
        )}

        <motion.div 
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.5 }}
          className="mt-12 max-w-4xl mx-auto grid grid-cols-1 md:grid-cols-3 gap-6"
        >
          <div className="bg-white p-6 rounded-lg shadow-md">
            <h3 className="font-semibold text-lg mb-2 text-blue-600">Invoices</h3>
            <p className="text-gray-600">Create, send, and track invoices with simple commands</p>
          </div>
          <div className="bg-white p-6 rounded-lg shadow-md">
            <h3 className="font-semibold text-lg mb-2 text-blue-600">Reports</h3>
            <p className="text-gray-600">Generate financial reports with natural language</p>
          </div>
          <div className="bg-white p-6 rounded-lg shadow-md">
            <h3 className="font-semibold text-lg mb-2 text-blue-600">Contacts</h3>
            <p className="text-gray-600">Manage customers and suppliers effortlessly</p>
          </div>
        </motion.div>
      </main>

      <footer className="py-6 text-center text-gray-500 text-sm">
        <p>© {new Date().getFullYear()} Xero Chat Assistant. All rights reserved.</p>
      </footer>
    </div>
  );
};

export default HomePage;