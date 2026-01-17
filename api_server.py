"""FastAPI Backend Server for RAG HR Assistant

This module provides REST API endpoints for the RAG query processing system.
It exposes the query processing pipeline through HTTP endpoints for integration
with the Streamlit frontend and other clients.
"""

import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional
from QueryProcessor import query_processor

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="RAG HR Assistant API",
    description="REST API for HR policy question-answering using Retrieval-Augmented Generation",
    version="1.0.0"
)

# Add CORS middleware to allow requests from Streamlit frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins (configure more restrictively in production)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Pydantic models for request/response validation
class QueryRequest(BaseModel):
    """Request model for RAG query endpoint"""
    query: str = Field(..., min_length=1, max_length=1000, description="User's question")
    top_k: Optional[int] = Field(4, ge=1, le=20, description="Number of top documents to retrieve")
    
    class Config:
        json_schema_extra = {
            "example": {
                "query": "What is the company's policy on remote work?",
                "top_k": 4
            }
        }


class QueryResponse(BaseModel):
    """Response model for RAG query endpoint"""
    query: str = Field(..., description="Original user query")
    answer: str = Field(..., description="Generated answer from LLM")
    top_k: int = Field(..., description="Number of documents retrieved")
    status: str = Field("success", description="Status of the query processing")
    
    class Config:
        json_schema_extra = {
            "example": {
                "query": "What is the company's policy on remote work?",
                "answer": "According to the company policy, remote work is allowed...",
                "top_k": 4,
                "status": "success"
            }
        }


class HealthResponse(BaseModel):
    """Response model for health check endpoint"""
    status: str = Field("healthy", description="Health status of the API")
    message: str = Field(..., description="Status message")


# API Endpoints

@app.get("/", tags=["Health"])
async def root():
    """Root endpoint - API information"""
    return {
        "message": "RAG HR Assistant API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """Health check endpoint
    
    Returns:
        HealthResponse: Health status of the API server
    """
    logger.info("Health check requested")
    return HealthResponse(
        status="healthy",
        message="API server is running and ready to process queries"
    )


@app.post("/query", response_model=QueryResponse, tags=["RAG Query"])
async def process_query(request: QueryRequest):
    """Process a user query through the RAG pipeline
    
    Args:
        request (QueryRequest): Query request containing the question and optional top_k parameter
    
    Returns:
        QueryResponse: Generated answer with query metadata
    
    Raises:
        HTTPException: If query processing fails
    
    Examples:
        POST /query
        {
            "query": "What is the company's policy on remote work?",
            "top_k": 4
        }
    """
    logger.info(f"Received query: '{request.query}' (top_k={request.top_k})")
    
    try:
        # Process the query through RAG pipeline
        logger.debug("Starting RAG pipeline processing")
        answer = query_processor(user_query=request.query, top_k=request.top_k)
        logger.info("Query processed successfully")
        
        # Return structured response
        return QueryResponse(
            query=request.query,
            answer=answer,
            top_k=request.top_k,
            status="success"
        )
    
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(
            status_code=400,
            detail=f"Invalid query: {str(e)}"
        )
    
    except Exception as e:
        logger.error(f"Error processing query: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error processing query: {str(e)}"
        )


@app.post("/batch-query", tags=["RAG Query"])
async def process_batch_queries(queries: List[QueryRequest]):
    """Process multiple queries in a batch
    
    Args:
        queries (List[QueryRequest]): List of query requests
    
    Returns:
        List[QueryResponse]: List of responses for each query
    
    Raises:
        HTTPException: If batch processing fails
    """
    logger.info(f"Received batch query request with {len(queries)} queries")
    
    try:
        results = []
        for i, request in enumerate(queries):
            logger.debug(f"Processing batch query {i+1}/{len(queries)}")
            answer = query_processor(user_query=request.query, top_k=request.top_k)
            results.append(QueryResponse(
                query=request.query,
                answer=answer,
                top_k=request.top_k,
                status="success"
            ))
        
        logger.info(f"Batch query processing completed ({len(results)} queries)")
        return results
    
    except Exception as e:
        logger.error(f"Error processing batch queries: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error processing batch queries: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn
    
    logger.info("Starting FastAPI server")
    # Run with: python api_server.py
    # Or: uvicorn api_server:app --reload --host 0.0.0.0 --port 8000
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )
