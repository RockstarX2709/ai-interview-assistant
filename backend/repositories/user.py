from typing import Optional, List
from sqlalchemy.orm import Session
import models
import datetime

class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, user_id: int) -> Optional[models.User]:
        """Fetch a user by ID."""
        return self.db.query(models.User).filter(models.User.id == user_id).first()

    def get_by_username(self, username: str) -> Optional[models.User]:
        """Fetch a user by username."""
        return self.db.query(models.User).filter(models.User.username == username).first()

    def get_by_email(self, email: str) -> Optional[models.User]:
        """Fetch a user by email."""
        return self.db.query(models.User).filter(models.User.email == email).first()

    def create(self, user: models.User) -> models.User:
        """Create and save a new user."""
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    # Refresh Token operations
    def create_refresh_token(self, user_id: int, token_str: str, expires_at: datetime.datetime) -> models.RefreshToken:
        """Save a new refresh token for a user."""
        db_token = models.RefreshToken(
            user_id=user_id,
            token=token_str,
            expires_at=expires_at
        )
        self.db.add(db_token)
        self.db.commit()
        self.db.refresh(db_token)
        return db_token

    def get_refresh_token(self, token_str: str) -> Optional[models.RefreshToken]:
        """Fetch a refresh token record."""
        return self.db.query(models.RefreshToken).filter(
            models.RefreshToken.token == token_str,
            models.RefreshToken.is_revoked == False
        ).first()

    def revoke_refresh_token(self, token_str: str) -> bool:
        """Mark a refresh token as revoked."""
        token = self.db.query(models.RefreshToken).filter(models.RefreshToken.token == token_str).first()
        if token:
            token.is_revoked = True
            self.db.commit()
            return True
        return False

    def revoke_all_user_refresh_tokens(self, user_id: int):
        """Revoke all refresh tokens for a user (e.g. on password reset)."""
        self.db.query(models.RefreshToken).filter(
            models.RefreshToken.user_id == user_id,
            models.RefreshToken.is_revoked == False
        ).update({"is_revoked": True})
        self.db.commit()

    # User Analytics operations
    def get_analytics_for_user(self, user_id: int) -> List[models.UserAnalytics]:
        """Fetch historical analytics logs for a user."""
        return self.db.query(models.UserAnalytics).filter(
            models.UserAnalytics.user_id == user_id
        ).order_by(models.UserAnalytics.date.asc()).all()

    def get_latest_analytics(self, user_id: int) -> Optional[models.UserAnalytics]:
        """Fetch the most recent analytics record."""
        return self.db.query(models.UserAnalytics).filter(
            models.UserAnalytics.user_id == user_id
        ).order_by(models.UserAnalytics.date.desc()).first()

    def create_analytics(self, analytics: models.UserAnalytics) -> models.UserAnalytics:
        """Create a new analytics snapshot."""
        self.db.add(analytics)
        self.db.commit()
        self.db.refresh(analytics)
        return analytics

    def commit(self):
        self.db.commit()
