import json
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from models.db import get_db
from models.schemas import ChatSessionCreate, ChatSessionResponse, ChatMessageCreate
from services.chat import create_session, get_session, get_history, chat_stream, save_as_presentacion

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("/sessions", response_model=ChatSessionResponse)
def create_chat_session(data: ChatSessionCreate, db: Session = Depends(get_db)):
    return create_session(db, data.case_id)


@router.get("/sessions/{session_id}", response_model=ChatSessionResponse)
def get_chat_session(session_id: int, db: Session = Depends(get_db)):
    session = get_session(db, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Sesión no encontrada")
    return session


@router.get("/sessions/{session_id}/messages")
def get_chat_messages(session_id: int, db: Session = Depends(get_db)):
    session = get_session(db, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Sesión no encontrada")
    return get_history(db, session_id)


@router.post("/sessions/{session_id}/messages")
def send_message(session_id: int, data: ChatMessageCreate, db: Session = Depends(get_db)):
    session = get_session(db, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Sesión no encontrada")

    def event_stream():
        try:
            for token in chat_stream(session_id, data.content, db):
                yield f"data: {json.dumps({'token': token})}\n\n"
            yield f"data: {json.dumps({'done': True})}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)})}\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@router.post("/sessions/{session_id}/save")
def save_chat_as_presentacion(session_id: int, db: Session = Depends(get_db)):
    try:
        result = save_as_presentacion(db, session_id)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
