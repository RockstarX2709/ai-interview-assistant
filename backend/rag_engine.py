import re
import math
from typing import List, Dict, Tuple
from io import BytesIO
from pypdf import PdfReader

def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extracts text content from PDF bytes using pypdf."""
    try:
        reader = PdfReader(BytesIO(file_bytes))
        text = ""
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
        return text
    except Exception as e:
        print(f"Error reading PDF: {e}")
        return ""

def chunk_text(text: str, chunk_size: int = 800, overlap: int = 150) -> List[str]:
    """Splits a document's text into smaller overlapping chunks."""
    # Clean up whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    if not text:
        return []
        
    words = text.split(' ')
    chunks = []
    i = 0
    while i < len(words):
        chunk_words = words[i:i + chunk_size // 5] # rough estimate of words
        chunk = " ".join(chunk_words)
        if chunk:
            chunks.append(chunk)
        i += (chunk_size // 5) - (overlap // 5)
        if (chunk_size // 5) - (overlap // 5) <= 0:
            break
            
    return chunks

class SimpleTFIDFRetriever:
    """A lightweight, zero-dependency TF-IDF retrieval engine."""
    def __init__(self, documents: List[str]):
        self.documents = documents
        self.vocab: Dict[str, int] = {}
        self.idf: Dict[str, float] = {}
        self.tf_idf_vectors: List[Dict[int, float]] = []
        self._fit()

    def _tokenize(self, text: str) -> List[str]:
        # Lowercase and match alphanumeric tokens
        return re.findall(r'\b\w{3,20}\b', text.lower())

    def _fit(self):
        if not self.documents:
            return

        doc_tokens = [self._tokenize(doc) for doc in self.documents]
        
        # Build vocabulary
        vocab_index = 0
        for tokens in doc_tokens:
            for token in tokens:
                if token not in self.vocab:
                    self.vocab[token] = vocab_index
                    vocab_index += 1

        # Calculate Doc Frequencies
        df: Dict[str, int] = {}
        for tokens in doc_tokens:
            unique_tokens = set(tokens)
            for token in unique_tokens:
                df[token] = df.get(token, 0) + 1

        # Calculate IDF
        num_docs = len(self.documents)
        for token, count in df.items():
            self.idf[token] = math.log((1 + num_docs) / (1 + count)) + 1

        # Calculate TF-IDF vectors (sparse representation mapping word_index -> tf_idf_value)
        for tokens in doc_tokens:
            tf: Dict[str, int] = {}
            for token in tokens:
                tf[token] = tf.get(token, 0) + 1
            
            vector: Dict[int, float] = {}
            # Normalize vector length (L2 norm) to compute cosine similarity easily
            norm_sq = 0.0
            raw_weights = {}
            for token, count in tf.items():
                if token in self.vocab:
                    w = count * self.idf[token]
                    raw_weights[self.vocab[token]] = w
                    norm_sq += w * w
            
            norm = math.sqrt(norm_sq)
            if norm > 0:
                for idx, w in raw_weights.items():
                    vector[idx] = w / norm
            self.tf_idf_vectors.append(vector)

    def retrieve(self, query: str, top_k: int = 3) -> List[Tuple[str, float]]:
        if not self.documents or not self.vocab:
            return []

        query_tokens = self._tokenize(query)
        tf: Dict[str, int] = {}
        for token in query_tokens:
            tf[token] = tf.get(token, 0) + 1

        # Compute query vector
        query_vector: Dict[int, float] = {}
        norm_sq = 0.0
        raw_weights = {}
        for token, count in tf.items():
            if token in self.vocab:
                w = count * self.idf[token]
                raw_weights[self.vocab[token]] = w
                norm_sq += w * w

        norm = math.sqrt(norm_sq)
        if norm > 0:
            for idx, w in raw_weights.items():
                query_vector[idx] = w / norm
        else:
            # Query has no vocabulary words
            return [(self.documents[i], 0.0) for i in range(min(top_k, len(self.documents)))]

        # Calculate cosine similarities
        scores: List[Tuple[int, float]] = []
        for i, doc_vector in enumerate(self.tf_idf_vectors):
            dot_product = 0.0
            # Since vectors are normalized, dot product = cosine similarity
            # Iterate through smaller vector to save operations
            if len(doc_vector) < len(query_vector):
                for idx, val in doc_vector.items():
                    if idx in query_vector:
                        dot_product += val * query_vector[idx]
            else:
                for idx, val in query_vector.items():
                    if idx in doc_vector:
                        dot_product += val * doc_vector[idx]
            scores.append((i, dot_product))

        # Sort by score descending
        scores.sort(key=lambda x: x[1], reverse=True)
        return [(self.documents[idx], score) for idx, score in scores[:top_k]]
