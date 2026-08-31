import io
from typing import List, Dict, Any
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.rag.vector_store import vector_store

class DocumentProcessor:
    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 80):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""]
        )

    def extract_text_from_pdf(self, file_bytes: bytes) -> str:
        pdf_file = io.BytesIO(file_bytes)
        reader = PdfReader(pdf_file)
        text_parts = []
        for i, page in enumerate(reader.pages):
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)
        return "\n\n".join(text_parts)

    def process_and_index(self, file_content: bytes, filename: str, topic: str) -> int:
        """
        Extracts, chunks, embeds and indexes a text or PDF file.
        Returns number of chunks indexed.
        """
        is_pdf = filename.lower().endswith(".pdf")
        if is_pdf:
            raw_text = self.extract_text_from_pdf(file_content)
        else:
            raw_text = file_content.decode("utf-8", errors="ignore")

        if not raw_text.strip():
            raise ValueError("No extractable text found in uploaded document")

        chunks = self.text_splitter.split_text(raw_text)
        docs_to_index: List[Dict[str, Any]] = []

        for idx, chunk in enumerate(chunks):
            docs_to_index.append({
                "content": chunk,
                "topic": topic.upper(),
                "title": f"{filename} (Part {idx+1})",
                "source": filename,
                "chunk_index": idx
            })

        vector_store.add_documents(docs_to_index)
        return len(docs_to_index)

document_processor = DocumentProcessor()
