# Troubleshooting Client Connections

## Server Status ✅
- API is running on `http://localhost:8000`
- `/api/tags` endpoint: Working
- `/v1/models` endpoint: Working
- Model `rag-model` is available

## Zed Configuration

### Step 1: Verify Settings
Your Zed settings are correctly configured at `/home/storm/.config/zed/settings.json`

### Step 2: Restart Zed
**IMPORTANT**: You must completely quit and restart Zed:
```bash
# Kill all Zed processes
pkill -9 zed

# Then reopen Zed from your applications menu
```

### Step 3: Check Assistant Panel
1. Open Zed
2. Press `Ctrl+Shift+P` (Command Palette)
3. Type "assistant" and select "Toggle Assistant Panel"
4. Look for model selection dropdown - `rag-model` should appear

### Alternative Zed Config
If the model still doesn't appear, try this updated config:
```json
{
  "assistant": {
    "version": "2",
    "default_model": {
      "provider": "openai",
      "model": "rag-model",
      "api_url": "http://localhost:8000/v1"
    }
  },
  "language_models": {
    "openai": {
      "api_url": "http://localhost:8000/v1",
      "available_models": [
        {
          "name": "rag-model",
          "max_tokens": 4096
        }
      ]
    }
  }
}
```

## Alpaca Configuration

### Step 1: Find Server Settings
1. Open Alpaca
2. Click the **hamburger menu** (☰) or **Settings** icon
3. Look for **"Preferences"** or **"Settings"**
4. Find **"Server"**, **"Connection"**, or **"Ollama Server"** section

### Step 2: Change Server URL
Change from: `http://localhost:11434`
To: `http://localhost:8000`

### Step 3: Restart Alpaca
Completely close and reopen Alpaca

### Step 4: Select Model
In the chat interface, click the model dropdown and select `rag-model`

## Manual Testing

Test the endpoints directly to confirm they work:

```bash
# Test Ollama format (for Alpaca)
curl http://localhost:8000/api/tags

# Test OpenAI format (for Zed)
curl http://localhost:8000/v1/models

# Test actual chat
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"model": "rag-model", "messages": [{"role": "user", "content": "hello"}]}'
```

## Common Issues

### Issue: "Connection refused"
**Solution**: Check if the server is running:
```bash
curl http://localhost:8000
# Should return: {"status":"online","message":"RAG API is running"}
```

If not running, start it:
```bash
cd /home/storm/.gemini/antigravity/playground/swift-radiation
venv/bin/python3 main.py
```

### Issue: "No models available"
**Solution**: 
1. Verify endpoints work (see Manual Testing above)
2. Completely restart the client application
3. Clear client cache if available

### Issue: Zed shows error "Invalid API key"
**Solution**: Add a dummy API key to settings:
```json
{
  "assistant": {
    "version": "2",
    "default_model": {
      "provider": "openai",
      "model": "rag-model",
      "api_url": "http://localhost:8000/v1",
      "api_key": "dummy"
    }
  }
}
```
