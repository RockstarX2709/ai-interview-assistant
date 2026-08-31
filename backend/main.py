import os
import sys
import time
import importlib.util
from typing import List, Optional

from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form, Header, Request, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

# Load local logging module and run standard logging configuration
try:
    import logging as std_logging
    # Dynamically compile and run logging.py to configure root loggers safely
    spec = importlib.util.spec_from_file_location(
        "local_logging_setup", 
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "logging.py")
    )
    local_logging = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(local_logging)
except Exception as e:
    import logging as std_logging
    print(f"Error loading custom logging configuration: {e}")

logger = std_logging.getLogger("app.main")

import database
import models
import schemas
from utils.exceptions import (
    AppException,
    EntityNotFoundError,
    AuthenticationError,
    ValidationError,
    BusinessLogicError
)
from repositories.user import UserRepository
from repositories.document import DocumentRepository
from repositories.interview import InterviewRepository
from services.auth import AuthService, oauth2_scheme
from services.document import DocumentService
from services.interview import InterviewService
from services.code_runner import CodeRunnerService

# Initialize database tables
models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="AI Interview Assistant API", version="1.0.0")

# Setup CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request validation & execution timing middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    duration_ms = (time.time() - start_time) * 1000
    
    logger.info(
        "HTTP Request processed",
        extra={
            "method": request.method,
            "path": request.url.path,
            "status_code": response.status_code,
            "latency_ms": round(duration_ms, 2),
            "client_ip": request.client.host if request.client else "unknown"
        }
    )
    return response

# Custom application exception handlers mapping domain errors to clean client messages
@app.exception_handler(EntityNotFoundError)
def entity_not_found_handler(request: Request, exc: EntityNotFoundError):
    logger.warning(f"Entity not found: {exc.message}", extra={"path": request.url.path})
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": exc.message}
    )

@app.exception_handler(AuthenticationError)
def authentication_error_handler(request: Request, exc: AuthenticationError):
    logger.warning(f"Authentication failed: {exc.message}", extra={"path": request.url.path})
    return JSONResponse(
        status_code=status.HTTP_401_UNAUTHORIZED,
        content={"detail": exc.message},
        headers={"WWW-Authenticate": "Bearer"}
    )

@app.exception_handler(ValidationError)
def validation_error_handler(request: Request, exc: ValidationError):
    logger.warning(f"Validation failed: {exc.message}", extra={"path": request.url.path})
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"detail": exc.message}
    )

@app.exception_handler(BusinessLogicError)
def business_logic_error_handler(request: Request, exc: BusinessLogicError):
    logger.warning(f"Constraint check failed: {exc.message}", extra={"path": request.url.path})
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"detail": exc.message}
    )

@app.exception_handler(Exception)
def general_exception_handler(request: Request, exc: Exception):
    logger.error("Unhandled server exception", exc_info=True, extra={"path": request.url.path})
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An internal server error occurred."}
    )

# Dependency Injection setup
def get_user_repository(db: Session = Depends(database.get_db)) -> UserRepository:
    return UserRepository(db)

def get_document_repository(db: Session = Depends(database.get_db)) -> DocumentRepository:
    return DocumentRepository(db)

def get_interview_repository(db: Session = Depends(database.get_db)) -> InterviewRepository:
    return InterviewRepository(db)

def get_auth_service(repo: UserRepository = Depends(get_user_repository)) -> AuthService:
    return AuthService(repo)

def get_document_service(repo: DocumentRepository = Depends(get_document_repository)) -> DocumentService:
    return DocumentService(repo)

def get_interview_service(
    interview_repo: InterviewRepository = Depends(get_interview_repository),
    doc_repo: DocumentRepository = Depends(get_document_repository),
    doc_service: DocumentService = Depends(get_document_service),
    user_repo: UserRepository = Depends(get_user_repository)
) -> InterviewService:
    return InterviewService(interview_repo, doc_repo, doc_service, user_repo)

# Helper dependency to resolve active authenticated user
async def get_current_active_user(
    token: str = Depends(oauth2_scheme),
    auth_service: AuthService = Depends(get_auth_service)
) -> models.User:
    return auth_service.get_current_user(token)


# Authentication Endpoints
@app.post("/api/auth/register", response_model=schemas.UserOut)
def register(
    user: schemas.UserCreate, 
    auth_service: AuthService = Depends(get_auth_service)
):
    return auth_service.register(user)

@app.post("/api/auth/login", response_model=schemas.Token)
def login(
    user: schemas.UserLogin, 
    auth_service: AuthService = Depends(get_auth_service)
):
    return auth_service.login(user)

@app.post("/api/auth/refresh", response_model=schemas.Token)
def refresh_token(
    payload: schemas.TokenRefreshRequest,
    auth_service: AuthService = Depends(get_auth_service)
):
    return auth_service.refresh_tokens(payload.refresh_token)

@app.post("/api/auth/logout")
def logout(
    payload: Optional[dict] = None,
    token: str = Depends(oauth2_scheme),
    auth_service: AuthService = Depends(get_auth_service)
):
    refresh_token_str = payload.get("refresh_token") if payload else None
    auth_service.logout(token, refresh_token_str)
    return {"detail": "Successfully logged out"}

@app.post("/api/auth/forgot-password")
def forgot_password(
    payload: schemas.ForgotPasswordRequest,
    auth_service: AuthService = Depends(get_auth_service)
):
    message = auth_service.forgot_password(payload.email)
    return {"detail": message}

@app.post("/api/auth/reset-password")
def reset_password(
    payload: schemas.ResetPasswordConfirmRequest,
    auth_service: AuthService = Depends(get_auth_service)
):
    auth_service.reset_password(payload.token, payload.new_password)
    return {"detail": "Password reset successful"}

@app.get("/api/auth/me", response_model=schemas.UserOut)
def read_users_me(current_user: models.User = Depends(get_current_active_user)):
    return current_user


# Document Upload & RAG Context management
@app.post("/api/documents/upload", response_model=schemas.DocumentOut)
async def upload_document(
    file: UploadFile = File(...),
    session_id: Optional[int] = Form(None),
    current_user: models.User = Depends(get_current_active_user),
    doc_service: DocumentService = Depends(get_document_service)
):
    content = await file.read()
    return await doc_service.upload_document(
        filename=file.filename,
        content=content,
        session_id=session_id,
        user_id=current_user.id
    )

@app.get("/api/documents", response_model=List[schemas.DocumentOut])
def get_documents(
    current_user: models.User = Depends(get_current_active_user),
    doc_service: DocumentService = Depends(get_document_service)
):
    return doc_service.get_documents_for_user(current_user.id)


# Interview management endpoints
@app.post("/api/interviews", response_model=schemas.SessionOut)
def create_interview_session(
    session_data: schemas.SessionCreate,
    current_user: models.User = Depends(get_current_active_user),
    interview_service: InterviewService = Depends(get_interview_service)
):
    return interview_service.create_interview_session(current_user.id, session_data)

@app.get("/api/interviews", response_model=List[schemas.SessionOut])
def get_interviews(
    current_user: models.User = Depends(get_current_active_user),
    interview_service: InterviewService = Depends(get_interview_service)
):
    return interview_service.get_interviews_for_user(current_user.id)

@app.get("/api/interviews/{session_id}", response_model=schemas.SessionOut)
def get_interview(
    session_id: int,
    current_user: models.User = Depends(get_current_active_user),
    interview_service: InterviewService = Depends(get_interview_service)
):
    return interview_service.get_interview_session(session_id, current_user.id)

@app.get("/api/interviews/{session_id}/messages", response_model=List[schemas.MessageOut])
def get_interview_messages(
    session_id: int,
    current_user: models.User = Depends(get_current_active_user),
    interview_service: InterviewService = Depends(get_interview_service)
):
    return interview_service.get_interview_messages(session_id, current_user.id)

@app.post("/api/interviews/{session_id}/respond", response_model=schemas.MessageOut)
def respond_to_interview(
    session_id: int,
    payload: schemas.MessageCreate,
    x_gemini_key: Optional[str] = Header(None),
    x_openai_key: Optional[str] = Header(None),
    current_user: models.User = Depends(get_current_active_user),
    interview_service: InterviewService = Depends(get_interview_service)
):
    return interview_service.respond_to_interview(
        session_id=session_id,
        user_id=current_user.id,
        payload=payload,
        x_gemini_key=x_gemini_key,
        x_openai_key=x_openai_key
    )

@app.post("/api/interviews/{session_id}/grade")
def grade_interview(
    session_id: int,
    x_gemini_key: Optional[str] = Header(None),
    x_openai_key: Optional[str] = Header(None),
    current_user: models.User = Depends(get_current_active_user),
    interview_service: InterviewService = Depends(get_interview_service)
):
    return interview_service.grade_interview(
        session_id=session_id,
        user_id=current_user.id,
        x_gemini_key=x_gemini_key,
        x_openai_key=x_openai_key
    )

# Analytics Dashboard Endpoint
@app.get("/api/analytics", response_model=schemas.AnalyticsSummary)
def get_analytics(
    current_user: models.User = Depends(get_current_active_user),
    interview_service: InterviewService = Depends(get_interview_service)
):
    return interview_service.get_analytics_summary(current_user.id)

# Code Playground Execution Endpoint
@app.post("/api/code/run", response_model=schemas.CodeRunResponse)
def run_code(
    payload: schemas.CodeRunRequest,
    current_user: models.User = Depends(get_current_active_user)
):
    return CodeRunnerService.execute_code(payload)
