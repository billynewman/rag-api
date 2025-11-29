#!/usr/bin/env python3
"""
RAG API Interactive CLI Client
==============================

This script provides a terminal-based chat interface for the RAG API.
It connects to the FastAPI server and provides an interactive REPL
for querying the RAG system.

Features:
- Auto-connects to local RAG API server
- Auto-ingests new documents on startup
- Interactive chat loop with command support
- Error handling and user-friendly messages

Usage:
    python3 chat.py
    
    or with venv:
    venv/bin/python3 chat.py

Commands:
    - Type any question to query the RAG system
    - Type 'ingest' to manually trigger document ingestion
    - Type 'exit', 'quit', or 'q' to quit

Author: RAG API Project
License: MIT
"""

import requests
import sys

# Configuration
API_URL = "http://localhost:8000"


def check_server() -> bool:
    """
    Verify that the RAG API server is running and accessible.
    
    Returns:
        True if server is reachable, False otherwise
        
    Note:
        Prints user-friendly error messages if server is not running
    """
    try:
        response = requests.get(f"{API_URL}/")
        if response.status_code == 200:
            print("✅ Connected to RAG API server")
            return True
    except requests.exceptions.ConnectionError:
        print("❌ Error: API server not running!")
        print("Start it with: venv/bin/python3 main.py")
        return False
    return False


def ingest_documents() -> None:
    """
    Trigger document ingestion via the /ingest endpoint.
    
    This function calls the API to scan for new documents in the
    configured docs directory and add them to the vector database.
    
    Note:
        Prints status messages to inform the user of the result
    """
    print("\\n📦 Checking for new documents...")
    try:
        response = requests.post(f"{API_URL}/ingest")
        result = response.json()
        print(f"✅ {result['message']}")
    except Exception as e:
        print(f"❌ Error: {e}")


def chat() -> None:
    """
    Interactive chat loop for querying the RAG system.
    
    This function provides a REPL (Read-Eval-Print Loop) interface
    where users can:
    - Ask questions to the RAG system
    - Manually trigger document ingestion
    - Exit the program
    
    The loop continues until the user types an exit command or
    presses Ctrl+C.
    
    Note:
        Uses the Ollama-compatible /api/chat endpoint for queries
    """
    print("\\n🤖 RAG system is ready! Ask questions.\\n")
    print("Commands:")
    print("  - Type your question and press Enter")
    print("  - Type 'ingest' to scan for new documents")
    print("  - Type 'exit', 'quit', or 'q' to quit\\n")
    
    while True:
        try:
            # Get user input
            query = input("You: ").strip()
            
            # Skip empty queries
            if not query:
                continue
            
            # Handle exit commands
            if query.lower() in ("exit", "quit", "q"):
                print("👋 Goodbye!")
                break
            
            # Handle ingest command
            if query.lower() == "ingest":
                ingest_documents()
                continue
            
            # Send query to API using Ollama-compatible endpoint
            response = requests.post(
                f"{API_URL}/api/chat",
                json={
                    "model": "rag-model",
                    "messages": [{"role": "user", "content": query}]
                }
            )
            
            # Display response or error
            if response.status_code == 200:
                result = response.json()
                print(f"\\nAssistant: {result['message']['content']}\\n")
            else:
                print(f"❌ Error: {response.status_code} - {response.text}\\n")
                
        except KeyboardInterrupt:
            # Handle Ctrl+C gracefully
            print("\\n👋 Goodbye!")
            break
        except Exception as e:
            # Handle unexpected errors
            print(f"❌ Error: {e}\\n")


def main() -> None:
    """
    Main entry point for the CLI application.
    
    This function:
    1. Checks if the API server is running
    2. Auto-ingests documents on startup
    3. Starts the interactive chat loop
    
    Exits with code 1 if the server is not reachable.
    """
    if check_server():
        # Auto-ingest on startup to catch any new documents
        ingest_documents()
        # Start interactive chat
        chat()
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()
