import re
import ollama
import chromadb

from config import settings

_client = chromadb.PersistentClient(path=settings.chroma_dir)
expedientes_col = _client.get_or_create_collection("expedientes")
hallazgos_col = _client.get_or_create_collection("hallazgos")

# embeddinggemma:300m tiene 2048 tokens de contexto (~4 chars/token).
# 1400 chars es un límite conservador que deja margen para tokens especiales.
MAX_EMBED_CHARS = 1400


def _split_movement(text: str, max_chars: int = MAX_EMBED_CHARS) -> list[str]:
    """
    Divide un movimiento largo en sub-chunks respetando párrafos.
    Cada sub-chunk conserva contexto del movimiento (no corta oraciones a la mitad
    salvo que un párrafo solo ya supere el límite).
    """
    if len(text) <= max_chars:
        return [text]

    sub_chunks: list[str] = []
    current = ""

    # Dividir por párrafos (doble salto de línea)
    paragraphs = re.split(r"\n{2,}", text)

    for para in paragraphs:
        para = para.strip()
        if not para:
            continue

        # Párrafo que por sí solo supera el límite → dividir por oraciones
        if len(para) > max_chars:
            sentences = re.split(r"(?<=[.;])\s+", para)
            for sent in sentences:
                sent = sent.strip()
                if not sent:
                    continue
                if len(current) + len(sent) + 1 > max_chars:
                    if current:
                        sub_chunks.append(current.strip())
                    # Oración sola más larga que el límite → corte duro
                    if len(sent) > max_chars:
                        for i in range(0, len(sent), max_chars):
                            sub_chunks.append(sent[i : i + max_chars])
                        current = ""
                    else:
                        current = sent
                else:
                    current = (current + " " + sent).strip() if current else sent
        else:
            if len(current) + len(para) + 2 > max_chars:
                if current:
                    sub_chunks.append(current.strip())
                current = para
            else:
                current = (current + "\n\n" + para).strip() if current else para

    if current:
        sub_chunks.append(current.strip())

    return [c for c in sub_chunks if c]


def embed_text(text: str) -> list[float]:
    safe = text[:MAX_EMBED_CHARS] if len(text) > MAX_EMBED_CHARS else text
    response = ollama.embeddings(model=settings.embedding_model, prompt=safe)
    return response["embedding"]


def store_chunks(case_id: int, chunks: list[dict]):
    """
    Almacena chunks en ChromaDB.
    Cada chunk puede tener múltiples 'pages' (movimientos del concateneitor).
    Los movimientos que superen MAX_EMBED_CHARS se dividen en sub-chunks,
    conservando la metadata del movimiento padre.
    """
    all_ids: list[str] = []
    all_embeddings: list[list[float]] = []
    all_documents: list[str] = []
    all_metadatas: list[dict] = []

    embed_idx = 0
    for chunk in chunks:
        content = chunk.get("content", "")
        section_type = chunk.get("section_type", "")
        # metadata extra que el ingestion puede pasar (source_hash, page, etc.)
        extra_meta = {k: v for k, v in chunk.items() if k not in ("content", "section_type")}

        sub_texts = _split_movement(content)
        total_subs = len(sub_texts)

        for sub_i, sub_text in enumerate(sub_texts):
            embedding = embed_text(sub_text)
            all_ids.append(f"case_{case_id}_chunk_{embed_idx}")
            all_embeddings.append(embedding)
            all_documents.append(sub_text)
            meta = {
                "case_id": case_id,
                "section_type": section_type,
                "chunk_index": embed_idx,
            }
            if total_subs > 1:
                meta["sub_chunk"] = sub_i
                meta["sub_total"] = total_subs
            meta.update(extra_meta)
            all_metadatas.append(meta)
            embed_idx += 1

    if all_ids:
        expedientes_col.upsert(
            ids=all_ids,
            embeddings=all_embeddings,
            documents=all_documents,
            metadatas=all_metadatas,
        )


def store_hallazgo(hallazgo_id: int, title: str, description: str, tags: list[str]):
    text = f"{title}. {description}. Tags: {', '.join(tags)}"
    embedding = embed_text(text)
    hallazgos_col.upsert(
        ids=[f"hallazgo_{hallazgo_id}"],
        embeddings=[embedding],
        documents=[description[:MAX_EMBED_CHARS]],
        metadatas=[{"hallazgo_id": hallazgo_id, "title": title}],
    )


def delete_hallazgo(hallazgo_id: int):
    try:
        hallazgos_col.delete(ids=[f"hallazgo_{hallazgo_id}"])
    except Exception:
        pass


def search_similar(query: str, n_results: int = 10, case_ids: list[int] | None = None):
    q_embedding = embed_text(query)
    where = {"case_id": {"$in": case_ids}} if case_ids else None
    return expedientes_col.query(
        query_embeddings=[q_embedding], n_results=n_results, where=where
    )


def search_hallazgos(query: str, n_results: int = 5):
    q_embedding = embed_text(query)
    return hallazgos_col.query(query_embeddings=[q_embedding], n_results=n_results)
