from datetime import datetime
from pydantic import BaseModel


# --- Client ---
class ClientCreate(BaseModel):
    name: str
    dni: str | None = None
    folder_path: str | None = None


class ClientResponse(BaseModel):
    id: int
    name: str
    dni: str | None
    folder_path: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


# --- Case ---
class CaseCreate(BaseModel):
    client_id: int
    case_number: str | None = None
    case_type: str | None = None
    source: str | None = None
    status: str = "activo"
    file_path: str | None = None


class CaseResponse(BaseModel):
    id: int
    client_id: int
    case_number: str | None
    case_type: str | None
    source: str | None
    status: str | None
    last_date: str | None
    file_path: str | None
    summary: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


# --- Section ---
class SectionResponse(BaseModel):
    id: int
    case_id: int
    section_type: str | None
    content: str | None
    chunk_index: int | None

    model_config = {"from_attributes": True}


# --- Entity ---
class EntityResponse(BaseModel):
    id: int
    case_id: int
    entity_type: str | None
    name: str | None
    context: str | None

    model_config = {"from_attributes": True}


# --- Pattern ---
class PatternCreate(BaseModel):
    client_id: int
    pattern_type: str
    title: str
    description: str
    related_cases: str = "[]"
    priority: str = "media"


class PatternResponse(BaseModel):
    id: int
    client_id: int
    pattern_type: str
    title: str
    description: str
    related_cases: str | None
    priority: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


# --- Hallazgo ---
class HallazgoCreate(BaseModel):
    title: str
    description: str
    hallazgo_type: str
    area_legal: str | None = None
    jurisdiccion: str | None = None
    tags: list[str] = []
    source_case_id: int | None = None
    is_reusable: bool = True


class HallazgoUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    hallazgo_type: str | None = None
    area_legal: str | None = None
    jurisdiccion: str | None = None
    tags: list[str] | None = None
    is_reusable: bool | None = None


class HallazgoResponse(BaseModel):
    id: int
    title: str
    description: str
    hallazgo_type: str
    area_legal: str | None
    jurisdiccion: str | None
    tags: str | None
    source_case_id: int | None
    is_reusable: bool | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# --- Presentacion ---
class PresentacionCreate(BaseModel):
    title: str
    presentacion_type: str
    case_id: int | None = None
    content: str | None = None
    file_path: str | None = None
    estado: str = "borrador"


class PresentacionUpdate(BaseModel):
    title: str | None = None
    presentacion_type: str | None = None
    content: str | None = None
    file_path: str | None = None
    estado: str | None = None
    resultado: str | None = None


class PresentacionResponse(BaseModel):
    id: int
    title: str
    presentacion_type: str
    case_id: int | None
    content: str | None
    file_path: str | None
    estado: str | None
    resultado: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# --- Chat ---
class ChatSessionCreate(BaseModel):
    case_id: int


class ChatSessionResponse(BaseModel):
    id: int
    case_id: int
    created_at: datetime

    model_config = {"from_attributes": True}


class ChatMessageCreate(BaseModel):
    content: str


class ChatMessageResponse(BaseModel):
    id: int
    session_id: int
    role: str
    content: str
    created_at: datetime

    model_config = {"from_attributes": True}


# --- Ingest ---
class IngestRequest(BaseModel):
    client_name: str
    client_dni: str | None = None
    case_number: str | None = None
    case_type: str | None = None


class IngestResponse(BaseModel):
    case_id: int
    client_id: int
    sections_count: int
    summary: str


# --- Search ---
class SearchRequest(BaseModel):
    query: str
    case_ids: list[int] | None = None
    n_results: int = 10


class SearchResult(BaseModel):
    id: str
    content: str
    score: float
    metadata: dict


# --- Graph ---
class GraphNode(BaseModel):
    id: str
    label: str
    type: str  # client, case, entity, hallazgo, presentacion, pattern
    data: dict


class GraphEdge(BaseModel):
    id: str
    source: str
    target: str
    label: str


class GraphResponse(BaseModel):
    nodes: list[GraphNode]
    edges: list[GraphEdge]
