from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from models.db import Presentacion, get_db
from models.schemas import PresentacionCreate, PresentacionUpdate, PresentacionResponse
from services.presentaciones import (
    create_presentacion, update_presentacion, delete_presentacion, link_hallazgo,
)

router = APIRouter(prefix="/api/presentaciones", tags=["presentaciones"])


@router.get("/", response_model=list[PresentacionResponse])
def list_presentaciones(
    case_id: int | None = None,
    presentacion_type: str | None = None,
    estado: str | None = None,
    db: Session = Depends(get_db),
):
    q = db.query(Presentacion)
    if case_id:
        q = q.filter(Presentacion.case_id == case_id)
    if presentacion_type:
        q = q.filter(Presentacion.presentacion_type == presentacion_type)
    if estado:
        q = q.filter(Presentacion.estado == estado)
    return q.all()


@router.get("/{pres_id}", response_model=PresentacionResponse)
def get_presentacion(pres_id: int, db: Session = Depends(get_db)):
    pres = db.query(Presentacion).filter(Presentacion.id == pres_id).first()
    if not pres:
        raise HTTPException(status_code=404, detail="Presentación no encontrada")
    return pres


@router.get("/{pres_id}/details")
def get_presentacion_details(pres_id: int, db: Session = Depends(get_db)):
    pres = db.query(Presentacion).filter(Presentacion.id == pres_id).first()
    if not pres:
        raise HTTPException(status_code=404, detail="Presentación no encontrada")
    return {
        "presentacion": PresentacionResponse.model_validate(pres),
        "hallazgos": [
            {"id": h.id, "title": h.title, "description": h.description}
            for h in pres.hallazgos
        ],
    }


@router.post("/", response_model=PresentacionResponse)
def create(data: PresentacionCreate, db: Session = Depends(get_db)):
    return create_presentacion(db, data.model_dump())


@router.put("/{pres_id}", response_model=PresentacionResponse)
def update(pres_id: int, data: PresentacionUpdate, db: Session = Depends(get_db)):
    result = update_presentacion(db, pres_id, data.model_dump(exclude_unset=True))
    if not result:
        raise HTTPException(status_code=404, detail="Presentación no encontrada")
    return result


@router.delete("/{pres_id}")
def delete(pres_id: int, db: Session = Depends(get_db)):
    if not delete_presentacion(db, pres_id):
        raise HTTPException(status_code=404, detail="Presentación no encontrada")
    return {"ok": True}


@router.post("/{pres_id}/link-hallazgo/{hallazgo_id}")
def link(pres_id: int, hallazgo_id: int, db: Session = Depends(get_db)):
    ok = link_hallazgo(db, pres_id, hallazgo_id)
    if not ok:
        return {"ok": False, "message": "Ya existía el vínculo"}
    return {"ok": True}
