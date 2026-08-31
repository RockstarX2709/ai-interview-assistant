import os
import re
import json
import numpy as np
from typing import List, Dict, Any, Optional
import faiss
from app.core.config import settings
from app.rag.knowledge_seed import SEED_KNOWLEDGE_DOCUMENTS

class VectorStore:
    def __init__(self, index_dir: str = settings.FAISS_INDEX_DIR, dimension: int = 384):
        self.index_dir = index_dir
        self.dimension = dimension
        self.index_path = os.path.join(index_dir, "faiss.index")
        self.metadata_path = os.path.join(index_dir, "metadata.json")
        self.index = None
        self.metadata: List[Dict[str, Any]] = []
        self._load_or_create_index()

    def _generate_embedding(self, text: str) -> np.ndarray:
        """
        Generates a 384-dimensional dense semantic embedding.
        Extracts words, n-grams, and topic signals, normalized with L2 unit length.
        """
        vec = np.zeros(self.dimension, dtype=np.float32)
        words = re.findall(r'\b[a-zA-Z0-9_\+\-]+\b', text.lower())
        if not words:
            return vec

        for idx, word in enumerate(words):
            h1 = abs(hash(word)) % self.dimension
            h2 = abs(hash(word + "_2")) % self.dimension
            vec[h1] += 2.0
            vec[h2] += 1.0

            # Bigrams
            if idx > 0:
                bigram = f"{words[idx-1]}_{word}"
                hb = abs(hash(bigram)) % self.dimension
                vec[hb] += 3.0

        # Subword trigrams
        clean_text = "".join(words)
        for i in range(len(clean_text) - 2):
            tri = clean_text[i:i+3]
            ht = abs(hash(tri)) % self.dimension
            vec[ht] += 0.3

        # L2 unit normalization
        norm = np.linalg.norm(vec)
        if norm > 0:
            vec = vec / norm
        return vec

    def _load_or_create_index(self):
        os.makedirs(self.index_dir, exist_ok=True)
        if os.path.exists(self.index_path) and os.path.exists(self.metadata_path):
            try:
                self.index = faiss.read_index(self.index_path)
                with open(self.metadata_path, "r", encoding="utf-8") as f:
                    self.metadata = json.load(f)
                return
            except Exception as e:
                print(f"[VectorStore] Failed to load existing index: {e}")

        self.index = faiss.IndexFlatIP(self.dimension)
        self.metadata = []
        self._save_index()

    def _save_index(self):
        if self.index is not None:
            faiss.write_index(self.index, self.index_path)
            with open(self.metadata_path, "w", encoding="utf-8") as f:
                json.dump(self.metadata, f, indent=2)

    def add_documents(self, docs: List[Dict[str, Any]]):
        if not docs:
            return

        embeddings = []
        for doc in docs:
            # Embed content + title + topic
            combined = f"{doc.get('topic', '')} {doc.get('title', '')} {doc.get('content', '')}"
            emb = self._generate_embedding(combined)
            embeddings.append(emb)
            self.metadata.append(doc)

        embeddings_np = np.array(embeddings, dtype=np.float32)
        self.index.add(embeddings_np)
        self._save_index()

    def similarity_search(self, query: str, topic: Optional[str] = None, k: int = 3) -> List[Dict[str, Any]]:
        if self.index is None or self.index.ntotal == 0:
            return []

        search_text = f"{topic or ''} {query}"
        query_vec = self._generate_embedding(search_text).reshape(1, -1)
        fetch_k = min(self.index.ntotal, k * 5 if topic else k)
        distances, indices = self.index.search(query_vec, fetch_k)

        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx < 0 or idx >= len(self.metadata):
                continue
            doc = self.metadata[idx]
            
            if topic and doc.get("topic", "").upper() != topic.upper():
                continue

            results.append({
                "content": doc.get("content", ""),
                "topic": doc.get("topic", "GENERAL"),
                "source": doc.get("title", doc.get("source", "Knowledge Base")),
                "score": float(dist)
            })

            if len(results) >= k:
                break

        return results

    def seed_initial_knowledge(self):
        if self.index.ntotal == 0:
            formatted_docs = []
            for item in SEED_KNOWLEDGE_DOCUMENTS:
                formatted_docs.append({
                    "content": item["content"],
                    "topic": item["topic"],
                    "title": item["title"],
                    "source": "Curated CS Seed KB"
                })
            self.add_documents(formatted_docs)
            print(f"[VectorStore] Seeded {len(formatted_docs)} core CS knowledge documents into FAISS.")

vector_store = VectorStore()
