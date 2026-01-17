"""Streamlit Frontend for RAG HR Assistant

This module provides an interactive web interface for the RAG HR Assistant.
Users can ask HR policy questions in a chat-like interface and receive
contextual answers powered by the RAG pipeline.
"""

import streamlit as st
import requests
import logging
from typing import List, Dict, Any
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ============================================================================
# Configuration
# ============================================================================

# API Server Configuration
API_BASE_URL = "http://localhost:8000"
HEALTH_CHECK_ENDPOINT = f"{API_BASE_URL}/health"
QUERY_ENDPOINT = f"{API_BASE_URL}/query"

# Streamlit Page Configuration
st.set_page_config(
    page_title="RAG HR Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better UI
st.markdown("""
<style>
    .stChatMessage {
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 0.5rem;
    }
    
    .user-message {
        background-color: #e3f2fd;
        color: #1565c0;
    }
    
    .assistant-message {
        background-color: #f3e5f5;
        color: #6a1b9a;
    }
    
    .error-message {
        background-color: #ffebee;
        color: #c62828;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================================
# Session State Management
# ============================================================================

if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []

if 'api_connected' not in st.session_state:
    st.session_state.api_connected = False

if 'connection_message' not in st.session_state:
    st.session_state.connection_message = "Not connected"


# ============================================================================
# Helper Functions
# ============================================================================

def check_api_health() -> bool:
    """Check if the FastAPI server is running and healthy
    
    Returns:
        bool: True if API is healthy, False otherwise
    """
    try:
        response = requests.get(HEALTH_CHECK_ENDPOINT, timeout=2)
        return response.status_code == 200
    except requests.exceptions.ConnectionError:
        logger.warning("Failed to connect to API server")
        return False
    except Exception as e:
        logger.error(f"Error checking API health: {e}")
        return False


def send_query_to_api(query: str, top_k: int = 4) -> Dict[str, Any]:
    """Send a query to the FastAPI backend and get response
    
    Args:
        query (str): User's question
        top_k (int): Number of top documents to retrieve
    
    Returns:
        Dict[str, Any]: API response containing answer and metadata
    
    Raises:
        requests.exceptions.RequestException: If API call fails
    """
    logger.info(f"Sending query to API: {query}")
    
    payload = {
        "query": query,
        "top_k": top_k
    }
    
    response = requests.post(
        QUERY_ENDPOINT,
        json=payload,
        timeout=30  # 30 second timeout for LLM response generation
    )
    response.raise_for_status()
    
    return response.json()


def format_message(role: str, content: str, timestamp: str = None) -> Dict[str, Any]:
    """Format a chat message with metadata
    
    Args:
        role (str): "user" or "assistant"
        content (str): Message content
        timestamp (str): Message timestamp
    
    Returns:
        Dict[str, Any]: Formatted message dict
    """
    return {
        "role": role,
        "content": content,
        "timestamp": timestamp or datetime.now().strftime("%H:%M:%S")
    }


# ============================================================================
# Sidebar Configuration
# ============================================================================

with st.sidebar:
    st.title("⚙️ Settings")
    
    # API Connection Status
    st.subheader("API Connection Status")
    
    col1, col2 = st.columns([3, 1])
    with col1:
        if st.session_state.api_connected:
            st.success("✅ Connected to API")
        else:
            st.error("❌ API Not Connected")
    
    with col2:
        if st.button("Refresh", key="refresh_connection"):
            st.session_state.api_connected = check_api_health()
            st.rerun()
    
    # Query Parameters
    st.subheader("Query Parameters")
    top_k = st.slider(
        "Number of documents to retrieve (top_k)",
        min_value=1,
        max_value=10,
        value=4,
        step=1,
        help="Higher values retrieve more context documents"
    )
    
    # Chat History Management
    st.subheader("Chat History")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Clear Chat", use_container_width=True):
            st.session_state.chat_history = []
            st.success("Chat cleared")
            st.rerun()
    
    with col2:
        if st.button("Export Chat", use_container_width=True):
            # Create downloadable chat transcript
            if st.session_state.chat_history:
                chat_text = "\n\n".join([
                    f"[{msg['timestamp']}] {msg['role'].upper()}:\n{msg['content']}"
                    for msg in st.session_state.chat_history
                ])
                st.download_button(
                    label="Download Transcript",
                    data=chat_text,
                    file_name=f"chat_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                    mime="text/plain"
                )
    
    # About Section
    st.subheader("About")
    st.info(
        "**RAG HR Assistant** powered by:\n"
        "- 🤖 OpenAI (GPT-4o)\n"
        "- 🔍 Pinecone (Vector Database)\n"
        "- ⚡ FastAPI (Backend)\n"
        "- 🎨 Streamlit (Frontend)"
    )


# ============================================================================
# Main Chat Interface
# ============================================================================

st.title("🤖 RAG HR Assistant")
st.markdown("*Ask questions about company HR policies*")

# Check API connection on load
st.session_state.api_connected = check_api_health()

if not st.session_state.api_connected:
    st.error(
        "❌ **API Server Not Running**\n\n"
        "Please start the FastAPI server:\n"
        "```bash\npython api_server.py\n```\n"
        "or\n"
        "```bash\nuvicorn api_server:app --reload --host 0.0.0.0 --port 8000\n```"
    )
else:
    # Display chat history
    if st.session_state.chat_history:
        st.subheader("Chat History")
        for message in st.session_state.chat_history:
            with st.chat_message(message['role']):
                st.write(message['content'])
                st.caption(f"Time: {message['timestamp']}")
    else:
        st.info("💬 Start a conversation by asking a question about HR policies")
    
    # Chat input
    st.subheader("Your Question")
    col1, col2 = st.columns([5, 1])
    
    with col1:
        user_input = st.text_input(
            "Ask a question about company HR policies:",
            placeholder="e.g., What is the remote work policy?",
            key="user_query"
        )
    
    with col2:
        send_button = st.button("Send", type="primary", use_container_width=True)
    
    # Process user query
    if send_button and user_input:
        # Add user message to chat history
        st.session_state.chat_history.append(
            format_message("user", user_input)
        )
        
        # Show thinking indicator while processing
        with st.spinner("🔄 Processing your question..."):
            try:
                # Send query to API
                logger.info(f"Processing query: {user_input}")
                response = send_query_to_api(user_input, top_k=top_k)
                
                # Add assistant response to chat history
                st.session_state.chat_history.append(
                    format_message("assistant", response['answer'])
                )
                
                logger.info("Query processed successfully")
                st.rerun()
            
            except requests.exceptions.Timeout:
                error_msg = "⏱️ Request timed out. The query took too long to process. Please try again."
                st.error(error_msg)
                logger.error("Request timeout")
                st.session_state.chat_history.pop()  # Remove user message if failed
            
            except requests.exceptions.ConnectionError:
                error_msg = "🔌 Failed to connect to API server. Make sure the server is running."
                st.error(error_msg)
                logger.error("Connection error")
                st.session_state.chat_history.pop()
            
            except requests.exceptions.HTTPError as e:
                error_msg = f"⚠️ API Error: {e.response.json().get('detail', str(e))}"
                st.error(error_msg)
                logger.error(f"HTTP error: {e}")
                st.session_state.chat_history.pop()
            
            except Exception as e:
                error_msg = f"❌ An unexpected error occurred: {str(e)}"
                st.error(error_msg)
                logger.error(f"Unexpected error: {e}", exc_info=True)
                st.session_state.chat_history.pop()

# ============================================================================
# Example Queries
# ============================================================================

if not st.session_state.chat_history and st.session_state.api_connected:
    st.divider()
    st.subheader("📚 Example Questions")
    
    example_queries = [
        "What is the company's policy on remote work?",
        "How many days of vacation am I entitled to?",
        "What are the sick leave policies?",
        "Tell me about the parental leave policy",
        "What is the flexible working policy?"
    ]
    
    cols = st.columns(1)
    for query in example_queries:
        if st.button(query, use_container_width=True, key=f"example_{query}"):
            st.session_state.chat_history.append(format_message("user", query))
            
            with st.spinner("🔄 Processing..."):
                try:
                    response = send_query_to_api(query, top_k=top_k)
                    st.session_state.chat_history.append(
                        format_message("assistant", response['answer'])
                    )
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {str(e)}")
