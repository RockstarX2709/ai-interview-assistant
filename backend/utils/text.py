import re
from typing import List

def chunk_text(text: str, chunk_size: int = 800, overlap: int = 150) -> List[str]:
    """Splits a document's text into smaller overlapping chunks."""
    # Clean up whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    if not text:
        return []
        
    words = text.split(' ')
    chunks = []
    
    # Avoid zero or negative increments to prevent infinite loops
    words_per_chunk = max(1, chunk_size // 5)
    words_overlap = max(0, overlap // 5)
    step = words_per_chunk - words_overlap
    if step <= 0:
        step = 1

    i = 0
    while i < len(words):
        chunk_words = words[i:i + words_per_chunk]
        chunk = " ".join(chunk_words)
        if chunk:
            chunks.append(chunk)
        i += step
            
    return chunks
