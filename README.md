# RAG Document Q&A

PDF oder Text hochladen und mit KI Fragen stellen — Antworten mit Quellenangabe.

**Live API (Google Cloud Run):** https://rag-document-qa-api-318293260539.europe-west3.run.app

> **Datenschutz und Betrieb:** Dokumente werden an Googles Gemini API gesendet. Chunks liegen derzeit im Arbeitsspeicher der jeweiligen Backend-Instanz; sie gehen bei einem Neustart verloren und sind bei mehreren Instanzen nicht gemeinsam verfügbar. Verwende keine vertraulichen Dokumente für die öffentliche Demo.

## Stack

- **Backend**: Python · FastAPI · ChromaDB · Gemini Embeddings (`text-embedding-004`) · Gemini Flash
- **Workspace-Trennung**: Pro Browser-Sitzung wird ein zufälliger Workspace-Token genutzt; er isoliert die Chroma-Sammlung, ersetzt aber kein Benutzerkonto.
- **Frontend**: React · TypeScript · Tailwind CSS · Vite
- **Deployment**: Google Cloud Run for the documented live API; a Render Blueprint is also included for an alternate deployment.

## Features

- PDF, TXT und Markdown Upload
- Automatisches Chunking und Embedding
- Semantische Suche via ChromaDB
- Antwort mit Quellenangabe (welches Dokument, welcher Abschnitt)
- Vollständig lokal — keine externe Vektordatenbank nötig

## Lokale Entwicklung

```bash
# Backend
cd backend
pip install -r requirements.txt
export GOOGLE_API_KEY=dein-key
uvicorn main:app --reload

# Frontend
cd frontend
npm install
npm run dev
```

## Tests

```bash
pip install pytest httpx
pytest tests/ -v
```
