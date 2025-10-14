"""
Main FastAPI application with API routing and middleware
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.api.endpoints import chat, xero, auth
import os
from src.config.settings import settings

# Create FastAPI application instance
app = FastAPI(
    title="Xero Chatbot API",
    description="API for the chatbot that connects to Xero via JSON-RPC protocol",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(chat.router, prefix="/api", tags=["chat"])
app.include_router(xero.router, prefix="/api", tags=["xero"])
app.include_router(auth.router, prefix="/api", tags=["auth"])

@app.get("/")
def read_root():
    """
    Root endpoint for API health check
    """
    return {"message": "Xero Chatbot API is running"}

@app.get("/health")
def health_check():
    """
    Health check endpoint
    """
    return {"status": "healthy", "service": "xero-chatbot-api"}