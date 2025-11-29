#!/bin/bash
# Open WebUI Setup Script (pip version) for RAG API
# This script installs and configures Open WebUI without Docker

set -e

echo "🚀 Open WebUI Setup for RAG API (pip version)"
echo "=============================================="
echo ""

# Check if RAG API is running
if ! curl -s http://localhost:8000/ > /dev/null; then
    echo "⚠️  RAG API is not running on port 8000"
    echo "Starting RAG API..."
    cd /home/storm/workspaces/rag-api
    venv/bin/python3 main.py > server.log 2>&1 &
    sleep 3
    if curl -s http://localhost:8000/ > /dev/null; then
        echo "✅ RAG API started"
    else
        echo "❌ Failed to start RAG API"
        exit 1
    fi
else
    echo "✅ RAG API is running"
fi

# Install Open WebUI
echo ""
echo "📦 Installing Open WebUI..."
pip install open-webui

# Create configuration directory
mkdir -p ~/.open-webui

# Create environment file for configuration
cat > ~/.open-webui/env << EOF
OPENAI_API_BASE_URLS=http://localhost:8000/v1
OPENAI_API_KEYS=dummy
WEBUI_AUTH=False
EOF

echo ""
echo "✅ Installation Complete!"
echo "========================="
echo ""
echo "🚀 To start Open WebUI, run:"
echo "   open-webui serve --port 3000"
echo ""
echo "📍 Then open: http://localhost:3000"
echo "📍 RAG API: http://localhost:8000"
echo ""
echo "💡 The 'rag-model' will be available in the model dropdown"
echo ""
