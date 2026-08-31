from typing import List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.database import get_db
from app.models.db_models import User, DocumentMetadata
from app.models.schemas import DocumentUploadResponse, DocumentListItem
from app.api.auth import get_current_user
from app.rag.document_processor import document_processor

router = APIRouter(prefix="/documents", tags=["Document Ingestion & Knowledge Base"])

@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    topic: str = Form("DSA"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    if not file.filename:
        raise HTTPException(status_code=400, detail="Filename required")

    allowed_exts = [".pdf", ".txt", ".md"]
    is_valid = any(file.filename.lower().endswith(ext) for ext in allowed_exts)
    if not is_valid:
        raise HTTPException(status_code=400, detail="Only PDF, TXT, and Markdown files are supported.")

    content = await file.read()
    file_size = len(content)

    if file_size > 15 * 1024 * 1024: # 15 MB limit
        raise HTTPException(status_code=400, detail="File exceeds maximum size of 15MB")

    try:
        chunks_count = document_processor.process_and_index(
            file_content=content,
            filename=file.filename,
            topic=topic
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process document: {str(e)}")

    doc_meta = DocumentMetadata(
        filename=file.filename,
        file_type="PDF" if file.filename.lower().endswith(".pdf") else "TEXT",
        topic=topic.upper(),
        chunk_count=chunks_count,
        file_size=file_size
    )
    db.add(doc_meta)
    await db.commit()
    await db.refresh(doc_meta)

    return DocumentUploadResponse(
        id=doc_meta.id,
        filename=doc_meta.filename,
        topic=doc_meta.topic,
        chunk_count=chunks_count,
        file_size=file_size,
        message=f"Successfully indexed {chunks_count} knowledge chunks into FAISS vector database."
    )

@router.get("", response_model=List[DocumentListItem])
async def list_documents(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(DocumentMetadata).order_by(DocumentMetadata.uploaded_at.desc())
    result = await db.execute(stmt)
    return result.scalars().all()

@router.delete("/{document_id}")
async def delete_document(
    document_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(DocumentMetadata).where(DocumentMetadata.id == document_id)
    result = await db.execute(stmt)
    doc = result.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    await db.delete(doc)
    await db.commit()
    return {"success": True, "message": "Document record deleted"}
