#!/bin/bash
# Run RAG API on a specific port
# Usage: ./run.sh [port]

PORT=${1:-8000}

echo "🚀 Starting RAG API on port $PORT..."
echo "-----------------------------------"

# Export for main.py
export RAG_PORT=$PORT

# Run with uvicorn
venv/bin/uvicorn main:app --host 0.0.0.0 --port $PORT
