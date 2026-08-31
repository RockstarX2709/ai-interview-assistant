from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional, List, Dict, Any
from datetime import datetime

# ==================== Auth Schemas ====================

class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, description="Unique username")
    email: EmailStr
    password: str = Field(..., min_length=6, description="Password with at least 6 characters")

    @field_validator('username')
    @classmethod
    def validate_username(cls, v: str) -> str:
        stripped = v.strip()
        if not stripped.isalnum():
            raise ValueError("Username must be alphanumeric (letters and numbers only)")
        return stripped

class UserLogin(BaseModel):
    username: str = Field(..., min_length=1)
    password: str = Field(..., min_length=1)

class UserOut(BaseModel):
    id: int
    username: str
    email: EmailStr
    created_at: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str

class TokenRefreshRequest(BaseModel):
    refresh_token: str

class ForgotPasswordRequest(BaseModel):
    email: EmailStr

class ResetPasswordConfirmRequest(BaseModel):
    token: str
    new_password: str = Field(..., min_length=6)

# ==================== Message Schemas ====================

class MessageCreate(BaseModel):
    content: str = Field(..., min_length=1, description="Message text content")
    code_content: Optional[str] = None
    code_language: Optional[str] = None

    @field_validator('content')
    @classmethod
    def validate_content(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Message content cannot be blank")
        return v.strip()

class MessageOut(BaseModel):
    id: int
    session_id: int
    sender: str
    content: str
    timestamp: datetime

    class Config:
        from_attributes = True

# ==================== Session Schemas ====================

class SessionCreate(BaseModel):
    topic: str                 # DSA, DBMS, OOP, OS, CN, HR, Mixed
    difficulty: str            # Easy, Medium, Hard
    duration_minutes: int = 15 # 15, 30, 45
    document_ids: Optional[List[int]] = []

    @field_validator('topic')
    @classmethod
    def validate_topic(cls, v: str) -> str:
        valid_topics = {"DSA", "DBMS", "OOP", "OS", "CN", "HR", "Mixed"}
        if v not in valid_topics:
            raise ValueError(f"Invalid topic. Must be one of {valid_topics}")
        return v

    @field_validator('difficulty')
    @classmethod
    def validate_difficulty(cls, v: str) -> str:
        valid_difficulties = {"Easy", "Medium", "Hard"}
        if v not in valid_difficulties:
            raise ValueError(f"Invalid difficulty level. Must be one of {valid_difficulties}")
        return v

    @field_validator('duration_minutes')
    @classmethod
    def validate_duration(cls, v: int) -> int:
        valid_durations = {15, 30, 45}
        if v not in valid_durations:
            raise ValueError(f"Invalid interview length. Must be 15, 30, or 45 minutes")
        return v

class SessionOut(BaseModel):
    id: int
    topic: str
    difficulty: str
    duration_minutes: int
    score: Optional[float] = None
    feedback_report: Optional[str] = None
    status: str
    created_at: datetime
    duration_seconds: int

    class Config:
        from_attributes = True

# ==================== Document Schemas ====================

class DocumentOut(BaseModel):
    id: int
    filename: str
    created_at: datetime

    class Config:
        from_attributes = True

# ==================== Code Execution Schemas ====================

class CodeRunRequest(BaseModel):
    code: str
    language: str              # python, javascript, java, cpp, go

    @field_validator('language')
    @classmethod
    def validate_language(cls, v: str) -> str:
        valid_languages = {"python", "javascript", "java", "cpp", "go"}
        if v.lower() not in valid_languages:
            raise ValueError(f"Language must be one of {valid_languages}")
        return v.lower()

class CodeRunResponse(BaseModel):
    success: bool
    output: str
    error: Optional[str] = None

# ==================== Question / Response Evaluation Schemas ====================

class ResponseDetailOut(BaseModel):
    id: int
    session_id: int
    question_id: int
    answer_text: str
    code_content: Optional[str] = None
    code_language: Optional[str] = None
    
    score_correctness: float
    score_communication: float
    score_technical_depth: float
    score_confidence: float
    score_problem_solving: float
    score_optimization: float
    score_overall: float
    
    strengths: Optional[str] = None
    weaknesses: Optional[str] = None
    suggestions: Optional[str] = None
    
    time_complexity: Optional[str] = None
    space_complexity: Optional[str] = None
    optimal_explanation: Optional[str] = None
    
    created_at: datetime

    class Config:
        from_attributes = True

# ==================== Analytics Schemas ====================

class AnalyticsSummary(BaseModel):
    total_interviews: int
    total_questions_attempted: int
    average_accuracy: float
    average_score: float
    topic_breakdown: Dict[str, float]
    difficulty_breakdown: Dict[str, float]
    score_history: List[Dict[str, Any]]
    recent_sessions: List[SessionOut]
