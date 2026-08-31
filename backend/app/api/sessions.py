from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from app.database import get_db
from app.models.db_models import User, InterviewSession, ChatMessage, SessionEvaluation
from app.models.schemas import (
    SessionCreate, SessionResponse, SessionDetail,
    MessageCreate, MessageResponse, SessionEvaluationResponse
)
from app.api.auth import get_current_user
from app.rag.interview_chains import interview_chain

router = APIRouter(prefix="/sessions", tags=["Interview Sessions"])

@router.post("", response_model=SessionDetail)
async def create_session(
    payload: SessionCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    title = payload.title or f"{payload.topic.value} - {payload.difficulty.value} Interview"
    session = InterviewSession(
        user_id=current_user.id,
        topic=payload.topic.value,
        difficulty=payload.difficulty.value,
        mode=payload.mode.value,
        title=title,
        status="IN_PROGRESS"
    )
    db.add(session)
    await db.commit()
    await db.refresh(session)

    # Generate opening question with RAG seed
    opening_q, rag_sources = await interview_chain.generate_opening(
        topic=session.topic,
        difficulty=session.difficulty,
        mode=session.mode
    )

    first_msg = ChatMessage(
        session_id=session.id,
        role="ai",
        content=opening_q,
        rag_sources=rag_sources
    )
    db.add(first_msg)
    await db.commit()

    # Fetch complete session with messages
    stmt = (
        select(InterviewSession)
        .where(InterviewSession.id == session.id)
        .options(selectinload(InterviewSession.messages), selectinload(InterviewSession.evaluation))
    )
    res = await db.execute(stmt)
    full_session = res.scalar_one()

    return full_session

@router.get("", response_model=List[SessionResponse])
async def list_sessions(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    stmt = (
        select(InterviewSession)
        .where(InterviewSession.user_id == current_user.id)
        .options(selectinload(InterviewSession.messages))
        .order_by(InterviewSession.created_at.desc())
    )
    result = await db.execute(stmt)
    sessions = result.scalars().all()

    resp = []
    for s in sessions:
        resp.append(SessionResponse(
            id=s.id,
            user_id=s.user_id,
            topic=s.topic,
            difficulty=s.difficulty,
            mode=s.mode,
            title=s.title,
            status=s.status,
            created_at=s.created_at,
            updated_at=s.updated_at,
            message_count=len(s.messages)
        ))
    return resp

@router.get("/{session_id}", response_model=SessionDetail)
async def get_session(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    stmt = (
        select(InterviewSession)
        .where(InterviewSession.id == session_id, InterviewSession.user_id == current_user.id)
        .options(selectinload(InterviewSession.messages), selectinload(InterviewSession.evaluation))
    )
    result = await db.execute(stmt)
    session = result.scalar_one_or_none()

    if not session:
        raise HTTPException(status_code=404, detail="Interview session not found")

    return session

@router.post("/{session_id}/messages", response_model=MessageResponse)
async def send_message(
    session_id: str,
    payload: MessageCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Fetch session and verify ownership
    stmt = (
        select(InterviewSession)
        .where(InterviewSession.id == session_id, InterviewSession.user_id == current_user.id)
        .options(selectinload(InterviewSession.messages))
    )
    result = await db.execute(stmt)
    session = result.scalar_one_or_none()

    if not session:
        raise HTTPException(status_code=404, detail="Interview session not found")

    if session.status == "COMPLETED":
        raise HTTPException(status_code=400, detail="This interview session has been ended and evaluated.")

    # 1. Save candidate message
    user_msg = ChatMessage(
        session_id=session.id,
        role="user",
        content=payload.content,
        code_snippet=payload.code_snippet,
        language=payload.language
    )
    db.add(user_msg)
    await db.commit()

    # 2. Build history for RAG & LLM
    history = [{"role": m.role, "content": m.content} for m in session.messages]
    history.append({"role": "user", "content": payload.content})

    # 3. Generate AI response via RAG
    ai_text, rag_sources, evaluation_data = await interview_chain.evaluate_and_respond(
        session_topic=session.topic,
        difficulty=session.difficulty,
        history=history,
        user_message=payload.content,
        code_snippet=payload.code_snippet
    )

    ai_msg = ChatMessage(
        session_id=session.id,
        role="ai",
        content=ai_text,
        rag_sources=rag_sources,
        evaluation=evaluation_data
    )
    db.add(ai_msg)
    await db.commit()
    await db.refresh(ai_msg)

    return ai_msg

@router.post("/{session_id}/evaluate", response_model=SessionEvaluationResponse)
async def evaluate_session(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    stmt = (
        select(InterviewSession)
        .where(InterviewSession.id == session_id, InterviewSession.user_id == current_user.id)
        .options(selectinload(InterviewSession.messages), selectinload(InterviewSession.evaluation))
    )
    result = await db.execute(stmt)
    session = result.scalar_one_or_none()

    if not session:
        raise HTTPException(status_code=404, detail="Interview session not found")

    if session.evaluation:
        return session.evaluation

    history = [{"role": m.role, "content": m.content} for m in session.messages]
    
    scorecard_data = await interview_chain.generate_scorecard(
        session_topic=session.topic,
        difficulty=session.difficulty,
        history=history
    )

    evaluation = SessionEvaluation(
        session_id=session.id,
        overall_score=scorecard_data.get("overall_score", 85.0),
        technical_score=scorecard_data.get("technical_score", 85.0),
        communication_score=scorecard_data.get("communication_score", 85.0),
        problem_solving_score=scorecard_data.get("problem_solving_score", 85.0),
        grade=scorecard_data.get("grade", "A"),
        strengths=scorecard_data.get("strengths", ["Solid foundational knowledge"]),
        improvements=scorecard_data.get("improvements", ["Practice complex edge cases"]),
        summary=scorecard_data.get("summary", "Overall solid technical performance.")
    )

    session.status = "COMPLETED"
    db.add(evaluation)
    await db.commit()
    await db.refresh(evaluation)

    return evaluation
