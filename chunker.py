#get list of page text, chunk size, overlap

from typing import List, Tuple


def chunk_text(pages:List[str], chunk_size=1000, overlap=150) -> List[str]:
    chunks = []
    for page in pages:
        start = 0
        while start < len(page):
            end = min(start + chunk_size, len(page))
            chunk = page[start:end]
            chunks.append(chunk)
            start += chunk_size - overlap
    return chunks

