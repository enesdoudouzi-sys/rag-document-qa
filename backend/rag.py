"""RAG-Engine: Dokument-Chunking, Embedding via Gemini, Suche via ChromaDB."""
from __future__ import annotations

import io
import os
import re
import uuid

import PyPDF2
import chromadb
from google import genai
from google.genai import types

CHUNK_SIZE = 800
CHUNK_OVERLAP = 100
EMBED_MODEL = "text-embedding-004"
GEN_MODEL = "models/gemini-3.5-flash"

_client: chromadb.Client | None = None
_collections: dict[str, chromadb.Collection] = {}


def _workspace_collection_name(workspace_id: str) -> str:
    if not re.fullmatch(r"[0-9a-fA-F-]{36}", workspace_id):
        raise ValueError("Ungültige Workspace-ID.")
    try:
        normalized = uuid.UUID(workspace_id).hex
    except ValueError as exc:
        raise ValueError("Ungültige Workspace-ID.") from exc
    return f"dokumente_{normalized}"


def _chroma(workspace_id: str):
    global _client
    if _client is None:
        _client = chromadb.Client()
    name = _workspace_collection_name(workspace_id)
    if name not in _collections:
        _collections[name] = _client.get_or_create_collection(name)
    return _collections[name]


def _genai() -> genai.Client:
    return genai.Client(api_key=os.environ["GOOGLE_API_KEY"])


def _chunk_text(text: str) -> list[str]:
    chunks, start = [], 0
    while start < len(text):
        end = start + CHUNK_SIZE
        chunks.append(text[start:end].strip())
        start += CHUNK_SIZE - CHUNK_OVERLAP
    return [c for c in chunks if len(c) > 50]


def _embed(texts: list[str]) -> list[list[float]]:
    client = _genai()
    result = client.models.embed_content(
        model=EMBED_MODEL,
        contents=texts,
        config=types.EmbedContentConfig(task_type="RETRIEVAL_DOCUMENT"),
    )
    return [e.values for e in result.embeddings]


def dokument_laden(inhalt: bytes, dateiname: str, workspace_id: str) -> int:
    if dateiname.lower().endswith(".pdf"):
        try:
            reader = PyPDF2.PdfReader(io.BytesIO(inhalt))
            text = "\n".join(page.extract_text() or "" for page in reader.pages)
        except (PyPDF2.errors.PdfReadError, OSError) as exc:
            raise ValueError("Das PDF ist ungültig oder kann nicht gelesen werden.") from exc
    else:
        text = inhalt.decode("utf-8", errors="ignore")

    chunks = _chunk_text(text)
    if not chunks:
        raise ValueError("Das Dokument enthält keinen lesbaren Text.")
    embeddings = _embed(chunks)
    col = _chroma(workspace_id)

    ids = [str(uuid.uuid4()) for _ in chunks]
    col.add(
        ids=ids,
        embeddings=embeddings,
        documents=chunks,
        metadatas=[{"quelle": dateiname, "chunk": i} for i in range(len(chunks))],
    )
    return len(chunks)


def fragen(frage: str, workspace_id: str, top_k: int = 4) -> dict:
    client = _genai()
    col = _chroma(workspace_id)

    if col.count() == 0:
        return {"antwort": "Bitte zuerst ein Dokument hochladen.", "quellen": []}

    q_embed = client.models.embed_content(
        model=EMBED_MODEL,
        contents=[frage],
        config=types.EmbedContentConfig(task_type="RETRIEVAL_QUERY"),
    ).embeddings[0].values

    ergebnis = col.query(query_embeddings=[q_embed], n_results=min(top_k, col.count()))
    kontext_chunks = ergebnis["documents"][0]
    quellen = [m["quelle"] for m in ergebnis["metadatas"][0]]

    kontext = "\n\n---\n\n".join(kontext_chunks)
    prompt = (
        f"Beantworte die Frage ausschließlich auf Basis des folgenden Kontexts.\n"
        f"Wenn die Antwort nicht im Kontext steht, sage das ehrlich.\n\n"
        f"Kontext:\n{kontext}\n\n"
        f"Frage: {frage}"
    )

    antwort = client.models.generate_content(
        model=GEN_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(temperature=0.1),
    )
    return {"antwort": antwort.text, "quellen": list(dict.fromkeys(quellen))}


def kollektion_leeren(workspace_id: str) -> None:
    name = _workspace_collection_name(workspace_id)
    if _client is not None and name in _collections:
        _client.delete_collection(name)
        _collections.pop(name, None)
