import json
from datetime import datetime

from sqlalchemy import (
    Boolean, Column, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint,
    create_engine,
)
from sqlalchemy.orm import DeclarativeBase, Session, relationship, sessionmaker

from config import settings


class Base(DeclarativeBase):
    pass


class Client(Base):
    __tablename__ = "clients"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    dni = Column(String)
    folder_path = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

    cases = relationship("Case", back_populates="client")
    patterns = relationship("Pattern", back_populates="client")


class Case(Base):
    __tablename__ = "cases"

    id = Column(Integer, primary_key=True)
    client_id = Column(Integer, ForeignKey("clients.id"))
    case_number = Column(String)
    case_type = Column(String)
    source = Column(String)
    status = Column(String, default="activo")
    last_date = Column(String)
    file_path = Column(String)
    summary = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    client = relationship("Client", back_populates="cases")
    sections = relationship("Section", back_populates="case")
    entities = relationship("Entity", back_populates="case")
    presentaciones = relationship("Presentacion", back_populates="case")
    hallazgos_origin = relationship("Hallazgo", back_populates="source_case", foreign_keys="Hallazgo.source_case_id")


class Section(Base):
    __tablename__ = "sections"

    id = Column(Integer, primary_key=True)
    case_id = Column(Integer, ForeignKey("cases.id"))
    section_type = Column(String)
    content = Column(Text)
    chunk_index = Column(Integer)

    case = relationship("Case", back_populates="sections")


class Entity(Base):
    __tablename__ = "entities"

    id = Column(Integer, primary_key=True)
    case_id = Column(Integer, ForeignKey("cases.id"))
    entity_type = Column(String)
    name = Column(String)
    context = Column(Text)

    case = relationship("Case", back_populates="entities")


class Pattern(Base):
    __tablename__ = "patterns"

    id = Column(Integer, primary_key=True)
    client_id = Column(Integer, ForeignKey("clients.id"))
    pattern_type = Column(String)
    title = Column(String)
    description = Column(Text)
    related_cases = Column(Text)  # JSON array of case_ids
    priority = Column(String, default="media")
    created_at = Column(DateTime, default=datetime.utcnow)

    client = relationship("Client", back_populates="patterns")


class Hallazgo(Base):
    __tablename__ = "hallazgos"

    id = Column(Integer, primary_key=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    hallazgo_type = Column(String, nullable=False)
    area_legal = Column(String)
    jurisdiccion = Column(String)
    tags = Column(Text, default="[]")  # JSON array
    embedding = Column(Text)
    source_case_id = Column(Integer, ForeignKey("cases.id"))
    is_reusable = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    source_case = relationship("Case", back_populates="hallazgos_origin", foreign_keys=[source_case_id])
    presentaciones = relationship("Presentacion", secondary="hallazgo_presentacion", back_populates="hallazgos")
    casos = relationship("Case", secondary="hallazgo_caso", backref="hallazgos_vinculados")


class Presentacion(Base):
    __tablename__ = "presentaciones"

    id = Column(Integer, primary_key=True)
    title = Column(String, nullable=False)
    presentacion_type = Column(String, nullable=False)
    case_id = Column(Integer, ForeignKey("cases.id"))
    content = Column(Text)
    file_path = Column(String)
    estado = Column(String, default="borrador")
    resultado = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    case = relationship("Case", back_populates="presentaciones")
    hallazgos = relationship("Hallazgo", secondary="hallazgo_presentacion", back_populates="presentaciones")


class HallazgoPresentacion(Base):
    __tablename__ = "hallazgo_presentacion"

    id = Column(Integer, primary_key=True)
    hallazgo_id = Column(Integer, ForeignKey("hallazgos.id", ondelete="CASCADE"), nullable=False)
    presentacion_id = Column(Integer, ForeignKey("presentaciones.id", ondelete="CASCADE"), nullable=False)
    relevance = Column(String, default="directa")

    __table_args__ = (UniqueConstraint("hallazgo_id", "presentacion_id"),)


class HallazgoCaso(Base):
    __tablename__ = "hallazgo_caso"

    id = Column(Integer, primary_key=True)
    hallazgo_id = Column(Integer, ForeignKey("hallazgos.id", ondelete="CASCADE"), nullable=False)
    case_id = Column(Integer, ForeignKey("cases.id", ondelete="CASCADE"), nullable=False)
    relevance = Column(String, default="aplicable")

    __table_args__ = (UniqueConstraint("hallazgo_id", "case_id"),)


class ChatSession(Base):
    __tablename__ = "chat_sessions"

    id = Column(Integer, primary_key=True)
    case_id = Column(Integer, ForeignKey("cases.id"))
    created_at = Column(DateTime, default=datetime.utcnow)

    messages = relationship("ChatMessage", back_populates="session", order_by="ChatMessage.id")


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True)
    session_id = Column(Integer, ForeignKey("chat_sessions.id"))
    role = Column(String)  # user, assistant, system
    content = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    session = relationship("ChatSession", back_populates="messages")


# Engine and session factory
engine = create_engine(f"sqlite:///{settings.db_path}", echo=False)
SessionLocal = sessionmaker(bind=engine)


def init_db():
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
