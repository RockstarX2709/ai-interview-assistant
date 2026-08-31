import logging
import datetime
from fastapi.security import OAuth2PasswordBearer
from repositories.user import UserRepository
from utils import security
from utils.exceptions import AuthenticationError, BusinessLogicError
import models
import schemas
from redis_client import blocklist_token

logger = logging.getLogger("app.services.auth")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/auth/login")

class AuthService:
    def __init__(self, user_repo: UserRepository):
        self.user_repo = user_repo

    def register(self, user_data: schemas.UserCreate) -> models.User:
        """Register a new user after verifying username/email uniqueness."""
        if self.user_repo.get_by_username(user_data.username):
            logger.warning("Registration failed: Username already registered", extra={"username": user_data.username})
            raise BusinessLogicError("Username already registered")
        
        if self.user_repo.get_by_email(user_data.email):
            logger.warning("Registration failed: Email already registered", extra={"email": user_data.email})
            raise BusinessLogicError("Email already registered")

        hashed_pw = security.get_password_hash(user_data.password)
        new_user = models.User(
            username=user_data.username,
            email=user_data.email,
            hashed_password=hashed_pw
        )
        user = self.user_repo.create(new_user)
        logger.info("User registered successfully", extra={"user_id": user.id, "username": user.username})
        return user

    def login(self, login_data: schemas.UserLogin) -> schemas.Token:
        """Authenticate user and return access & refresh tokens."""
        user = self.user_repo.get_by_username(login_data.username)
        if not user or not security.verify_password(login_data.password, user.hashed_password):
            logger.warning("Login failed: Invalid credentials", extra={"username": login_data.username})
            raise AuthenticationError("Incorrect username or password")
        
        # Create access & refresh tokens
        access_token = security.create_access_token(data={"sub": user.username})
        refresh_token_str = security.create_refresh_token(data={"sub": user.username})
        
        # Calculate refresh token expiry
        payload = security.decode_token(refresh_token_str)
        exp_timestamp = payload.get("exp")
        expires_at = datetime.datetime.utcfromtimestamp(exp_timestamp)
        
        # Store refresh token in db
        self.user_repo.create_refresh_token(user.id, refresh_token_str, expires_at)
        
        logger.info("User logged in successfully", extra={"user_id": user.id, "username": user.username})
        return schemas.Token(
            access_token=access_token, 
            refresh_token=refresh_token_str, 
            token_type="bearer"
        )

    def refresh_tokens(self, refresh_token_str: str) -> schemas.Token:
        """Rotate JWT access and refresh tokens using a valid refresh token."""
        # 1. Decode and check token validity
        payload = security.decode_token(refresh_token_str)
        if not payload or payload.get("type") != "refresh":
            raise AuthenticationError("Invalid or expired refresh token")
        
        username = payload.get("sub")
        user = self.user_repo.get_by_username(username)
        if not user:
            raise AuthenticationError("User not found")
            
        # 2. Check token in database
        db_token = self.user_repo.get_refresh_token(refresh_token_str)
        if not db_token or db_token.is_revoked or db_token.expires_at < datetime.datetime.utcnow():
            raise AuthenticationError("Refresh token has been revoked or expired")
            
        # 3. Revoke old refresh token (Token Rotation)
        self.user_repo.revoke_refresh_token(refresh_token_str)
        
        # 4. Generate new tokens
        access_token = security.create_access_token(data={"sub": user.username})
        new_refresh_str = security.create_refresh_token(data={"sub": user.username})
        
        new_payload = security.decode_token(new_refresh_str)
        new_expires_at = datetime.datetime.utcfromtimestamp(new_payload.get("exp"))
        
        # Save new refresh token
        self.user_repo.create_refresh_token(user.id, new_refresh_str, new_expires_at)
        
        logger.info("Token refreshed successfully", extra={"user_id": user.id, "username": user.username})
        return schemas.Token(
            access_token=access_token, 
            refresh_token=new_refresh_str, 
            token_type="bearer"
        )

    def logout(self, access_token: str, refresh_token_str: Optional[str] = None):
        """Log out user by revoking the refresh token and blocklisting the access token JTI."""
        # Blocklist access token if valid
        payload = security.decode_token(access_token)
        if payload:
            jti = payload.get("jti")
            exp = payload.get("exp")
            if jti and exp:
                now_ts = datetime.datetime.utcnow().timestamp()
                expires_in = max(int(exp - now_ts), 1)
                blocklist_token(jti, expires_in)
                
        # Revoke refresh token in DB
        if refresh_token_str:
            self.user_repo.revoke_refresh_token(refresh_token_str)
            
        logger.info("Logged out user successfully")

    def forgot_password(self, email: str) -> str:
        """Mock implementation of generating password reset link."""
        user = self.user_repo.get_by_email(email)
        if not user:
            # Silence user enumeration concerns: return success anyway but don't log link
            logger.info(f"Password reset requested for non-existent email: {email}")
            return "If the email is registered, you will receive a reset link shortly."

        # Create reset token (using a brief 15m access token structure)
        reset_token = security.create_access_token(data={"sub": user.username, "purpose": "reset_password"}, expires_delta=datetime.timedelta(minutes=15))
        
        reset_link = f"http://localhost:3000/reset-password?token={reset_token}"
        logger.info(f"MOCK EMAIL SENT to {email}: Click here to reset password: {reset_link}")
        
        return "Password reset email sent. Please check your inbox (or logs in simulated mode)."

    def reset_password(self, token: str, new_password: str):
        """Verify token and update password, revoking all existing sessions."""
        payload = security.decode_token(token)
        if not payload or payload.get("purpose") != "reset_password":
            raise AuthenticationError("Invalid or expired password reset token")
            
        username = payload.get("sub")
        user = self.user_repo.get_by_username(username)
        if not user:
            raise AuthenticationError("User not found")
            
        # Update password
        user.hashed_password = security.get_password_hash(new_password)
        self.user_repo.commit()
        
        # Force logout of all sessions by revoking all refresh tokens
        self.user_repo.revoke_all_user_refresh_tokens(user.id)
        
        # Blocklist the reset token so it cannot be used again
        jti = payload.get("jti")
        exp = payload.get("exp")
        if jti and exp:
            now_ts = datetime.datetime.utcnow().timestamp()
            expires_in = max(int(exp - now_ts), 1)
            blocklist_token(jti, expires_in)
            
        logger.info(f"Password reset successful for user: {username}")

    def get_current_user(self, token: str) -> models.User:
        """Decode access token and fetch current authenticated user."""
        payload = security.decode_access_token(token)
        if not payload:
            logger.warning("Access token decoding failed or token is blocklisted")
            raise AuthenticationError("Could not validate credentials")
        
        username: str = payload.get("sub")
        if not username:
            logger.warning("Token subject 'sub' is missing")
            raise AuthenticationError("Could not validate credentials")
            
        user = self.user_repo.get_by_username(username)
        if not user:
            logger.warning("User from token not found in database", extra={"username": username})
            raise AuthenticationError("Could not validate credentials")
            
        return user
