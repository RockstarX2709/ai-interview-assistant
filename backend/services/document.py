import logging
from typing import List, Optional
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter
import models
from repositories.document import DocumentRepository
from utils import pdf
from utils.exceptions import ValidationError

logger = logging.getLogger("app.services.document")

class EmbeddingsCache:
    _embeddings = None

    @classmethod
    def get_embeddings(cls):
        if cls._embeddings is None:
            logger.info("Initializing HuggingFaceEmbeddings model (all-MiniLM-L6-v2)...")
            try:
                # Use local sentence transformers via langchain
                cls._embeddings = HuggingFaceEmbeddings(
                    model_name="sentence-transformers/all-MiniLM-L6-v2",
                    model_kwargs={'device': 'cpu'}
                )
                logger.info("HuggingFaceEmbeddings model loaded successfully.")
            except Exception as e:
                logger.error(f"Failed to load HuggingFaceEmbeddings model: {e}", exc_info=True)
                raise e
        return cls._embeddings

class DocumentService:
    def __init__(self, doc_repo: DocumentRepository):
        self.doc_repo = doc_repo
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=600,
            chunk_overlap=100,
            length_function=len
        )

    async def upload_document(
        self, 
        filename: str, 
        content: bytes, 
        session_id: Optional[int], 
        user_id: int
    ) -> models.Document:
        """Parse file content (PDF or TXT), chunk using LangChain, and store in database."""
        text_content = ""
        
        if filename.endswith(".pdf"):
            text_content = pdf.extract_text_from_pdf(content)
        elif filename.endswith(".txt"):
            try:
                text_content = content.decode("utf-8")
            except UnicodeDecodeError:
                text_content = content.decode("latin-1")
        else:
            logger.warning("Unsupported file type upload attempted", extra={"filename": filename})
            raise ValidationError("Only PDF and TXT files are supported")

        if not text_content.strip():
            logger.warning("Failed text extraction - empty document text", extra={"filename": filename})
            raise ValidationError("Could not extract readable text from document")

        # Chunk the text using LangChain's splitter
        chunks = self.text_splitter.split_text(text_content)
        if not chunks:
            chunks = [text_content]
            
        formatted_chunks = "\n\n".join(chunks)

        db_doc = models.Document(
            user_id=user_id,
            session_id=session_id,
            filename=filename,
            content_text=formatted_chunks
        )
        saved_doc = self.doc_repo.create(db_doc)
        logger.info(
            "Document processed and saved successfully", 
            extra={
                "doc_id": saved_doc.id, 
                "doc_filename": filename, 
                "chunks": len(chunks),
                "user_id": user_id
            }
        )
        return saved_doc

    def get_documents_for_user(self, user_id: int) -> List[models.Document]:
        """Fetch all documents for a user."""
        return self.doc_repo.get_for_user(user_id)

    def get_rag_context(self, docs: List[models.Document], query: str) -> str:
        """Query document chunks using FAISS semantic search for RAG context matching."""
        if not docs:
            return ""

        # Extract all chunks
        all_chunks = []
        for doc in docs:
            chunks = doc.content_text.split("\n\n")
            all_chunks.extend([c.strip() for c in chunks if c.strip()])

        if not all_chunks:
            return ""

        try:
            # Initialize embeddings model
            embeddings = EmbeddingsCache.get_embeddings()
            if not embeddings:
                logger.error("Embeddings model not available.")
                return ""
            
            # Create temporary FAISS vector index
            db = FAISS.from_texts(all_chunks, embeddings)
            
            # Perform similarity search
            results = db.similarity_search_with_score(query, k=2)
            
            # Filter results by similarity score (lower is closer in L2 distance, but FAISS maps it to a score)
            # Typically a distance below 1.5 is a reasonable match for normalized vectors
            matched_chunks = []
            for doc_match, score in results:
                logger.info(f"RAG search matched chunk with distance score: {score}")
                matched_chunks.append(doc_match.page_content)
            
            if matched_chunks:
                context_str = "\n\n".join([f"[Source Chunk]: {chunk}" for chunk in matched_chunks])
                return f"\n=== RAG CONTEXT (from Candidate's Uploaded Materials) ===\n{context_str}\n======================================================\n"
        except Exception as e:
            logger.error(f"Error running FAISS RAG matching: {e}", exc_info=True)
            
        return ""
