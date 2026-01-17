# RAG HR Assistant - Docker Deployment Guide

## Docker Setup

This guide explains how to run the RAG HR Assistant using Docker and Docker Compose.

## Prerequisites

1. **Docker** - https://docs.docker.com/get-docker/
2. **Docker Compose** - Usually included with Docker Desktop
3. **Environment variables** - Create `.env` file

## Quick Start with Docker Compose

### 1. Create `.env` file
```env
OPENAI_KEY=sk-your-key-here
PINECONE_KEY=your-pinecone-key
PINECONE_INDEX=hr-policies
```

### 2. Start the application
```bash
docker-compose up -d
```

### 3. Access the application
- **Frontend**: http://localhost:8501
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

### 4. Stop the application
```bash
docker-compose down
```

## Building Individual Docker Images

### Build API Image
```bash
docker build -t rag-assistant-api:latest .
```

### Build Frontend Image
```bash
docker build -t rag-assistant-frontend:latest .
```

### Run API Container
```bash
docker run -d \
  -p 8000:8000 \
  -e OPENAI_KEY=sk-your-key \
  -e PINECONE_KEY=your-key \
  -e PINECONE_INDEX=hr-policies \
  --name rag-api \
  rag-assistant-api:latest
```

### Run Frontend Container
```bash
docker run -d \
  -p 8501:8501 \
  -e OPENAI_KEY=sk-your-key \
  -e PINECONE_KEY=your-key \
  -e PINECONE_INDEX=hr-policies 
  --link rag-api \
  --name rag-frontend \
  rag-assistant-frontend:latest
```

## Docker Compose Services

The `docker-compose.yml` file defines:

### API Service
- **Port**: 8000
- **Health Check**: Every 30 seconds
- **Restart**: Unless stopped
- **Network**: rag-network
- **Logging**: JSON file driver (10MB max)

### Frontend Service
- **Port**: 8501
- **Depends On**: API (waits for health check)
- **Restart**: Unless stopped
- **Network**: rag-network
- **Logging**: JSON file driver (10MB max)

## Common Docker Compose Commands

```bash
# Start in background (detached mode)
docker-compose up -d

# View running containers
docker-compose ps

# View logs for all services
docker-compose logs -f

# View logs for specific service
docker-compose logs -f api
docker-compose logs -f frontend

# Stop services
docker-compose stop

# Stop and remove containers
docker-compose down

# Rebuild images
docker-compose build --no-cache

# Restart services
docker-compose restart

# Execute command in running container
docker-compose exec api bash
docker-compose exec frontend bash
```

## Environment Variables

Create a `.env` file in the project root:

```env
# OpenAI Configuration
OPENAI_KEY=sk-your-openai-api-key

# Pinecone Configuration
PINECONE_KEY=your-pinecone-api-key
PINECONE_INDEX=hr-policies

# Optional: API Configuration
API_HOST=0.0.0.0
API_PORT=8000

# Optional: Streamlit Configuration
STREAMLIT_SERVER_PORT=8501
STREAMLIT_SERVER_ADDRESS=0.0.0.0
```

## Docker Network

The compose file creates a `rag-network` bridge network that allows:
- Containers to communicate by service name
- Frontend to reach API at `http://api:8000`
- Isolation from other networks

## Health Checks

### API Health Check
- **Endpoint**: `GET /health`
- **Interval**: 30 seconds
- **Timeout**: 10 seconds
- **Retries**: 3
- **Start Period**: 5 seconds

### Frontend Dependency
- **Waits For**: API to be healthy
- **Ensures**: API is ready before starting frontend

## Logging

Both services log to JSON files with limits:
- **Max Size**: 10MB per file
- **Max Files**: 3 files per service
- **Location**: Inside container (can be mounted)

To view logs:
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f api
docker-compose logs -f frontend

# Last 50 lines
docker-compose logs --tail=50

# Timestamps enabled
docker-compose logs -f -t
```

## Volumes

The compose file mounts a `logs` directory:
```yaml
volumes:
  - ./logs:/app/logs
```

This allows persistent logging outside containers.

## Networking

### Service Communication
```
Streamlit Frontend (8501)
        ↓
      [rag-network bridge]
        ↓
  FastAPI Backend (8000)
```

Services can reach each other by hostname:
- Frontend → API: `http://api:8000`
- External → API: `http://localhost:8000`
- External → Frontend: `http://localhost:8501`

## Production Considerations

### Security
```yaml
# Restrict CORS in api_server.py
allow_origins=["https://yourdomain.com"]

# Add authentication
# Use nginx reverse proxy with SSL
# Add rate limiting with slowapi
```

### Performance
```yaml
# Add resource limits
services:
  api:
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 4G
        reservations:
          cpus: '1'
          memory: 2G
```

### Scaling
```yaml
# Use Docker Swarm or Kubernetes
# Multiple API replicas with load balancer
# Separate data volumes for persistence
```

## Troubleshooting

### Container won't start
```bash
# Check logs
docker-compose logs api
docker-compose logs frontend

# Verify image exists
docker images | grep rag
```

### Connection refused
```bash
# Check if containers are running
docker-compose ps

# Check container network
docker network ls
docker network inspect rag_rag-network
```

### API not responding
```bash
# Test health endpoint
docker-compose exec api curl http://localhost:8000/health

# Check API logs
docker-compose logs api -f
```

### High resource usage
```bash
# Check container stats
docker stats

# Set resource limits in compose file
# Reduce parallel processing
```

## Cleaning Up

```bash
# Stop and remove containers
docker-compose down

# Remove volumes
docker-compose down -v

# Remove all images
docker-compose down --rmi all

# Prune unused Docker resources
docker system prune -a
```

## Advanced Usage

### Override compose settings
```bash
# Use multiple compose files
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up

# Set environment variables
docker-compose --env-file .env.prod up
```

### Build with specific Python version
Edit Dockerfile:
```dockerfile
FROM python:3.11-slim  # Change version
```

### Multi-stage builds for optimization
```dockerfile
FROM python:3.10-slim as builder
# Build stage

FROM python:3.10-slim
# Runtime stage (smaller final image)
```

## References

- **Docker Documentation**: https://docs.docker.com/
- **Docker Compose**: https://docs.docker.com/compose/
- **Best Practices**: https://docs.docker.com/develop/dev-best-practices/

---

**Status**: Docker setup ready for deployment! 🐳
