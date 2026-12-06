from uuid import UUID

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from rag import dokument_laden, fragen, kollektion_leeren

MAX_UPLOAD_BYTES = 10 * 1024 * 1024
ALLOWED_SUFFIXES = {".pdf", ".txt", ".md"}

app = FastAPI(title="RAG Document Q&A")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174",
                   "https://rag-document-qa-ui.onrender.com"],
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["Content-Type"],
)


class FrageRequest(BaseModel):
    frage: str = Field(min_length=1, max_length=2000)
    session_id: UUID


class SessionRequest(BaseModel):
    session_id: UUID


@app.get("/")
def root():
    return {"service": "RAG Document Q&A", "status": "ok", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/dokument")
async def dokument_hochladen(datei: UploadFile = File(...)):
    filename = (datei.filename or "").replace("\\", "/").rsplit("/", 1)[-1]
    suffix = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if suffix not in ALLOWED_SUFFIXES:
        raise HTTPException(400, "Nur PDF, TXT oder MD erlaubt.")

    inhalt = await datei.read(MAX_UPLOAD_BYTES + 1)
    if len(inhalt) > MAX_UPLOAD_BYTES:
        raise HTTPException(413, "Datei zu groß (max. 10 MB).")
    if not inhalt:
        raise HTTPException(400, "Die Datei ist leer.")

    import uuid
    session_id = uuid.uuid4()
    try:
        anzahl = dokument_laden(inhalt, filename, str(session_id))
    except Exception:
        raise HTTPException(422, "Dokument konnte nicht verarbeitet werden.") from None
    if anzahl == 0:
        kollektion_leeren(str(session_id))
        raise HTTPException(422, "Im Dokument wurde kein verwertbarer Text gefunden.")

    return {"session_id": str(session_id), "dateiname": filename, "chunks": anzahl}


@app.post("/fragen")
def frage_stellen(body: FrageRequest):
    try:
        return fragen(body.frage.strip(), str(body.session_id))
    except ValueError:
        raise HTTPException(404, "Dokumentensitzung nicht gefunden.") from None
    except Exception:
        raise HTTPException(503, "Die Dokumentenanalyse ist derzeit nicht verfügbar.") from None


@app.delete("/dokumente")
def dokumente_loeschen(body: SessionRequest):
    try:
        kollektion_leeren(str(body.session_id))
    except ValueError:
        raise HTTPException(404, "Dokumentensitzung nicht gefunden.") from None
    return {"status": "geleert"}
