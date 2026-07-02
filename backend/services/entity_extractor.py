import re
from sqlalchemy.orm import Session
from models.db import Entity, Case


# Patrones de extracción
PERSON_PATTERN = re.compile(
    r"(?:Sr\.?|Sra\.?|D\.|Dña\.?|Don|Doña)\s+([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+(?:\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+){1,3})",
)
DNI_PATTERN = re.compile(r"\b(?:DNI|documento)\s*[:\-]?\s*(\d{7,8})\b", re.IGNORECASE)
DATE_PATTERN = re.compile(r"\b\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4}\b")
AMOUNT_PATTERN = re.compile(r"\$\s*[\d.,]+|\b\d+[\d.,]*\s*(?:pesos|d[oó]lares|usd)\b", re.IGNORECASE)
COURT_PATTERN = re.compile(
    r"(?:Juzgado|Tribunal|C[aá]mara)\s+(?:de\s+)?(?:[A-ZÁÉÍÓÚÑ]\w+(?:\s+\w+){0,5})",
    re.IGNORECASE,
)
ARTICLE_PATTERN = re.compile(
    r"(?:art(?:iculo|\.)?\s+)(\d+(?:\s*(?:y|,)\s*\d+)*)\s*(?:de\s+)?(?:la\s+)?(?:ley|c[oó]digo|cn)?",
    re.IGNORECASE,
)


def extract_entities(db: Session, case_id: int):
    """Extrae entidades de todas las secciones de un expediente y las almacena."""
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        return []

    sections = case.sections
    full_text = "\n".join(s.content or "" for s in sections)
    entities = []

    # Personas
    for m in PERSON_PATTERN.finditer(full_text):
        name = m.group(1).strip()
        if len(name) > 5:
            entities.append({"entity_type": "persona", "name": name, "context": _get_context(full_text, m.start())})

    # DNIs
    for m in DNI_PATTERN.finditer(full_text):
        entities.append({"entity_type": "dni", "name": m.group(1), "context": _get_context(full_text, m.start())})

    # Artículos citados
    for m in ARTICLE_PATTERN.finditer(full_text):
        entities.append({
            "entity_type": "concepto_legal",
            "name": f"Art. {m.group(1)}",
            "context": _get_context(full_text, m.start()),
        })

    # Juzgados
    for m in COURT_PATTERN.finditer(full_text):
        entities.append({
            "entity_type": "juzgado",
            "name": m.group(0).strip(),
            "context": _get_context(full_text, m.start()),
        })

    # Montos
    for m in AMOUNT_PATTERN.finditer(full_text):
        entities.append({
            "entity_type": "monto",
            "name": m.group(0).strip(),
            "context": _get_context(full_text, m.start()),
        })

    # Guardar en DB
    for ent in entities:
        db.add(Entity(case_id=case_id, **ent))

    db.commit()
    return entities


def _get_context(text: str, pos: int, window: int = 100) -> str:
    start = max(0, pos - window)
    end = min(len(text), pos + window)
    return text[start:end].strip()
