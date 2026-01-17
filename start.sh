#!/bin/bash

# Quick Start Script for RAG HR Assistant
# This script launches both the FastAPI backend and Streamlit frontend

echo ""
echo "========================================"
echo "RAG HR Assistant - Quick Start"
echo "========================================"
echo ""

# Check if required files exist
if [ ! -f "api_server.py" ]; then
    echo "Error: api_server.py not found!"
    exit 1
fi

if [ ! -f "streamlit_app.py" ]; then
    echo "Error: streamlit_app.py not found!"
    exit 1
fi

if [ ! -f ".env" ]; then
    echo "Warning: .env file not found!"
    echo "Please create .env with your API keys:"
    echo "  OPENAI_KEY=your-key"
    echo "  PINECONE_KEY=your-key"
    echo "  PINECONE_INDEX=your-index"
    echo ""
fi

echo "Starting RAG HR Assistant..."
echo ""

# Function to check if port is in use
check_port() {
    if netstat -tulpn 2>/dev/null | grep ":$1 " | grep LISTEN > /dev/null; then
        return 0
    else
        return 1
    fi
}

# Check if ports are available
if check_port 8000; then
    echo "Warning: Port 8000 is already in use!"
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

if check_port 8501; then
    echo "Warning: Port 8501 is already in use!"
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Start FastAPI backend in background
echo "Starting FastAPI Backend Server..."
python api_server.py > api_server.log 2>&1 &
API_PID=$!
echo "  - Process ID: $API_PID"
echo "  - Logs: api_server.log"

# Wait for backend to start
sleep 3

# Start Streamlit frontend
echo "Starting Streamlit Frontend..."
streamlit run streamlit_app.py

# Clean up backend when script exits
trap "kill $API_PID 2>/dev/null" EXIT

echo ""
echo "========================================"
echo "Shutting down RAG HR Assistant..."
echo "========================================"
