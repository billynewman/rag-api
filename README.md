# RAG API Service

A production-ready Retrieval-Augmented Generation (RAG) API service with support for OpenAI and Ollama-compatible endpoints.

## Features

- 🚀 **FastAPI REST API** with OpenAI and Ollama compatibility
- 🧠 **LlamaIndex** for RAG pipeline orchestration
- 💾 **ChromaDB** for persistent vector storage
- 🦙 **Ollama** for local LLM inference (Llama 3 8B)
- 📝 **Hash-based deduplication** to avoid re-processing unchanged documents
- 🔌 **Multiple client support**: Zed, Alpaca, LM Studio, Open WebUI
- 💬 **Interactive CLI** for terminal-based chat
- 🐳 **Systemd service** for auto-start on boot

## Architecture

```
┌─────────────────┐
│   Client Apps   │  (Zed, Alpaca, Open WebUI, etc.)
└────────┬────────┘
         │ HTTP/REST
┌────────▼────────┐
│   FastAPI API   │  (main.py)
│  - /v1/* (OpenAI)
│  - /api/* (Ollama)
│  - /query, /ingest
└────────┬────────┘
         │
┌────────▼────────┐
│   RAG System    │  (rag_core.py)
│  - Document ingestion
│  - Vector embeddings
│  - Query engine
└────┬────────┬───┘
     │        │
┌────▼───┐ ┌─▼──────┐
│ChromaDB│ │ Ollama │
│(Vector)│ │  (LLM) │
└────────┘ └────────┘
```

## Prerequisites

- **Python 3.12+**
- **Ollama** with models:
  - `llama3` (4.7 GB) - LLM for response generation
  - `mxbai-embed-large` (669 MB) - Embedding model
- **pip** or **pipx** for Python package management

## Installation

### 1. Clone or Navigate to Project

```bash
cd /home/storm/workspaces/rag-api
```

### 2. Create Virtual Environment

```bash
python3 -m venv venv
```

### 3. Install Dependencies

```bash
venv/bin/pip install -r requirements.txt
```

### 4. Install Ollama Models

```bash
ollama pull llama3
ollama pull mxbai-embed-large
```

## Usage

### Starting the API Server

```bash
# Development mode
venv/bin/python3 main.py

# Or with uvicorn directly
venv/bin/uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

### Running on a Different Port

If port 8000 is in use, you can run the API on a different port:

```bash
# Using the helper script
./run.sh 8080

# Or using environment variable
RAG_PORT=8080 venv/bin/python3 main.py
```

### Interactive CLI Chat

```bash
venv/bin/python3 chat.py
```

### Adding Documents

1. Place `.txt` or `.md` files in the `docs/` directory
2. Trigger ingestion:
   ```bash
   curl -X POST http://localhost:8000/ingest
   ```
   Or type `ingest` in the CLI chat

## API Endpoints

### OpenAI-Compatible

- `GET /v1/models` - List available models
- `POST /v1/chat/completions` - Chat completion (OpenAI format)

### Ollama-Compatible

- `GET /api/tags` - List available models
- `POST /api/chat` - Chat completion (Ollama format)

### Custom

- `GET /` - Health check
- `POST /query` - Simple RAG query
- `POST /ingest` - Trigger document ingestion

## Client Configuration

### Zed Editor

Add to `~/.config/zed/settings.json`:

```json
{
  "assistant": {
    "default_model": {
      "provider": "openai",
      "model": "rag-model",
      "api_url": "http://localhost:8000/v1"
    },
    "version": "2"
  }
}
```

### Alpaca

1. Open Alpaca
2. Go to Settings → Server
3. Change server URL to: `http://localhost:8000`

### Open WebUI

```bash
# Install
pipx install open-webui

# Run
OPENAI_API_BASE_URLS='http://localhost:8080/v1' OPENAI_API_KEYS='dummy' open-webui serve --port 3000
```

Then open `http://localhost:3000`

## Systemd Service (Auto-start on Boot)

```bash
# Copy service file
sudo cp rag-api.service /etc/systemd/system/

# Enable and start
sudo systemctl daemon-reload
sudo systemctl enable --now rag-api.service

# Check status
sudo systemctl status rag-api.service
```

## Project Structure

```
rag-api/
├── rag_core.py           # Core RAG system implementation
├── main.py               # FastAPI application
├── chat.py               # Interactive CLI client
├── requirements.txt      # Python dependencies
├── rag-api.service       # Systemd service file
├── docs/                 # Document directory (add your files here)
├── chroma_db/            # ChromaDB persistent storage
├── venv/                 # Python virtual environment
└── README.md             # This file
```

## Configuration

### Environment Variables

- `OPENAI_API_BASE_URLS` - Base URL for OpenAI-compatible clients
- `OPENAI_API_KEYS` - API key (can be any string, not validated)

### RAG System Parameters

Edit `rag_core.py` to customize:

```python
rag = RAGSystem(
    doc_dir="./docs",              # Document directory
    chroma_db_path="./chroma_db",  # Vector DB path
    collection_name="rag_collection"  # Collection name
)
```

### Supported File Types

- `.txt` - Plain text
- `.md` - Markdown

## Development

### Running Tests

```bash
venv/bin/python3 test_api.py
```

### Code Style

- **Docstrings**: Google-style docstrings for all modules, classes, and functions
- **Type Hints**: Full type annotations throughout
- **Comments**: Inline comments for complex logic
- **Error Handling**: Comprehensive try-except blocks with user-friendly messages

## Troubleshooting

### API Server Not Starting

```bash
# Check if port 8000 is in use
lsof -i :8000

# Kill existing process
pkill -f "main.py"
```

### Ollama Connection Issues

```bash
# Check Ollama status
systemctl status ollama

# Restart Ollama
sudo systemctl restart ollama
```

### GPU Memory Errors

If you encounter CUDA out of memory errors:
- Stick with Llama 3 8B (current default)
- Avoid Llama 3.1 8B unless you have >8GB GPU memory

## Performance

- **First query**: 30-60 seconds (model loading)
- **Subsequent queries**: 2-5 seconds
- **Document ingestion**: ~1-2 seconds per document
- **Memory usage**: ~6-8 GB (Llama 3 8B + embeddings)

## Security Notes

⚠️ **Important**: This setup is for local development. For production:

1. **Change CORS settings** in `main.py`:
   ```python
   allow_origins=["https://yourdomain.com"]  # Specific origins only
   ```

2. **Add authentication** (API keys, OAuth, etc.)

3. **Use HTTPS** with proper SSL certificates

4. **Restrict network access** (firewall rules)

5. **Implement rate limiting**

## License

MIT License - See LICENSE file for details

## Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Submit a pull request

## Support

For issues or questions:
- Check `TROUBLESHOOTING.md`
- Review `VALIDATION_REPORT.md`
- See `walkthrough.md` for setup verification

## Acknowledgments

- **LlamaIndex** - RAG framework
- **ChromaDB** - Vector database
- **Ollama** - Local LLM inference
- **FastAPI** - Web framework
