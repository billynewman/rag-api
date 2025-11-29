# LM Studio Configuration

## Method 1: Use as OpenAI-Compatible Client

LM Studio can connect to OpenAI-compatible APIs:

1. **Open LM Studio**
2. **Go to the "Developer" tab** (or "Local Server" section)
3. **Look for "External Server" or "Custom Endpoint" settings**
4. **Configure:**
   - **Base URL**: `http://localhost:8000/v1`
   - **API Key**: `dummy` (or leave blank if not required)

## Method 2: Use LM Studio's Chat Interface

Some versions of LM Studio allow you to configure custom model endpoints:

1. Open **LM Studio**
2. Go to **Settings** → **Models** or **Servers**
3. Add a new server:
   - **Name**: RAG API
   - **URL**: `http://localhost:8000/v1`
   - **Type**: OpenAI Compatible
4. Save and refresh the model list

## Testing the Connection

You can test if LM Studio can reach your API:

```bash
# This is what LM Studio will call
curl http://localhost:8000/v1/models
```

Expected response:
```json
{
  "object": "list",
  "data": [
    {
      "id": "rag-model",
      "object": "model",
      "created": 1763701023,
      "owned_by": "local"
    }
  ]
}
```

## Alternative: Use LM Studio CLI

If LM Studio has a CLI, you can use it like this:
```bash
lmstudio chat --server http://localhost:8000/v1 --model rag-model
```

## Note

LM Studio is primarily designed to:
- Download and run local models
- Serve models via its own API

If you want to use LM Studio to *access* your RAG API, you'll need to check if your version supports external/custom endpoints. Check LM Studio's documentation or settings for "Custom API" or "External Server" options.
