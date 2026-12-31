import logging
import uuid

from fastapi import FastAPI, HTTPException, UploadFile, File, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from rag import dokument_laden, fragen, kollektion_leeren

logger = logging.getLogger(__name__)
app = FastAPI(title="RAG Document Q&A")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174",
                   "https://rag-document-qa-ui.onrender.com"],
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["Content-Type", "X-Workspace-ID"],
)


class FrageRequest(BaseModel):
    frage: str = Field(..., min_length=1, max_length=2000)


def _workspace_id(value: str | None, *, create: bool = False) -> str:
    if value is None:
        if create:
            return str(uuid.uuid4())
        raise HTTPException(401, "Workspace-ID fehlt.")
    try:
        return str(uuid.UUID(value))
    except ValueError:
        raise HTTPException(400, "Ungültige Workspace-ID.") from None


@app.get("/")
def root():
    return {"service": "RAG Document Q&A", "status": "ok", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/dokument")
async def dokument_hochladen(
    datei: UploadFile = File(...),
    x_workspace_id: str | None = Header(default=None, alias="X-Workspace-ID"),
):
    workspace_id = _workspace_id(x_workspace_id, create=True)
    dateiname = datei.filename or ""
    erlaubt = {".pdf", ".txt", ".md"}
    suffix = "." + dateiname.rsplit(".", 1)[-1].lower()
    if suffix not in erlaubt:
        raise HTTPException(400, f"Nur {', '.join(sorted(erlaubt))} erlaubt.")

    inhalt = await datei.read(10 * 1024 * 1024 + 1)
    if len(inhalt) > 10 * 1024 * 1024:
        raise HTTPException(400, "Datei zu groß (max. 10 MB).")

    try:
        anzahl = await run_in_threadpool(dokument_laden, inhalt, dateiname, workspace_id)
    except ValueError:
        raise HTTPException(400, "Das Dokument enthält keinen lesbaren Text.") from None
    except Exception as exc:
        logger.exception("Document processing failed")
        raise HTTPException(502, "Dokument konnte nicht verarbeitet werden.") from exc

    return {"dateiname": dateiname, "chunks": anzahl, "workspace_id": workspace_id}


@app.post("/fragen")
def frage_stellen(
    body: FrageRequest,
    x_workspace_id: str | None = Header(default=None, alias="X-Workspace-ID"),
):
    frage = body.frage.strip()
    if not frage:
        raise HTTPException(400, "Frage darf nicht leer sein.")

    workspace_id = _workspace_id(x_workspace_id)
    try:
        return fragen(frage, workspace_id)
    except Exception as exc:
        logger.exception("Question answering failed")
        raise HTTPException(502, "Die Frage konnte nicht verarbeitet werden.") from exc


@app.delete("/dokumente")
def dokumente_loeschen(
    x_workspace_id: str | None = Header(default=None, alias="X-Workspace-ID"),
):
    workspace_id = _workspace_id(x_workspace_id)
    kollektion_leeren(workspace_id)
    return {"status": "geleert"}
