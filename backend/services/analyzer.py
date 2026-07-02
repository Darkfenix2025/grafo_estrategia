import json
import os

from google import genai
from sqlalchemy.orm import Session

from config import settings
from models.db import Case, Pattern, Client
from services.embeddings import search_similar


_client = genai.Client(api_key=settings.gemini_api_key)

ANALYSIS_PROMPT = """Sos un asistente legal especializado en derecho de familia argentino.

Dado el siguiente conjunto de expedientes de un mismo cliente, identificá:

1. PATRONES ESTRATÉGICOS: argumentos o pruebas de un caso que fortalezcan otro
2. CONTRADICCIONES: declaraciones o hechos incompatibles entre casos
3. OPORTUNIDADES: plazos, recursos o acciones que se coordinan
4. RIESGOS: situaciones donde un resultado negativo afecta otro caso

Para cada hallazgo, respondé EXACTAMENTE en este formato JSON (array de objetos):
[
  {{
    "type": "patron|contradiccion|oportunidad|riesgo",
    "title": "título descriptivo corto",
    "description": "explicación detallada",
    "priority": "alta|media|baja",
    "action": "acción concreta sugerida"
  }}
]

Expedientes:
{cases_text}"""


def analyze_client_cases(db: Session, client_id: int) -> list[dict]:
    """Analiza todos los expedientes de un cliente y detecta patrones cruzados."""
    cases = db.query(Case).filter(Case.client_id == client_id).all()
    if len(cases) < 2:
        return []

    # Armar texto de expedientes para el prompt
    cases_text = ""
    for c in cases:
        sections_text = "\n".join(
            f"[{s.section_type}]: {(s.content or '')[:1500]}"
            for s in c.sections[:5]
        )
        cases_text += f"\n--- Expediente {c.case_number or c.id} ({c.case_type or 'sin tipo'}) ---\n"
        cases_text += sections_text + "\n"

    # Llamar a Gemini
    prompt = ANALYSIS_PROMPT.format(cases_text=cases_text[:12000])  # Limitar para no pasarnos
    response = _client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
    )

    # Parsear respuesta
    patterns = _parse_patterns(response.text)

    # Guardar en DB
    for p in patterns:
        pattern = Pattern(
            client_id=client_id,
            pattern_type=p.get("type", "patron"),
            title=p.get("title", ""),
            description=p.get("description", ""),
            priority=p.get("priority", "media"),
            related_cases=json.dumps([c.id for c in cases]),
        )
        db.add(pattern)

    db.commit()
    return patterns


def search_and_analyze(db: Session, query: str, case_ids: list[int] | None = None) -> dict:
    """Búsqueda semántica + análisis LLM de los resultados."""
    results = search_similar(query, n_results=5, case_ids=case_ids)

    if not results or not results.get("documents"):
        return {"results": [], "analysis": "No se encontraron resultados relevantes."}

    docs = results["documents"][0]
    metadatas = results["metadatas"][0] if results.get("metadatas") else []

    # Analizar con Gemini
    context = "\n\n".join(f"[Expediente {m.get('case_id', '?')}]: {d[:1000]}" for d, m in zip(docs, metadatas))
    prompt = f"""Basándote en estos fragmentos de expedientes judiciales, respondé la consulta del usuario.

Consulta: {query}

Fragmentos:
{context}

Respondé de forma concisa y directa, citando de qué expediente sale cada información."""

    response = _client.models.generate_content(model="gemini-2.5-flash", contents=prompt)

    return {
        "results": [
            {"content": d[:500], "metadata": m}
            for d, m in zip(docs, metadatas)
        ],
        "analysis": response.text,
    }


def suggest_hallazgos(db: Session, case_id: int) -> list[dict]:
    """Sugiere hallazgos del estudio que aplican a un expediente dado."""
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        return []

    # Buscar por similitud semántica
    summary = case.summary or ""
    if case.sections:
        summary = case.sections[0].content[:2000] if case.sections[0].content else summary

    results = search_similar(summary, n_results=3)

    # Buscar por tipo de caso y jurisdicción
    from models.db import Hallazgo
    hallazgos = db.query(Hallazgo).filter(
        Hallazgo.is_reusable == True,
        Hallazgo.area_legal == case.case_type,
    ).all()

    return [
        {
            "id": h.id,
            "title": h.title,
            "description": h.description,
            "hallazgo_type": h.hallazgo_type,
            "area_legal": h.area_legal,
        }
        for h in hallazgos
    ]


def _parse_patterns(text: str) -> list[dict]:
    """Parsea la respuesta del LLM intentando extraer JSON."""
    # Buscar array JSON en la respuesta
    import re
    json_match = re.search(r"\[.*\]", text, re.DOTALL)
    if json_match:
        try:
            return json.loads(json_match.group())
        except json.JSONDecodeError:
            pass

    # Fallback: crear un patrón genérico
    return [{
        "type": "patron",
        "title": "Análisis generado",
        "description": text[:500],
        "priority": "media",
        "action": "Revisar análisis completo",
    }]
