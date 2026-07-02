from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from models.db import get_db
from models.schemas import GraphResponse
from services.graph import build_client_graph, build_full_graph

router = APIRouter(prefix="/api", tags=["graph"])


@router.get("/clients/{client_id}/graph", response_model=GraphResponse)
def client_graph(client_id: int, db: Session = Depends(get_db)):
    return build_client_graph(db, client_id)


@router.get("/graph/relations", response_model=GraphResponse)
def full_graph(db: Session = Depends(get_db)):
    return build_full_graph(db)
