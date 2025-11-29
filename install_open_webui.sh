#!/bin/bash
# Quick Open WebUI Installation Script

echo "🚀 Installing Open WebUI..."
echo ""

# Install pipx
echo "📦 Installing pipx..."
sudo apt install -y pipx

# Ensure pipx path is set
pipx ensurepath

# Install Open WebUI
echo ""
echo "📦 Installing Open WebUI..."
pipx install open-webui

echo ""
echo "✅ Installation complete!"
echo ""
echo "🚀 To start Open WebUI, run:"
echo ""
echo "   OPENAI_API_BASE_URLS='http://localhost:8000/v1' OPENAI_API_KEYS='dummy' open-webui serve --port 3000"
echo ""
echo "Then open: http://localhost:3000"
echo ""
