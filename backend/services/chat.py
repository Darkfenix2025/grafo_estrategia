import json
import ollama
from sqlalchemy.orm import Session

from config import settings
from models.db import ChatSession, ChatMessage, Case, Hallazgo, HallazgoCaso


SYSTEM_PROMPT = """Sos un asistente legal especializado en derecho de familia argentino.
Tu tarea es ayudar a redactar presentaciones judiciales (demandas, contestaciones, recursos, informes).

Tenés acceso a:
- El resumen del expediente actual
- La estrategia sugerida por el análisis del estudio
- Los hallazgos vinculados al caso

Reglas:
- Usá lenguaje legal formal pero claro
- Citá artículos de ley cuando corresponda
- Si el usuario pide algo que no corresponde al caso, advertilo
- Al finalizar un borrador, ofrecé guardarlo como presentación"""


def create_session(db: Session, case_id: int) -> ChatSession:
    session = ChatSession(case_id=case_id)
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


def get_session(db: Session, session_id: int) -> ChatSession | None:
    return db.query(ChatSession).filter(ChatSession.id == session_id).first()


def get_history(db: Session, session_id: int) -> list[dict]:
    messages = db.query(ChatMessage).filter(ChatMessage.session_id == session_id).order_by(ChatMessage.id).all()
    return [{"role": m.role, "content": m.content} for m in messages]


def _build_context(db: Session, case_id: int, history: list[dict]) -> list[dict]:
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        return []

    summary = case.summary or ""
    if not summary and case.sections:
        summary = case.sections[0].content[:2000] if case.sections[0].content else ""

    # Obtener hallazgos vinculados
    hallazgo_links = db.query(HallazgoCaso).filter(HallazgoCaso.case_id == case_id).all()
    hallazgos = []
    for link in hallazgo_links:
        h = db.query(Hallazgo).filter(Hallazgo.id == link.hallazgo_id).first()
        if h:
            hallazgos.append({"title": h.title, "description": h.description})

    system_msg = f"""{SYSTEM_PROMPT}

=== RESUMEN DEL EXPEDIENTE ===
{summary[:3000]}

=== HALLAZGOS APLICABLES ===
{chr(10).join(f"- {h['title']}: {h['description'][:200]}" for h in hallazgos) if hallazgos else "No hay hallazgos vinculados aún."}
"""
    messages = [{"role": "system", "content": system_msg}]
    messages.extend(history[-30:])
    return messages


def chat_stream(session_id: int, user_message: str, db: Session):
    """Genera respuesta streaming con gemma4:12b."""
    session = db.query(ChatSession).filter(ChatSession.id == session_id).first()
    if not session:
        raise ValueError("Sesión no encontrada")

    history = get_history(db, session_id)
    messages = _build_context(db, session.case_id, history)
    messages.append({"role": "user", "content": user_message})

    stream = ollama.chat(
        model=settings.chat_model,
        messages=messages,
        options={"num_ctx": settings.chat_ctx_size},
        stream=True,
    )

    full_response = ""
    for chunk in stream:
        token = chunk["message"]["content"]
        full_response += token
        yield token

    # Guardar mensajes en DB
    db.add(ChatMessage(session_id=session_id, role="user", content=user_message))
    db.add(ChatMessage(session_id=session_id, role="assistant", content=full_response))
    db.commit()


def save_as_presentacion(db: Session, session_id: int) -> dict:
    """Guarda el último mensaje del asistente como presentación."""
    session = db.query(ChatSession).filter(ChatSession.id == session_id).first()
    if not session:
        raise ValueError("Sesión no encontrada")

    last_msg = (
        db.query(ChatMessage)
        .filter(ChatMessage.session_id == session_id, ChatMessage.role == "assistant")
        .order_by(ChatMessage.id.desc())
        .first()
    )
    if not last_msg:
        raise ValueError("No hay respuesta del asistente para guardar")

    from models.db import Presentacion
    pres = Presentacion(
        title=f"Borrador - Chat sesión {session_id}",
        presentacion_type="escrito",
        case_id=session.case_id,
        content=last_msg.content,
        estado="borrador",
    )
    db.add(pres)
    db.commit()
    db.refresh(pres)

    return {"presentacion_id": pres.id, "title": pres.title}
