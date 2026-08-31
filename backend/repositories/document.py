from typing import List, Optional
from sqlalchemy.orm import Session
import models

class DocumentRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, doc_id: int) -> Optional[models.Document]:
        """Fetch a document by its ID."""
        return self.db.query(models.Document).filter(models.Document.id == doc_id).first()

    def get_by_id_and_user(self, doc_id: int, user_id: int) -> Optional[models.Document]:
        """Fetch a document by ID and verify ownership."""
        return self.db.query(models.Document).filter(
            models.Document.id == doc_id,
            models.Document.user_id == user_id
        ).first()

    def get_for_user(self, user_id: int) -> List[models.Document]:
        """Retrieve all documents uploaded by a specific user."""
        return self.db.query(models.Document).filter(models.Document.user_id == user_id).all()

    def create(self, doc: models.Document) -> models.Document:
        """Save a new document record."""
        self.db.add(doc)
        self.db.commit()
        self.db.refresh(doc)
        return doc

    def commit(self):
        """Helper to commit changes on the session (e.g. for linked sessions update)."""
        self.db.commit()
