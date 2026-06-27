import os
from typing import List
from typing import Optional
from fastapi import FastAPI, Form, UploadFile, File
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form, Header, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import database
import models
import schemas
import auth
import interview_engine
import rag_engine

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

# Authentication endpoints
@app.post("/api/auth/register", response_model=schemas.UserOut)
def register(user: schemas.UserCreate, db: Session = Depends(database.get_db)):
    db_user = db.query(models.User).filter(models.User.username == user.username).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    
    db_email = db.query(models.User).filter(models.User.email == user.email).first()
    if db_email:
        raise HTTPException(status_code=400, detail="Email already registered")

    hashed_pw = auth.get_password_hash(user.password)
    new_user = models.User(
        username=user.username,
        email=user.email,
        hashed_password=hashed_pw
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@app.post("/api/auth/login", response_model=schemas.Token)
def login(user: schemas.UserLogin, db: Session = Depends(database.get_db)):
    db_user = db.query(models.User).filter(models.User.username == user.username).first()
    if not db_user or not auth.verify_password(user.password, db_user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    
    access_token = auth.create_access_token(data={"sub": db_user.username})
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/api/auth/me", response_model=schemas.UserOut)
def read_users_me(current_user: models.User = Depends(auth.get_current_user)):
    return current_user

# Document Upload & RAG Context management
@app.post("/api/documents/upload", response_model=schemas.DocumentOut)
async def upload_document(
    file: UploadFile = File(...),
    session_id: Optional[int] = Form(None),
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(database.get_db)
):
    # Read file
    content = await file.read()
    filename = file.filename
    text_content = ""

    if filename.endswith(".pdf"):
        text_content = rag_engine.extract_text_from_pdf(content)
    elif filename.endswith(".txt"):
        try:
            text_content = content.decode("utf-8")
        except UnicodeDecodeError:
            text_content = content.decode("latin-1")
    else:
        raise HTTPException(status_code=400, detail="Only PDF and TXT files are supported")

    if not text_content.strip():
        raise HTTPException(status_code=400, detail="Could not extract readable text from document")

    # Chunk the text before saving to make retrieval easy (join with double newline for parser)
    chunks = rag_engine.chunk_text(text_content)
    formatted_chunks = "\n\n".join(chunks)

    # Save to db
    db_doc = models.Document(
        user_id=current_user.id,
        session_id=session_id,
        filename=filename,
        content_text=formatted_chunks
    )
    db.add(db_doc)
    db.commit()
    db.refresh(db_doc)
    return db_doc

@app.get("/api/documents", response_model=List[schemas.DocumentOut])
def get_documents(
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(database.get_db)
):
    return db.query(models.Document).filter(models.Document.user_id == current_user.id).all()

# Interview management endpoints
@app.post("/api/interviews", response_model=schemas.SessionOut)
def create_interview_session(
    session_data: schemas.SessionCreate,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(database.get_db)
):
    new_session = models.InterviewSession(
        user_id=current_user.id,
        topic=session_data.topic,
        difficulty=session_data.difficulty,
        status="started"
    )
    db.add(new_session)
    db.commit()
    db.refresh(new_session)

    # Link uploaded documents if document_ids are provided
    if session_data.document_ids:
        for doc_id in session_data.document_ids:
            doc = db.query(models.Document).filter(
                models.Document.id == doc_id, 
                models.Document.user_id == current_user.id
            ).first()
            if doc:
                doc.session_id = new_session.id
        db.commit()

    # Trigger first question generation
    interview_engine.generate_next_message(new_session.id, db)
    db.refresh(new_session)
    
    return new_session

@app.get("/api/interviews", response_model=List[schemas.SessionOut])
def get_interviews(
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(database.get_db)
):
    return db.query(models.InterviewSession).filter(
        models.InterviewSession.user_id == current_user.id
    ).order_by(models.InterviewSession.created_at.desc()).all()

@app.get("/api/interviews/{session_id}", response_model=schemas.SessionOut)
def get_interview(
    session_id: int,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(database.get_db)
):
    session = db.query(models.InterviewSession).filter(
        models.InterviewSession.id == session_id,
        models.InterviewSession.user_id == current_user.id
    ).first()
    if not session:
        raise HTTPException(status_code=404, detail="Interview session not found")
    return session

@app.get("/api/interviews/{session_id}/messages", response_model=List[schemas.MessageOut])
def get_interview_messages(
    session_id: int,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(database.get_db)
):
    session = db.query(models.InterviewSession).filter(
        models.InterviewSession.id == session_id,
        models.InterviewSession.user_id == current_user.id
    ).first()
    if not session:
        raise HTTPException(status_code=404, detail="Interview session not found")

    return db.query(models.Message).filter(
        models.Message.session_id == session_id
    ).order_by(models.Message.id.asc()).all()

@app.post("/api/interviews/{session_id}/respond", response_model=schemas.MessageOut)
def respond_to_interview(
    session_id: int,
    payload: schemas.MessageCreate,
    x_gemini_key: Optional[str] = Header(None),
    x_openai_key: Optional[str] = Header(None),
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(database.get_db)
):
    session = db.query(models.InterviewSession).filter(
        models.InterviewSession.id == session_id,
        models.InterviewSession.user_id == current_user.id
    ).first()
    if not session:
        raise HTTPException(status_code=404, detail="Interview session not found")
    if session.status == "completed":
        raise HTTPException(status_code=400, detail="This interview has already completed")

    # Set keys temporarily in env if passed via headers
    if x_gemini_key:
        os.environ["GEMINI_API_KEY"] = x_gemini_key
    if x_openai_key:
        os.environ["OPENAI_API_KEY"] = x_openai_key

    try:
        # Process and get AI next response
        ai_response = interview_engine.generate_next_message(session_id, db, payload.content)
        
        # Fetch the latest message (which is the one we just generated)
        latest_msg = db.query(models.Message).filter(
            models.Message.session_id == session_id,
            models.Message.sender == "ai"
        ).order_by(models.Message.id.desc()).first()
        
        return latest_msg
    finally:
        # Clean up env keys
        if x_gemini_key:
            os.environ.pop("GEMINI_API_KEY", None)
        if x_openai_key:
            os.environ.pop("OPENAI_API_KEY", None)

@app.post("/api/interviews/{session_id}/grade")
def grade_interview(
    session_id: int,
    x_gemini_key: Optional[str] = Header(None),
    x_openai_key: Optional[str] = Header(None),
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(database.get_db)
):
    session = db.query(models.InterviewSession).filter(
        models.InterviewSession.id == session_id,
        models.InterviewSession.user_id == current_user.id
    ).first()
    if not session:
        raise HTTPException(status_code=404, detail="Interview session not found")

    # Set keys temporarily in env if passed via headers
    if x_gemini_key:
        os.environ["GEMINI_API_KEY"] = x_gemini_key
    if x_openai_key:
        os.environ["OPENAI_API_KEY"] = x_openai_key

    try:
        report = interview_engine.generate_final_report(session_id, db)
        return report
    finally:
        # Clean up env keys
        if x_gemini_key:
            os.environ.pop("GEMINI_API_KEY", None)
        if x_openai_key:
            os.environ.pop("OPENAI_API_KEY", None)

# Analytics Dashboard Endpoint
@app.get("/api/analytics", response_model=schemas.AnalyticsSummary)
def get_analytics(
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(database.get_db)
):
    sessions = db.query(models.InterviewSession).filter(
        models.InterviewSession.user_id == current_user.id,
        models.InterviewSession.status == "completed"
    ).all()

    total_interviews = len(sessions)
    if total_interviews == 0:
        return {
            "total_interviews": 0,
            "average_score": 0.0,
            "topic_breakdown": {t: 0.0 for t in ["DSA", "DBMS", "OOP", "OS", "CN"]},
            "score_history": [],
            "recent_sessions": []
        }

    # Calculations
    scores = [s.score for s in sessions if s.score is not None]
    average_score = round(sum(scores) / len(scores), 1) if scores else 0.0

    # Topic breakdowns
    topics = ["DSA", "DBMS", "OOP", "OS", "CN"]
    topic_scores = {t: [] for t in topics}
    for s in sessions:
        if s.topic in topic_scores and s.score is not None:
            topic_scores[s.topic].append(s.score)

    topic_breakdown = {}
    for t in topics:
        vals = topic_scores[t]
        topic_breakdown[t] = round(sum(vals) / len(vals), 1) if vals else 0.0

    # Score history
    score_history = []
    # Sort completed sessions by date
    sorted_sessions = sorted(sessions, key=lambda x: x.created_at)
    for s in sorted_sessions:
        score_history.append({
            "date": s.created_at.strftime("%b %d"),
            "score": s.score,
            "topic": s.topic
        })

    # Recent completed/started sessions
    recent_sessions_db = db.query(models.InterviewSession).filter(
        models.InterviewSession.user_id == current_user.id
    ).order_by(models.InterviewSession.created_at.desc()).limit(5).all()

    return {
        "total_interviews": total_interviews,
        "average_score": average_score,
        "topic_breakdown": topic_breakdown,
        "score_history": score_history,
        "recent_sessions": recent_sessions_db
    }
