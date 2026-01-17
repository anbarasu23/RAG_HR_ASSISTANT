from pdfreader import read_pdf
from chunker import chunk_text
from embedder import get_embeddings
from vectorstore import store_in_vectorstore
import logging

pdf_path="./resources/HRPolicies.pdf"



logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def run():
    logger.info(f"Starting RAG indexing for {pdf_path}")
    
    text = read_pdf(pdf_path)
    logger.info(f"Extracted {len(text)} pages")
    
    chunk_texts = chunk_text(text, chunk_size=900, overlap=150)
    logger.info(f"Created {len(chunk_texts)} chunks")
    
    embedding = get_embeddings(chunk_texts)
    logger.info(f"Generated {len(embedding)} embeddings")
    
    store_in_vectorstore(chunk_texts, embedding)
    logger.info("Indexing complete")

if __name__ == "__main__":
    run()