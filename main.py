"""
RAG API Service - FastAPI Application
=====================================

This module provides a REST API interface for the RAG system with support for:
- OpenAI-compatible endpoints (/v1/*)
- Ollama-compatible endpoints (/api/*)
- Custom RAG endpoints (/query, /ingest)

The API enables integration with various AI clients including:
- Zed Editor
- LM Studio
- Alpaca
- Open WebUI
- Any OpenAI-compatible client

Author: RAG API Project
License: MIT
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import time
from rag_core import RAGSystem
import uvicorn
import os

# Configuration
DEFAULT_PORT = 8000
RAG_PORT = int(os.getenv("RAG_PORT", DEFAULT_PORT))

# Initialize FastAPI application
app = FastAPI(
    title="RAG API Service",
    description="Retrieval-Augmented Generation API with OpenAI and Ollama compatibility",
    version="1.0.0"
)

# Configure CORS middleware
# WARNING: allow_origins=["*"] is NOT recommended for production
# In production, specify exact origins: allow_origins=["https://yourdomain.com"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # TODO: Restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize RAG System
# Note: For production, consider using FastAPI's dependency injection
# or startup events to manage the RAG system lifecycle
rag = RAGSystem()


# ============================================================================
# Pydantic Models for Request/Response Validation
# ============================================================================

class QueryRequest(BaseModel):
    """Simple query request model for /query endpoint"""
    query: str


class IngestResponse(BaseModel):
    """Response model for document ingestion"""
    status: str
    message: str


class Message(BaseModel):
    """Chat message model (OpenAI/Ollama compatible)"""
    role: str  # "user", "assistant", or "system"
    content: str


class ChatCompletionRequest(BaseModel):
    """OpenAI-compatible chat completion request"""
    model: str = "default"
    messages: List[Message]
    stream: bool = False  # Streaming not yet implemented


class OllamaChatRequest(BaseModel):
    """Ollama-compatible chat request"""
    model: str
    messages: List[Message]
    stream: bool = False  # Streaming not yet implemented


# ============================================================================
# OpenAI-Compatible Endpoints
# ============================================================================

@app.get("/v1/models")
def list_models():
    """
    List available models (OpenAI-compatible endpoint).
    
    Returns:
        JSON object with list of available models
        
    Note:
        This endpoint is required for OpenAI-compatible clients
        to discover available models (e.g., Zed, LM Studio)
    """
    return {
        "object": "list",
        "data": [
            {
                "id": "rag-model",
                "object": "model",
                "created": int(time.time()),
                "owned_by": "local"
            }
        ]
    }


@app.post("/v1/chat/completions")
def chat_completions(request: ChatCompletionRequest):
    """
    OpenAI-compatible chat completions endpoint.
    
    This endpoint enables integration with OpenAI-compatible clients
    such as Zed Editor, LM Studio, and Continue.dev.
    
    Args:
        request: ChatCompletionRequest with model and messages
        
    Returns:
        OpenAI-compatible chat completion response
        
    Raises:
        HTTPException: 400 if no user message found, 500 on processing error
        
    Note:
        - Extracts the last user message as the RAG query
        - Token usage fields are placeholder values (not calculated)
        - Streaming is not yet implemented
    """
    try:
        # Extract the last user message to use as the query
        last_user_message = ""
        for msg in reversed(request.messages):
            if msg.role == "user":
                last_user_message = msg.content
                break
        
        if not last_user_message:
            raise HTTPException(
                status_code=400, 
                detail="No user message found in request"
            )

        # Execute RAG query
        response_text = rag.query(last_user_message)
        
        # Return OpenAI-compatible response format
        return {
            "id": "chatcmpl-" + str(int(time.time())),
            "object": "chat.completion",
            "created": int(time.time()),
            "model": request.model,
            "choices": [{
                "index": 0,
                "message": {
                    "role": "assistant",
                    "content": response_text
                },
                "finish_reason": "stop"
            }],
            "usage": {
                "prompt_tokens": 0,  # TODO: Implement token counting
                "completion_tokens": 0,
                "total_tokens": 0
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# Ollama-Compatible Endpoints
# ============================================================================

@app.get("/api/tags")
def list_ollama_tags():
    """
    List available models (Ollama-compatible endpoint).
    
    Returns:
        JSON object with list of models in Ollama format
        
    Note:
        This endpoint is required for Ollama-compatible clients
        like Alpaca to discover available models
    """
    return {
        "models": [
            {
                "name": "rag-model",
                "model": "rag-model",
                "modified_at": "2023-01-01T00:00:00Z",
                "size": 0,  # Placeholder value
                "digest": "sha256:0000000000000000000000000000000000000000000000000000000000000000",
                "details": {
                    "format": "gguf",
                    "family": "llama",
                    "families": ["llama"],
                    "parameter_size": "7B",
                    "quantization_level": "Q4_0"
                }
            }
        ]
    }


@app.post("/api/chat")
def ollama_chat(request: OllamaChatRequest):
    """
    Ollama-compatible chat endpoint.
    
    This endpoint enables integration with Ollama-compatible clients
    such as Alpaca.
    
    Args:
        request: OllamaChatRequest with model and messages
        
    Returns:
        Ollama-compatible chat response
        
    Raises:
        HTTPException: 400 if no user message found, 500 on processing error
        
    Note:
        - Extracts the last user message as the RAG query
        - Streaming is not yet implemented
    """
    try:
        # Extract the last user message
        last_user_message = ""
        for msg in reversed(request.messages):
            if msg.role == "user":
                last_user_message = msg.content
                break
        
        if not last_user_message:
            raise HTTPException(
                status_code=400, 
                detail="No user message found in request"
            )

        # Execute RAG query
        response_text = rag.query(last_user_message)
        
        # Return Ollama-compatible response format
        return {
            "model": request.model,
            "created_at": time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime()),
            "message": {
                "role": "assistant",
                "content": response_text
            },
            "done": True
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# Custom RAG Endpoints
# ============================================================================

@app.get("/")
def read_root():
    """
    Health check endpoint.
    
    Returns:
        Status message indicating the API is running
    """
    return {
        "status": "online", 
        "message": "RAG API is running"
    }


@app.post("/query")
def query_rag(request: QueryRequest):
    """
    Simple query endpoint for direct RAG queries.
    
    Args:
        request: QueryRequest with query text
        
    Returns:
        JSON object with response text
        
    Raises:
        HTTPException: 500 on processing error
        
    Note:
        This is a simplified endpoint for basic RAG queries
        without chat message formatting
    """
    try:
        response = rag.query(request.query)
        return {"response": response}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/ingest", response_model=IngestResponse)
def ingest_documents():
    """
    Trigger document ingestion from the docs directory.
    
    This endpoint scans the configured document directory for new or
    modified files and adds them to the vector database.
    
    Returns:
        IngestResponse with status and message
        
    Raises:
        HTTPException: 500 on processing error
        
    Note:
        - Only processes .txt and .md files
        - Uses hash-based deduplication to avoid re-processing
        - Automatically updates the vector index
    """
    try:
        result = rag.ingest_documents()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# Application Entry Point
# ============================================================================

if __name__ == "__main__":
    # Run the application with Uvicorn ASGI server
    # For production, use: uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
    print(f"🚀 Starting RAG API on port {RAG_PORT}...")
    uvicorn.run(app, host="0.0.0.0", port=RAG_PORT)
