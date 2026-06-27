from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime

# Auth Schemas
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

class UserOut(BaseModel):
    id: int
    username: str
    email: EmailStr
    created_at: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

# Message Schemas
class MessageCreate(BaseModel):
    content: str

class MessageOut(BaseModel):
    id: int
    session_id: int
    sender: str
    content: str
    timestamp: datetime

    class Config:
        from_attributes = True

# Session Schemas
class SessionCreate(BaseModel):
    topic: str # DSA, DBMS, OOP, OS, CN
    difficulty: str # Easy, Medium, Hard
    document_ids: Optional[List[int]] = []

class SessionOut(BaseModel):
    id: int
    topic: str
    difficulty: str
    score: Optional[float] = None
    feedback_report: Optional[str] = None
    status: str
    created_at: datetime
    duration_seconds: int

    class Config:
        from_attributes = True

# Document Schemas
class DocumentOut(BaseModel):
    id: int
    filename: str
    created_at: datetime

    class Config:
        from_attributes = True

# Analytics / Report Schemas
class CategoryScores(BaseModel):
    correctness: float
    communication: float
    concepts: float

class AnalyticsSummary(BaseModel):
    total_interviews: int
    average_score: float
    topic_breakdown: Dict[str, float]
    score_history: List[Dict[str, Any]]
    recent_sessions: List[SessionOut]
