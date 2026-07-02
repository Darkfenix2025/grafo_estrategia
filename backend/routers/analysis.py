from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from models.db import Pattern, get_db
from models.schemas import PatternResponse, SearchRequest
from services.analyzer import analyze_client_cases, search_and_analyze

router = APIRouter(prefix="/api", tags=["analysis"])


@router.get("/analysis/{client_id}")
def run_analysis(client_id: int, db: Session = Depends(get_db)):
    """Ejecuta análisis cruzado para un cliente."""
    patterns = analyze_client_cases(db, client_id)
    return {"patterns": patterns, "count": len(patterns)}


@router.post("/analysis/search")
def semantic_search(data: SearchRequest, db: Session = Depends(get_db)):
    """Búsqueda semántica + análisis LLM."""
    return search_and_analyze(db, data.query, data.case_ids)


@router.get("/patterns/{client_id}", response_model=list[PatternResponse])
def list_patterns(client_id: int, db: Session = Depends(get_db)):
    return db.query(Pattern).filter(Pattern.client_id == client_id).all()
