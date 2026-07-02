from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from models.db import Hallazgo, get_db
from models.schemas import HallazgoCreate, HallazgoUpdate, HallazgoResponse
from services.hallazgos import (
    create_hallazgo, update_hallazgo, delete_hallazgo_by_id,
    link_hallazgo_to_case, search_hallazgos_semantic,
)

router = APIRouter(prefix="/api/hallazgos", tags=["hallazgos"])


@router.get("/", response_model=list[HallazgoResponse])
def list_hallazgos(
    hallazgo_type: str | None = None,
    area_legal: str | None = None,
    jurisdiccion: str | None = None,
    db: Session = Depends(get_db),
):
    q = db.query(Hallazgo)
    if hallazgo_type:
        q = q.filter(Hallazgo.hallazgo_type == hallazgo_type)
    if area_legal:
        q = q.filter(Hallazgo.area_legal == area_legal)
    if jurisdiccion:
        q = q.filter(Hallazgo.jurisdiccion == jurisdiccion)
    return q.all()


@router.get("/{hallazgo_id}", response_model=HallazgoResponse)
def get_hallazgo(hallazgo_id: int, db: Session = Depends(get_db)):
    h = db.query(Hallazgo).filter(Hallazgo.id == hallazgo_id).first()
    if not h:
        raise HTTPException(status_code=404, detail="Hallazgo no encontrado")
    return h


@router.post("/", response_model=HallazgoResponse)
def create(data: HallazgoCreate, db: Session = Depends(get_db)):
    return create_hallazgo(db, data.model_dump())


@router.put("/{hallazgo_id}", response_model=HallazgoResponse)
def update(hallazgo_id: int, data: HallazgoUpdate, db: Session = Depends(get_db)):
    result = update_hallazgo(db, hallazgo_id, data.model_dump(exclude_unset=True))
    if not result:
        raise HTTPException(status_code=404, detail="Hallazgo no encontrado")
    return result


@router.delete("/{hallazgo_id}")
def delete(hallazgo_id: int, db: Session = Depends(get_db)):
    if not delete_hallazgo_by_id(db, hallazgo_id):
        raise HTTPException(status_code=404, detail="Hallazgo no encontrado")
    return {"ok": True}


@router.post("/search")
def search(data: dict, db: Session = Depends(get_db)):
    return search_hallazgos_semantic(data.get("query", ""), data.get("n_results", 5))


@router.post("/{hallazgo_id}/link-case/{case_id}")
def link_case(hallazgo_id: int, case_id: int, db: Session = Depends(get_db)):
    ok = link_hallazgo_to_case(db, hallazgo_id, case_id)
    if not ok:
        return {"ok": False, "message": "Ya existía el vínculo"}
    return {"ok": True}
