# Open WebUI Setup Guide

Since Docker is not installed on your system, here are two options:

## Option 1: Install with pip (Recommended)

```bash
# Install Open WebUI
pip install open-webui

# Set environment variables for your RAG API
export OPENAI_API_BASE_URLS="http://localhost:8000/v1"
export OPENAI_API_KEYS="dummy"

# Start Open WebUI
open-webui serve --port 3000
```

Then open: **http://localhost:3000**

## Option 2: Install Docker (for better isolation)

```bash
# Install Docker
sudo apt update
sudo apt install docker.io

# Add your user to docker group
sudo usermod -aG docker $USER

# Log out and back in, then run:
./setup_open_webui.sh
```

## Manual Configuration (if needed)

If Open WebUI doesn't auto-detect your RAG API:

1. Open **http://localhost:3000**
2. Go to **Settings** → **Connections**
3. Add OpenAI API:
   - **Base URL**: `http://localhost:8000/v1`
   - **API Key**: `dummy`
4. Save and select `rag-model` from the dropdown

## Quick Start (No Installation)

You can also use the terminal chat interface:
```bash
cd /home/storm/.gemini/antigravity/playground/swift-radiation
venv/bin/python3 chat.py
```

Or connect with:
- **Alpaca** (change server to `http://localhost:8000`)
- **Zed** (already configured)
