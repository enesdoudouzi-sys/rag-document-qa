# RAG Document Q&A

PDF oder Text hochladen und mit KI Fragen stellen — Antworten mit Quellenangabe.

**Live API (Google Cloud Run):** https://rag-document-qa-api-318293260539.europe-west3.run.app

## Stack

- **Backend**: Python · FastAPI · ChromaDB · Gemini Embeddings (`text-embedding-004`) · Gemini Flash
- **Frontend**: React · TypeScript · Tailwind CSS · Vite
- **Deployment**: Google Cloud Run for the documented live API; a Render Blueprint is also included for an alternate deployment.

## Features

- PDF, TXT und Markdown Upload
- Automatisches Chunking und Embedding
- Semantische Suche via ChromaDB
- Antwort mit Quellenangabe (welches Dokument, welcher Abschnitt)
- ChromaDB läuft im Backend-Prozess; keine externe Vektordatenbank nötig
- Dokumenttext und Fragen werden für Embeddings und Antwortgenerierung an Google Gemini gesendet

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

## Pilotangebot

Ein erster bezahlter Schritt kann ein Discovery-Termin mit fiktiven Beispieldaten sein. Das [Pilotangebot für eine Quellen-Suche in Arbeitsanweisungen](docs/pilotangebot-wissenssuche.md) beschreibt den begrenzten Umfang.

## Tests

```bash
pip install pytest httpx
pytest tests/ -v
```
