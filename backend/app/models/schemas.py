from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum

class TopicEnum(str, Enum):
    DSA = "DSA"
    DBMS = "DBMS"
    OOP = "OOP"
    OS = "OS"
    NETWORKS = "NETWORKS"

class DifficultyEnum(str, Enum):
    JUNIOR = "JUNIOR"
    MID = "MID"
    SENIOR = "SENIOR"

class ModeEnum(str, Enum):
    MOCK_INTERVIEW = "MOCK_INTERVIEW"
    STUDY_PRACTICE = "STUDY_PRACTICE"

# Auth Schemas
class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=6)
    full_name: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    email: str
    full_name: str

class UserProfile(BaseModel):
    id: str
    email: EmailStr
    full_name: str
    created_at: datetime

    class Config:
        from_attributes = True

# Chat Message Schemas
class MessageCreate(BaseModel):
    content: str
    code_snippet: Optional[str] = None
    language: Optional[str] = "python"

class RAGSource(BaseModel):
    content: str
    topic: str
    source: str
    score: Optional[float] = None

class MessageEvaluation(BaseModel):
    score: Optional[int] = None # 1-10
    correctness: Optional[str] = None
    complexity: Optional[str] = None
    improvements: Optional[str] = None
    hint: Optional[str] = None

class MessageResponse(BaseModel):
    id: str
    session_id: str
    role: str
    content: str
    code_snippet: Optional[str] = None
    language: Optional[str] = None
    rag_sources: Optional[List[RAGSource]] = None
    evaluation: Optional[Dict[str, Any]] = None
    created_at: datetime

    class Config:
        from_attributes = True

# Session Evaluation Schemas
class SessionEvaluationResponse(BaseModel):
    id: str
    session_id: str
    overall_score: float
    technical_score: float
    communication_score: float
    problem_solving_score: float
    grade: str
    strengths: List[str]
    improvements: List[str]
    summary: str
    created_at: datetime

    class Config:
        from_attributes = True

# Session Schemas
class SessionCreate(BaseModel):
    topic: TopicEnum
    difficulty: DifficultyEnum = DifficultyEnum.MID
    mode: ModeEnum = ModeEnum.MOCK_INTERVIEW
    title: Optional[str] = None

class SessionResponse(BaseModel):
    id: str
    user_id: str
    topic: str
    difficulty: str
    mode: str
    title: Optional[str] = None
    status: str
    created_at: datetime
    updated_at: datetime
    message_count: Optional[int] = 0

    class Config:
        from_attributes = True

class SessionDetail(BaseModel):
    id: str
    user_id: str
    topic: str
    difficulty: str
    mode: str
    title: Optional[str] = None
    status: str
    created_at: datetime
    updated_at: datetime
    messages: List[MessageResponse] = []
    evaluation: Optional[SessionEvaluationResponse] = None

    class Config:
        from_attributes = True

# Document Schemas
class DocumentUploadResponse(BaseModel):
    id: str
    filename: str
    topic: str
    chunk_count: int
    file_size: int
    message: str

class DocumentListItem(BaseModel):
    id: str
    filename: str
    file_type: str
    topic: str
    chunk_count: int
    file_size: int
    uploaded_at: datetime

    class Config:
        from_attributes = True
