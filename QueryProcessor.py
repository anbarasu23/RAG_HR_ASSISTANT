"""Query Processor Module - RAG Pipeline Query Handler

This module implements the query processing pipeline for the RAG (Retrieval-Augmented Generation)
system. It orchestrates the flow from user query to final response by:
1. Converting user query to embeddings
2. Retrieving relevant documents from vector store
3. Generating LLM response with retrieved context
"""

import logging
from llm import generate_response
from embedder import get_embedding
from vectorstore import query_vectorstore
from typing import List

# Configure logging for this module
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


def query_processor(user_query: str, top_k: int = 4) -> str:
    """Process a user query through the RAG pipeline.
    
    Args:
        user_query (str): The user's natural language question
        top_k (int): Number of top matching documents to retrieve (default: 4)
    
    Returns:
        str: Generated response based on retrieved context and LLM
    
    Raises:
        ValueError: If user_query is empty or None
        Exception: If any stage of the pipeline fails
    """
    logger.info(f"Starting query processing for: '{user_query}'")
    
    try:
        # Step 1: Convert user query to vector embedding for semantic search
        logger.debug(f"Generating embedding for query (top_k={top_k})")
        query_embedding = get_embedding(user_query)
        logger.debug(f"Query embedding generated (dimension: {len(query_embedding)})")
        
        # Step 2: Retrieve relevant documents from vector store using cosine similarity
        logger.debug(f"Querying vector store for top {top_k} matches")
        matches = query_vectorstore(query_embedding, top_k=top_k)
        logger.info(f"Retrieved {len(matches)} matching documents")
        
        # Step 3: Extract text content from retrieved matches
        context_texts = [match['metadata']['text'] for match in matches]
        combined_context = "\n---\n".join(context_texts)
        logger.debug(f"Context compiled from {len(context_texts)} documents")
        
        # Step 4: Generate response using LLM with retrieved context as grounding
        logger.debug("Generating LLM response with context")
        response = generate_response(user_query, combined_context)
        logger.info(f"Response generated successfully")
        
        return response
    
    except Exception as e:
        logger.error(f"Error during query processing: {e}", exc_info=True)
        raise


if __name__ == "__main__":
    # Configure logging for main execution
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    logger.info("Starting QueryProcessor demonstration")
    sample_query = "What is the company's policy on remote work?"
    
    try:
        answer = query_processor(sample_query)
        logger.info("Query processing completed successfully")
        print("\n" + "="*60)
        print(f"Question: {sample_query}")
        print("="*60)
        print(f"Answer: {answer}")
        print("="*60 + "\n")
    except Exception as e:
        logger.error(f"Failed to process query: {e}")
        print(f"Error: {e}")