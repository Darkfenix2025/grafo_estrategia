import re
from pathlib import Path

from sqlalchemy.orm import Session

from models.db import Case, Client, Section
from services.embeddings import store_chunks

# ---------------------------------------------------------------------------
# Delimitador del concateneitor:
#   <!-- source: <hash>.pdf | layer: pymupdf -->
#   --- Página N ---
# ---------------------------------------------------------------------------
SOURCE_BLOCK_RE = re.compile(
    r"<!-- source:\s*([a-f0-9]+\.pdf)[^>]*?-->\s*\n((?:--- Página \d+ ---\s*\n)*)(.*?)(?=<!-- source:|$)",
    re.DOTALL | re.IGNORECASE,
)

# Clasificación de tipo de movimiento por palabras clave del texto
MOVEMENT_TYPES = {
    "cedula": r"c[eé]dula de notificaci[oó]n|notificaci[oó]n electr[oó]nica",
    "oficio": r"\boficio\b",
    "resolucion": r"\bresoluci[oó]n\b|\bfallo\b|\bsentencia\b|\bautos y vistos\b|\bresuelvo\b",
    "escrito": r"\bescrito\b|\bdemanda\b|\bcontesta(ci[oó]n)?\b|\brecurso\b|\bapelaci[oó]n\b",
    "pericia": r"\bpericia\b|\bperito\b|\bdictamen pericial\b",
    "audiencia": r"\baudiencia\b",
    "providencia": r"\bprovid[eé]ncia\b|\bpr[oó]vease\b|\bauto\b",
    "liquidacion": r"\bliquidaci[oó]n\b|\bplanilla\b",
}

# Metadata patterns
CASE_NUMBER_RE = re.compile(
    r"(?:expte?\.?|expediente|n[uú]mero?|nro\.?)[:\s°#]*(\d{3,6}[/\-]\d{2,4})"
    r"|(?:Expte[.\s]+Nro[.\s]+)(\d{3,6}[/\-]\d{2,4})",
    re.IGNORECASE,
)
DATE_RE = re.compile(r"\b(\d{1,2})[/\-](\d{1,2})[/\-](\d{2,4})\b")
SOURCE_RE = re.compile(r"poder judicial de la naci[oó]n|pjn|juzgado nacional", re.IGNORECASE)
SCBA_RE = re.compile(r"suprema corte|scba|mev|provincia de buenos aires", re.IGNORECASE)


def _classify_movement(text: str) -> str:
    text_lower = text[:2000].lower()
    for mtype, pattern in MOVEMENT_TYPES.items():
        if re.search(pattern, text_lower):
            return mtype
    return "movimiento"


def _extract_dates(text: str) -> list[str]:
    return [f"{m.group(1)}/{m.group(2)}/{m.group(3)}" for m in DATE_RE.finditer(text)]


def _extract_metadata(content: str, filename: str) -> dict:
    """Extrae metadata global del expediente a partir del contenido completo."""
    meta = {
        "case_number": None,
        "case_type": None,
        "source": None,
        "last_date": None,
    }

    # Fuente
    fn_lower = filename.lower()
    if "pjn" in fn_lower or SOURCE_RE.search(content[:3000]):
        meta["source"] = "PJN"
    elif "scba" in fn_lower or "mev" in fn_lower or SCBA_RE.search(content[:3000]):
        meta["source"] = "SCBA"

    # Número de expediente
    m = CASE_NUMBER_RE.search(content[:5000])
    if m:
        # El regex tiene dos grupos alternativos, tomar el que matcheó
        meta["case_number"] = (m.group(1) or m.group(2)).strip()

    # Tipo de caso
    case_types = {
        "divorcio": r"divorcio|disoluci[oó]n del v[ií]nculo",
        "division_bienes": r"divisi[oó]n de bienes|liquidaci[oó]n de sociedad conyugal",
        "insania": r"insan[ií]a|interdicci[oó]n|incapacidad",
        "comunicacion": r"comunicaci[oó]n|acceso|visitas|r[eé]gimen de",
        "alimentos": r"alimentos|pensi[oó]n alimenticia",
        "violencia": r"violencia|medidas cautelares|protecci[oó]n",
        "tenencia": r"tenencia|custodia|cuidado personal",
        "laboral": r"despido|laboral|contrato de trabajo|ART\b|accidente de trabajo",
    }
    content_lower = content[:8000].lower()
    for ctype, pattern in case_types.items():
        if re.search(pattern, content_lower):
            meta["case_type"] = ctype
            break

    # Última fecha encontrada en el documento
    dates = _extract_dates(content)
    if dates:
        meta["last_date"] = dates[-1]

    return meta


def _segment_by_movements(content: str) -> list[dict]:
    """
    Segmenta el contenido del concateneitor en movimientos individuales.
    Cada bloque <!-- source: HASH.pdf --> es un movimiento/documento separado.
    Retorna lista de dicts con: section_type, content, source_hash, pages.
    """
    movements = []

    for m in SOURCE_BLOCK_RE.finditer(content):
        source_hash = m.group(1)
        page_headers = m.group(2).strip()  # "--- Página N ---" (puede ser vacío)
        body = m.group(3).strip()

        if not body or len(body) < 30:
            continue

        # Extraer número de páginas
        page_nums = re.findall(r"--- Página (\d+) ---", page_headers + m.group(0))

        movement_type = _classify_movement(body)

        movements.append({
            "section_type": movement_type,
            "content": body,
            "source_hash": source_hash[:16],  # Solo los primeros 16 chars del hash
            "pages": ",".join(page_nums) if page_nums else "1",
        })

    # Fallback: si el regex no encontró nada, tratar el documento completo como un chunk
    if not movements:
        return [{"section_type": "general", "content": content.strip()}]

    return movements


def ingest_file(
    db: Session,
    file_path: str,
    client_name: str,
    client_dni: str | None = None,
    case_number: str | None = None,
    case_type: str | None = None,
) -> dict:
    """
    Ingesta un archivo .md del concateneitor:
    - Detecta metadata global del expediente
    - Segmenta por movimiento individual (un chunk = un documento/acto procesal)
    - Almacena en SQLite + ChromaDB
    """
    path = Path(file_path)
    content = path.read_text(encoding="utf-8", errors="replace")

    # Buscar o crear cliente
    client = db.query(Client).filter(Client.name == client_name).first()
    if not client:
        client = Client(name=client_name, dni=client_dni)
        db.add(client)
        db.flush()

    # Extraer metadata global
    meta = _extract_metadata(content, path.name)
    if case_number:
        meta["case_number"] = case_number
    if case_type:
        meta["case_type"] = case_type

    # Crear expediente
    case = Case(
        client_id=client.id,
        case_number=meta["case_number"],
        case_type=meta["case_type"],
        source=meta["source"],
        last_date=meta["last_date"],
        file_path=str(path),
    )
    db.add(case)
    db.flush()

    # Segmentar en movimientos
    movements = _segment_by_movements(content)

    # Almacenar secciones en SQLite (una fila por movimiento)
    for i, mov in enumerate(movements):
        section = Section(
            case_id=case.id,
            section_type=mov["section_type"],
            content=mov["content"],
            chunk_index=i,
        )
        db.add(section)

    db.flush()

    # Generar resumen a partir de los primeros movimientos significativos
    summary_parts = []
    for mov in movements[:5]:
        if len(mov["content"]) > 100:
            summary_parts.append(f"[{mov['section_type']}] {mov['content'][:300]}")
    summary_text = "\n\n".join(summary_parts)
    case.summary = summary_text[:1000] + "..." if len(summary_text) > 1000 else summary_text

    db.commit()

    # Generar embeddings y almacenar en ChromaDB
    # store_chunks maneja internamente el sub-chunking de movimientos largos
    store_chunks(case.id, movements)

    db.refresh(case)

    # Extraer entidades (personas, juzgados, artículos, montos)
    try:
        from services.entity_extractor import extract_entities
        extract_entities(db, case.id)
    except Exception:
        pass  # No bloquear si falla la extracción

    return {
        "case_id": case.id,
        "client_id": client.id,
        "sections_count": len(movements),
        "summary": case.summary or "",
    }
