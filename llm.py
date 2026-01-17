"""LLM Response Generation Module

This module handles communication with OpenAI's GPT models to generate
contextual responses for the RAG system using retrieved documents as context.
"""

import logging
from openai import OpenAI
import os
from dotenv import load_dotenv

# Configure logging for this module
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

# Load environment variables and initialize OpenAI client
load_dotenv()
openai = OpenAI(api_key=os.getenv("OPENAI_KEY"))
logger.debug("OpenAI client initialized")


def generate_response(
    prompt: str,
    context: str,
    model: str = "gpt-4o",
    max_tokens: int = 150
) -> str:
    """Generate LLM response grounded in provided context.
    
    This function implements the "generation" step of the RAG pipeline.
    It uses OpenAI's GPT model to generate responses anchored to the 
    provided context, reducing hallucinations and improving accuracy.
    
    Args:
        prompt (str): The user's question or request
        context (str): Retrieved document context to ground the response.
                      Multiple documents should be separated by newlines.
        model (str): OpenAI model to use (default: "gpt-4o")
                    Options: "gpt-4o", "gpt-4-turbo", "gpt-3.5-turbo"
        max_tokens (int): Maximum response length (default: 150)
    
    Returns:
        str: Generated response based on context and prompt
    
    Raises:
        ValueError: If prompt or context is empty
        Exception: If OpenAI API call fails
    
    Notes:
        - System prompt instructs model to use provided context
        - Response limited to max_tokens to prevent lengthy outputs
        - Temperature set to 0.7 for balanced creativity and consistency
    """
    # Validate inputs
    if not prompt or not isinstance(prompt, str):
        logger.error("Invalid prompt: must be non-empty string")
        raise ValueError("Prompt must be a non-empty string")
    
    if not context or not isinstance(context, str):
        logger.error("Invalid context: must be non-empty string")
        raise ValueError("Context must be a non-empty string")
    
    logger.info(f"Generating response (model={model}, max_tokens={max_tokens})")
    logger.debug(f"Prompt: {len(prompt)} chars, Context: {len(context)} chars")
    
    try:
        # Build system prompt that instructs model to use context
        system_content = (
            "You are a helpful HR assistant. Use the following context to answer the question.\n"
            "If the answer cannot be found in the context, state that clearly.\n"
            "Always be professional and helpful.\n\n"
            "CONTEXT:\n"
            f"{context}"
        )
        
        logger.debug("Calling OpenAI API for chat completion")
        
        # Call OpenAI API with messages array (system + user)
        response = openai.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_content},
                {"role": "user", "content": prompt}
            ],
            max_tokens=max_tokens,
            temperature=0.7  # Balanced between deterministic and creative
        )
        
        # Extract generated text from response
        generated_text = response.choices[0].message.content
        
        logger.info(f"Response generated (tokens used: {response.usage.total_tokens})")
        logger.debug(f"Response length: {len(generated_text)} chars")
        
        return generated_text
    
    except Exception as e:
        logger.error(f"Failed to generate response: {e}", exc_info=True)
        raise