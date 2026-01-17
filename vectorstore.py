"""Vector Store Module - Pinecone Integration

This module handles all interactions with the Pinecone vector database.
It provides functions to:
1. Store document embeddings with metadata
2. Query similar documents based on vector similarity
"""

import logging
from pinecone import Pinecone
from dotenv import load_dotenv
import os
from typing import List, Dict, Any

# Configure logging for this module
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

# Load environment variables
load_dotenv()
pinecone_api_key = os.getenv("PINECONE_KEY")
pinecone_index = os.getenv("PINECONE_INDEX")

# Initialize Pinecone client and get index reference
logger.debug(f"Initializing Pinecone index: {pinecone_index}")
pinecone_client = Pinecone(api_key=pinecone_api_key)
index = pinecone_client.Index(pinecone_index)
logger.info(f"Connected to Pinecone index: {pinecone_index}")


def store_in_vectorstore(chunks: List[str], embeddings: List[List[float]]) -> None:
    """Store document chunks and their embeddings in Pinecone.
    
    Args:
        chunks (List[str]): List of text chunks to store
        embeddings (List[List[float]]): Corresponding vector embeddings
    
    Raises:
        ValueError: If chunks and embeddings lengths don't match
        Exception: If Pinecone API call fails
    
    Notes:
        - Vectors are identified by their index position (str(i))
        - Original text stored as metadata for context retrieval
        - Uses upsert to create or update existing vectors
    """
    if len(chunks) != len(embeddings):
        logger.error(f"Length mismatch: {len(chunks)} chunks vs {len(embeddings)} embeddings")
        raise ValueError("Chunks and embeddings must have same length")
    
    logger.info(f"Storing {len(chunks)} vectors in Pinecone")
    
    try:
        for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
            # Upsert vector: (id, embedding_vector, metadata_dict)
            index.upsert(vectors=[(str(i), embedding, {"text": chunk})])
            if (i + 1) % 10 == 0:
                logger.debug(f"Stored {i + 1}/{len(chunks)} vectors")
        
        logger.info(f"Successfully stored all {len(chunks)} vectors")
    
    except Exception as e:
        logger.error(f"Failed to store vectors: {e}", exc_info=True)
        raise


def query_vectorstore(query_embedding: List[float], top_k: int = 4) -> List[Dict[str, Any]]:
    """Query vector store for semantically similar documents.
    
    Args:
        query_embedding (List[float]): Vector embedding of the query
        top_k (int): Number of top similar documents to retrieve (default: 4)
    
    Returns:
        List[Dict[str, Any]]: List of matches with similarity scores and metadata.
                              Each match contains:
                              - 'id': vector identifier
                              - 'score': similarity score (0-1, higher is better)
                              - 'metadata': dict with original chunk text
    
    Raises:
        Exception: If Pinecone API call fails
    
    Notes:
        - Uses cosine similarity for vector comparison
        - Results returned in descending order of similarity
        - Metadata includes original chunk text for RAG context
    """
    logger.debug(f"Querying vector store (top_k={top_k})")
    
    try:
        # Query Pinecone using the query vector
        response = index.query(
            vector=query_embedding,      # Query vector (1536 dimensions)
            top_k=top_k,                # Number of results to return
            include_metadata=True        # Include metadata (original text)
        )
        
        matches = response['matches']
        logger.info(f"Query returned {len(matches)} matches")
        
        # Log match scores for debugging and monitoring
        for i, match in enumerate(matches):
            score = match.get('score', 'N/A')
            logger.debug(f"Match {i+1}: similarity_score={score}")
        
        return matches
    
    except Exception as e:
        logger.error(f"Failed to query vector store: {e}", exc_info=True)
        raise