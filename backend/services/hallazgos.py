import json
from sqlalchemy.orm import Session

from models.db import Hallazgo, HallazgoCaso, Case
from services.embeddings import store_hallazgo, delete_hallazgo, search_hallazgos


def create_hallazgo(db: Session, data: dict) -> Hallazgo:
    tags_json = json.dumps(data.get("tags", []))
    hallazgo = Hallazgo(
        title=data["title"],
        description=data["description"],
        hallazgo_type=data["hallazgo_type"],
        area_legal=data.get("area_legal"),
        jurisdiccion=data.get("jurisdiccion"),
        tags=tags_json,
        source_case_id=data.get("source_case_id"),
        is_reusable=data.get("is_reusable", True),
    )
    db.add(hallazgo)
    db.flush()
    db.commit()
    db.refresh(hallazgo)

    # Indexar en ChromaDB
    tags = data.get("tags", [])
    store_hallazgo(hallazgo.id, hallazgo.title, hallazgo.description, tags)

    return hallazgo


def update_hallazgo(db: Session, hallazgo_id: int, data: dict) -> Hallazgo | None:
    hallazgo = db.query(Hallazgo).filter(Hallazgo.id == hallazgo_id).first()
    if not hallazgo:
        return None

    for key, value in data.items():
        if value is not None:
            if key == "tags":
                value = json.dumps(value)
            setattr(hallazgo, key, value)

    db.commit()
    db.refresh(hallazgo)

    # Re-indexar en ChromaDB
    tags = json.loads(hallazgo.tags or "[]")
    store_hallazgo(hallazgo.id, hallazgo.title, hallazgo.description, tags)

    return hallazgo


def delete_hallazgo_by_id(db: Session, hallazgo_id: int) -> bool:
    hallazgo = db.query(Hallazgo).filter(Hallazgo.id == hallazgo_id).first()
    if not hallazgo:
        return False
    db.delete(hallazgo)
    db.commit()
    delete_hallazgo(hallazgo_id)
    return True


def link_hallazgo_to_case(db: Session, hallazgo_id: int, case_id: int, relevance: str = "aplicable") -> bool:
    existing = db.query(HallazgoCaso).filter(
        HallazgoCaso.hallazgo_id == hallazgo_id,
        HallazgoCaso.case_id == case_id,
    ).first()
    if existing:
        return False
    link = HallazgoCaso(hallazgo_id=hallazgo_id, case_id=case_id, relevance=relevance)
    db.add(link)
    db.commit()
    return True


def search_hallazgos_semantic(query: str, n_results: int = 5):
    return search_hallazgos(query, n_results=n_results)
