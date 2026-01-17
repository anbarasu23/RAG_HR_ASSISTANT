# RAG HR Assistant - Web Application Guide

This guide explains how to run the RAG HR Assistant with both the FastAPI backend and Streamlit frontend.

## Architecture Overview

```
┌─────────────────────────────┐
│   Streamlit Frontend        │
│   (streamlit_app.py)        │
│   - Chat Interface          │
│   - Query Input             │
│   - Chat History            │
└──────────────┬──────────────┘
               │ HTTP Requests
               │ (POST /query)
               ▼
┌─────────────────────────────┐
│   FastAPI Backend           │
│   (api_server.py)           │
│   - Query Validation        │
│   - RAG Pipeline            │
│   - Response Generation     │
└──────────────┬──────────────┘
               │
        ┌──────┼──────┐
        ▼      ▼      ▼
    ┌──────┐┌──────┐┌──────┐
    │OpenAI││Pinec-││Embedd│
    │(LLM)││one   ││er    │
    └──────┘└──────┘└──────┘
```

## Prerequisites

1. Python 3.8+
2. API Keys:
   - OpenAI API Key (`OPENAI_KEY`)
   - Pinecone API Key (`PINECONE_KEY`)
   - Pinecone Index Name (`PINECONE_INDEX`)

3. Create `.env` file in project root:
```env
OPENAI_KEY=sk-your-key-here
PINECONE_KEY=your-pinecone-key
PINECONE_INDEX=hr-policies
```

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

## Running the Application

### Option 1: Separate Terminals (Recommended for Development)

#### Terminal 1: Start FastAPI Backend Server
```bash
# Using direct python
python api_server.py

# Or using uvicorn with auto-reload
uvicorn api_server:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- **API Server**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs (Swagger UI)
- **Alternative Docs**: http://localhost:8000/redoc (ReDoc)

#### Terminal 2: Start Streamlit Frontend
```bash
streamlit run streamlit_app.py
```

The Streamlit app will open at:
- **Frontend**: http://localhost:8501

### Option 2: Docker Compose (Production)

Create a `docker-compose.yml` file:

```yaml
version: '3.8'

services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - OPENAI_KEY=${OPENAI_KEY}
      - PINECONE_KEY=${PINECONE_KEY}
      - PINECONE_INDEX=${PINECONE_INDEX}
    command: uvicorn api_server:app --host 0.0.0.0 --port 8000

  frontend:
    build: .
    ports:
      - "8501:8501"
    environment:
      - OPENAI_KEY=${OPENAI_KEY}
      - PINECONE_KEY=${PINECONE_KEY}
      - PINECONE_INDEX=${PINECONE_INDEX}
    command: streamlit run streamlit_app.py
```

Then run:
```bash
docker-compose up
```

## API Endpoints

### Health Check
```bash
GET /health
```

Response:
```json
{
  "status": "healthy",
  "message": "API server is running and ready to process queries"
}
```

### Query Endpoint
```bash
POST /query
Content-Type: application/json

{
  "query": "What is the remote work policy?",
  "top_k": 4
}
```

Response:
```json
{
  "query": "What is the remote work policy?",
  "answer": "According to our HR policies, remote work is allowed...",
  "top_k": 4,
  "status": "success"
}
```

### Batch Query Endpoint
```bash
POST /batch-query
Content-Type: application/json

[
  {"query": "Query 1", "top_k": 4},
  {"query": "Query 2", "top_k": 4}
]
```

## Using the Streamlit Interface

### Main Features

1. **Chat Interface**
   - Ask questions in natural language
   - View chat history with timestamps
   - See assistant responses in real-time

2. **Settings Sidebar**
   - Adjust `top_k` parameter (1-10 documents)
   - Check API connection status
   - Clear or export chat history

3. **Example Queries**
   - Click preset questions to quickly test the system
   - Great for exploring HR policy topics

### Controls

- **Send**: Submit your query
- **Refresh**: Check API connection status
- **Clear Chat**: Remove all chat history
- **Export Chat**: Download chat transcript as `.txt` file

## Testing the API

### Using curl

```bash
# Health check
curl http://localhost:8000/health

# Single query
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is the remote work policy?",
    "top_k": 4
  }'

# Batch queries
curl -X POST http://localhost:8000/batch-query \
  -H "Content-Type: application/json" \
  -d '[
    {"query": "Query 1", "top_k": 4},
    {"query": "Query 2", "top_k": 4}
  ]'
```

### Using Python requests

```python
import requests

# Single query
response = requests.post(
    'http://localhost:8000/query',
    json={
        'query': 'What is the remote work policy?',
        'top_k': 4
    }
)
print(response.json())

# Batch queries
responses = requests.post(
    'http://localhost:8000/batch-query',
    json=[
        {'query': 'Query 1', 'top_k': 4},
        {'query': 'Query 2', 'top_k': 4}
    ]
)
print(responses.json())
```

## Troubleshooting

### "API Not Connected" Error

1. Check if FastAPI server is running:
   ```bash
   curl http://localhost:8000/health
   ```

2. If not running, start it:
   ```bash
   python api_server.py
   ```

3. Check port availability (8000 might be in use):
   ```bash
   # Windows
   netstat -ano | findstr :8000
   
   # Linux/Mac
   lsof -i :8000
   ```

### Timeout Errors

- Increase timeout if queries take longer than 30 seconds
- Modify `timeout=30` in `streamlit_app.py` if needed

### Connection Refused

- Ensure both applications are running in separate terminals
- Check firewall settings allowing localhost connections
- Verify no typos in API URL (default: `http://localhost:8000`)

## Performance Tips

1. **Optimize top_k**: 
   - Lower values (1-3) are faster but less comprehensive
   - Higher values (5-10) are slower but more thorough

2. **Batch Processing**:
   - Use `/batch-query` endpoint for multiple queries
   - More efficient than sequential individual requests

3. **API Response Times**:
   - First query: ~5-10 seconds (LLM initialization)
   - Subsequent queries: ~2-5 seconds each

## Development

### File Structure
```
RAG_HR_ASSISTANT/
├── api_server.py           # FastAPI backend
├── streamlit_app.py        # Streamlit frontend
├── QueryProcessor.py       # RAG query processor
├── embedder.py            # Vector embeddings
├── vectorstore.py         # Pinecone integration
├── llm.py                 # LLM response generation
├── requirements.txt       # Python dependencies
└── README_WEB.md         # This file
```

### Adding New Features

To extend the API with new endpoints:

1. Create new route in `api_server.py`:
```python
@app.post("/new-endpoint")
async def new_endpoint(request: RequestModel):
    # Implementation
    pass
```

2. Update Streamlit UI in `streamlit_app.py` to use new endpoint

3. Test with curl or the Swagger UI at `/docs`

## Security Considerations (Production)

1. **CORS**: Currently allows all origins. Restrict in production:
   ```python
   allow_origins=["https://yourdomain.com"]
   ```

2. **Authentication**: Add API key validation:
   ```python
   from fastapi.security import HTTPBearer
   ```

3. **Rate Limiting**: Use `slowapi` package to prevent abuse

4. **HTTPS**: Use reverse proxy (nginx) for SSL/TLS

5. **Environment Variables**: Never hardcode credentials

## Monitoring & Logging

Both applications generate detailed logs. Check them for debugging:

**FastAPI logs**: Console output from `python api_server.py`

**Streamlit logs**: Console output from `streamlit run streamlit_app.py`

Enable more detailed logging by modifying `logging.basicConfig()` level to `DEBUG`.

## Next Steps

1. ✅ Run both applications
2. ✅ Test with example queries in Streamlit UI
3. ✅ Verify responses are accurate and helpful
4. ✅ Optimize top_k based on response quality
5. ✅ Deploy to production with proper security

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review API documentation at `http://localhost:8000/docs`
3. Check logs for error messages
4. Verify `.env` file has correct credentials
