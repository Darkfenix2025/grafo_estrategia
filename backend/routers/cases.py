from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session

from models.db import Case, get_db
from models.schemas import CaseResponse, IngestResponse
from services.ingestion import ingest_file
from services.analyzer import suggest_hallazgos

router = APIRouter(prefix="/api/cases", tags=["cases"])


@router.get("/", response_model=list[CaseResponse])
def list_cases(client_id: int | None = None, case_type: str | None = None, db: Session = Depends(get_db)):
    q = db.query(Case)
    if client_id:
        q = q.filter(Case.client_id == client_id)
    if case_type:
        q = q.filter(Case.case_type == case_type)
    return q.all()


@router.get("/{case_id}", response_model=CaseResponse)
def get_case(case_id: int, db: Session = Depends(get_db)):
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Expediente no encontrado")
    return case


@router.post("/ingest", response_model=IngestResponse)
async def ingest_case(
    file: UploadFile = File(...),
    client_name: str = Form(...),
    client_dni: str | None = Form(None),
    case_number: str | None = Form(None),
    case_type: str | None = Form(None),
    db: Session = Depends(get_db),
):
    """Sube un .md y lo procesa: extrae metadata, secciones, embeddings."""
    import tempfile, os
    suffix = file.filename or ".md"
    with tempfile.NamedTemporaryFile(delete=False, suffix=f"_{suffix}") as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = tmp.name

    try:
        result = ingest_file(db, tmp_path, client_name, client_dni, case_number, case_type)
    finally:
        os.unlink(tmp_path)

    return result


@router.get("/{case_id}/suggested-hallazgos")
def get_suggested_hallazgos(case_id: int, db: Session = Depends(get_db)):
    """Hallazgos del estudio que aplican a este expediente."""
    return suggest_hallazgos(db, case_id)
