import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Float, Boolean
from sqlalchemy.orm import relationship
from database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    sessions = relationship("InterviewSession", back_populates="user", cascade="all, delete-orphan")
    documents = relationship("Document", back_populates="user", cascade="all, delete-orphan")
    refresh_tokens = relationship("RefreshToken", back_populates="user", cascade="all, delete-orphan")
    analytics_records = relationship("UserAnalytics", back_populates="user", cascade="all, delete-orphan")


class RefreshToken(Base):
    __tablename__ = "refresh_tokens"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    token = Column(String, unique=True, index=True, nullable=False)
    expires_at = Column(DateTime, nullable=False)
    is_revoked = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    user = relationship("User", back_populates="refresh_tokens")


class InterviewSession(Base):
    __tablename__ = "interview_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    topic = Column(String, nullable=False)                     # DSA, DBMS, OOP, OS, CN, HR, Mixed
    difficulty = Column(String, nullable=False)                # Easy, Medium, Hard
    duration_minutes = Column(Integer, default=15)             # 15, 30, 45
    score = Column(Float, nullable=True)                       # Overall score out of 100
    feedback_report = Column(Text, nullable=True)              # JSON string containing strengths, weaknesses, suggestions
    status = Column(String, default="started")                 # started, completed
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    duration_seconds = Column(Integer, default=0)

    user = relationship("User", back_populates="sessions")
    messages = relationship("Message", back_populates="session", cascade="all, delete-orphan")
    documents = relationship("Document", back_populates="session")
    questions = relationship("Question", back_populates="session", cascade="all, delete-orphan")
    responses = relationship("Response", back_populates="session", cascade="all, delete-orphan")


class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("interview_sessions.id"), nullable=False)
    question_text = Column(Text, nullable=False)
    difficulty_level = Column(String, nullable=False)          # Easy, Medium, Hard (dynamic adjustments)
    order_index = Column(Integer, default=1)                   # Order in the interview sequence
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    session = relationship("InterviewSession", back_populates="questions")
    responses = relationship("Response", back_populates="question", cascade="all, delete-orphan")


class Response(Base):
    __tablename__ = "responses"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("interview_sessions.id"), nullable=False)
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False)
    answer_text = Column(Text, nullable=False)                 # Verbal explanation
    code_content = Column(Text, nullable=True)                 # Code written by user
    code_language = Column(String, nullable=True)              # Python, JS, C++, Go, Java
    
    # Grading Breakdown (Scores out of 100)
    score_correctness = Column(Float, default=0.0)
    score_communication = Column(Float, default=0.0)
    score_technical_depth = Column(Float, default=0.0)
    score_confidence = Column(Float, default=0.0)
    score_problem_solving = Column(Float, default=0.0)
    score_optimization = Column(Float, default=0.0)
    score_overall = Column(Float, default=0.0)
    
    strengths = Column(Text, nullable=True)                    # JSON string list
    weaknesses = Column(Text, nullable=True)                   # JSON string list
    suggestions = Column(Text, nullable=True)                  # How to improve
    
    # Complexity Details (for coding questions)
    time_complexity = Column(String, nullable=True)            # e.g., O(NlogN)
    space_complexity = Column(String, nullable=True)           # e.g., O(N)
    optimal_explanation = Column(Text, nullable=True)
    
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    session = relationship("InterviewSession", back_populates="responses")
    question = relationship("Question", back_populates="responses")


class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("interview_sessions.id"), nullable=False)
    sender = Column(String, nullable=False)                    # 'ai', 'user'
    content = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

    session = relationship("InterviewSession", back_populates="messages")


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    session_id = Column(Integer, ForeignKey("interview_sessions.id"), nullable=True)
    filename = Column(String, nullable=False)
    content_text = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    user = relationship("User", back_populates="documents")
    session = relationship("InterviewSession", back_populates="documents")


class UserAnalytics(Base):
    __tablename__ = "user_analytics"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    date = Column(DateTime, default=datetime.datetime.utcnow)
    
    # Aggregated Stats
    interviews_completed = Column(Integer, default=0)
    questions_attempted = Column(Integer, default=0)
    average_accuracy = Column(Float, default=0.0)
    average_communication = Column(Float, default=0.0)
    average_overall_score = Column(Float, default=0.0)
    
    # Topic performance stored as JSON string (e.g. {'DSA': 85.0, 'DBMS': 72.0})
    topic_performance = Column(Text, default="{}")
    difficulty_performance = Column(Text, default="{}")       # {'Easy': 90.0, 'Medium': 75.0, 'Hard': 60.0}

    user = relationship("User", back_populates="analytics_records")
