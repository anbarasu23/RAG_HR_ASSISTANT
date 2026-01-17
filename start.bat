@echo off
REM Quick Start Script for RAG HR Assistant
REM This script launches both the FastAPI backend and Streamlit frontend

echo.
echo ========================================
echo RAG HR Assistant - Quick Start
echo ========================================
echo.

REM Check if required files exist
if not exist "api_server.py" (
    echo Error: api_server.py not found!
    exit /b 1
)

if not exist "streamlit_app.py" (
    echo Error: streamlit_app.py not found!
    exit /b 1
)

if not exist ".env" (
    echo Warning: .env file not found!
    echo Please create .env with your API keys:
    echo   OPENAI_KEY=your-key
    echo   PINECONE_KEY=your-key
    echo   PINECONE_INDEX=your-index
    echo.
)

echo Starting RAG HR Assistant...
echo.

REM Start FastAPI backend in a new window
echo Starting FastAPI Backend Server...
start cmd /k "echo Starting API Server on http://localhost:8000 && echo. && python api_server.py"

REM Wait for backend to start
timeout /t 3

REM Start Streamlit frontend in a new window
echo Starting Streamlit Frontend...
start cmd /k "echo Starting Streamlit on http://localhost:8501 && echo. && streamlit run streamlit_app.py"

echo.
echo ========================================
echo Applications Starting...
echo ========================================
echo.
echo Backend API: http://localhost:8000
echo  - Docs:    http://localhost:8000/docs
echo  - ReDoc:   http://localhost:8000/redoc
echo.
echo Frontend:   http://localhost:8501
echo.
echo Waiting for applications to start...
echo This may take a few seconds...
echo.

timeout /t 5
echo.
echo ========================================
echo Both applications should now be running!
echo ========================================
