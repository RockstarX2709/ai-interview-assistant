from typing import List, Optional
from sqlalchemy.orm import Session
import models

class InterviewRepository:
    def __init__(self, db: Session):
        self.db = db

    # InterviewSession operations
    def get_session_by_id(self, session_id: int) -> Optional[models.InterviewSession]:
        """Fetch a session by ID."""
        return self.db.query(models.InterviewSession).filter(models.InterviewSession.id == session_id).first()

    def get_session_by_id_and_user(self, session_id: int, user_id: int) -> Optional[models.InterviewSession]:
        """Fetch a session by ID and verify ownership."""
        return self.db.query(models.InterviewSession).filter(
            models.InterviewSession.id == session_id,
            models.InterviewSession.user_id == user_id
        ).first()

    def get_sessions_for_user(self, user_id: int) -> List[models.InterviewSession]:
        """Retrieve all sessions for a user, sorted by creation date descending."""
        return self.db.query(models.InterviewSession).filter(
            models.InterviewSession.user_id == user_id
        ).order_by(models.InterviewSession.created_at.desc()).all()

    def get_completed_sessions_for_user(self, user_id: int) -> List[models.InterviewSession]:
        """Retrieve completed sessions for user analytics."""
        return self.db.query(models.InterviewSession).filter(
            models.InterviewSession.user_id == user_id,
            models.InterviewSession.status == "completed"
        ).all()

    def get_recent_sessions_for_user(self, user_id: int, limit: int = 5) -> List[models.InterviewSession]:
        """Retrieve the most recent sessions for the user dashboard."""
        return self.db.query(models.InterviewSession).filter(
            models.InterviewSession.user_id == user_id
        ).order_by(models.InterviewSession.created_at.desc()).limit(limit).all()

    def create_session(self, session: models.InterviewSession) -> models.InterviewSession:
        """Save a new interview session."""
        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)
        return session

    def update_session(self, session: models.InterviewSession) -> models.InterviewSession:
        """Update an existing session in the database."""
        self.db.commit()
        self.db.refresh(session)
        return session

    # Message operations
    def get_messages_by_session(self, session_id: int) -> List[models.Message]:
        """Retrieve all messages in a session, ordered chronologically."""
        return self.db.query(models.Message).filter(
            models.Message.session_id == session_id
        ).order_by(models.Message.id.asc()).all()

    def get_latest_ai_message(self, session_id: int) -> Optional[models.Message]:
        """Retrieve the last generated AI question/message."""
        return self.db.query(models.Message).filter(
            models.Message.session_id == session_id,
            models.Message.sender == "ai"
        ).order_by(models.Message.id.desc()).first()

    def create_message(self, message: models.Message) -> models.Message:
        """Save a message entry to the session log."""
        self.db.add(message)
        self.db.commit()
        self.db.refresh(message)
        return message

    # Question operations
    def create_question(self, question: models.Question) -> models.Question:
        """Create a new interview question record."""
        self.db.add(question)
        self.db.commit()
        self.db.refresh(question)
        return question

    def get_questions_for_session(self, session_id: int) -> List[models.Question]:
        """Retrieve all generated questions for a session."""
        return self.db.query(models.Question).filter(
            models.Question.session_id == session_id
        ).order_by(models.Question.order_index.asc()).all()

    def get_latest_question(self, session_id: int) -> Optional[models.Question]:
        """Retrieve the latest question record for a session."""
        return self.db.query(models.Question).filter(
            models.Question.session_id == session_id
        ).order_by(models.Question.order_index.desc()).first()

    def get_question_by_id(self, question_id: int) -> Optional[models.Question]:
        """Fetch a specific question by ID."""
        return self.db.query(models.Question).filter(models.Question.id == question_id).first()

    # Response operations
    def create_response(self, response: models.Response) -> models.Response:
        """Save a candidate's answer and evaluation metrics."""
        self.db.add(response)
        self.db.commit()
        self.db.refresh(response)
        return response

    def get_responses_for_session(self, session_id: int) -> List[models.Response]:
        """Retrieve all answers and evaluations for a session."""
        return self.db.query(models.Response).filter(
            models.Response.session_id == session_id
        ).order_by(models.Response.created_at.asc()).all()
