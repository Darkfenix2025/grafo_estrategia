from sqlalchemy.orm import Session

from models.db import Presentacion, HallazgoPresentacion


def create_presentacion(db: Session, data: dict) -> Presentacion:
    pres = Presentacion(
        title=data["title"],
        presentacion_type=data["presentacion_type"],
        case_id=data.get("case_id"),
        content=data.get("content"),
        file_path=data.get("file_path"),
        estado=data.get("estado", "borrador"),
    )
    db.add(pres)
    db.commit()
    db.refresh(pres)
    return pres


def update_presentacion(db: Session, pres_id: int, data: dict) -> Presentacion | None:
    pres = db.query(Presentacion).filter(Presentacion.id == pres_id).first()
    if not pres:
        return None
    for key, value in data.items():
        if value is not None:
            setattr(pres, key, value)
    db.commit()
    db.refresh(pres)
    return pres


def delete_presentacion(db: Session, pres_id: int) -> bool:
    pres = db.query(Presentacion).filter(Presentacion.id == pres_id).first()
    if not pres:
        return False
    db.delete(pres)
    db.commit()
    return True


def link_hallazgo(db: Session, pres_id: int, hallazgo_id: int, relevance: str = "directa") -> bool:
    existing = db.query(HallazgoPresentacion).filter(
        HallazgoPresentacion.hallazgo_id == hallazgo_id,
        HallazgoPresentacion.presentacion_id == pres_id,
    ).first()
    if existing:
        return False
    link = HallazgoPresentacion(hallazgo_id=hallazgo_id, presentacion_id=pres_id, relevance=relevance)
    db.add(link)
    db.commit()
    return True
