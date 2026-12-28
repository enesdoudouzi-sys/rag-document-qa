# RAG Document Q&A

**Fragen an PDF-, Text- und Markdown-Dokumente stellen und Antworten mit Dateiquelle erhalten.**

> **Demo-Hinweis:** Die aktuelle API hat keine Anmeldung oder Nutzertrennung. Anfragen im selben Backend-Prozess verwenden dieselbe Chroma-Kollektion. Dokumenttext und Fragen werden an Google Gemini übermittelt. Nur mit den fiktiven Beispieldaten unten verwenden.

## Was der Prototyp kann

- PDF, TXT und Markdown bis 10 MB annehmen.
- Text in überlappende Abschnitte zerlegen und mit Gemini einbetten.
- relevante Textabschnitte über ChromaDB suchen und für eine Antwort an Gemini senden.
- den Namen der Quelldatei mit der Antwort zurückgeben.

Die Quellenangabe nennt aktuell die Datei, nicht die genaue Seiten- oder Abschnittsnummer. Antworten können falsch oder unvollständig sein; Nutzer müssen sie mit dem Dokument abgleichen.

## Demo: Logistik-Arbeitsanweisung

Die [lokale Demo](examples/logistics-sop/) nutzt eine fiktive Anweisung zur beschädigten Sendung. Sie enthält belegbare Fragen und eine Frage zu einer Frist, die im Dokument nicht genannt wird. Die Demo soll auch zeigen, ob das Modell eine fehlende Angabe offen benennt.

## Daten und Betriebsgrenzen

- ChromaDB läuft im Prozessspeicher; Inhalte sind nach einem Neustart nicht dauerhaft vorhanden.
- Es gibt keine Anmeldung und keine Trennung nach Nutzer oder Firma.
- Das Backend kann Dokumente nicht gezielt pro Nutzer löschen, weil keine Nutzerbereiche existieren.
- Für Embeddings und Antwortgenerierung werden Dokumenttext und Fragen an Google Gemini gesendet.
- Den öffentlichen Live-Dienst nicht mit vertraulichen oder echten Betriebsdokumenten verwenden.

Vor einem echten Kundendokumenten-Pilot müssen Zugriffsschutz, getrennte Datenräume, Löschung und Datenverarbeitung für den konkreten Einsatz eingerichtet und geprüft werden.

## Lokal starten

Voraussetzungen: Python 3.11+ und ein Google Gemini API-Key.

```bash
git clone https://github.com/enesdoudouzi-sys/rag-document-qa.git
cd rag-document-qa/backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export GOOGLE_API_KEY="dein-api-key"
uvicorn main:app --reload
```

Die API ist unter `http://localhost:8000` erreichbar; Swagger unter `http://localhost:8000/docs`.

## API

| Methode | Route | Funktion |
|---|---|---|
| `GET` | `/health` | Status prüfen |
| `POST` | `/dokument` | Datei hochladen und indexieren |
| `POST` | `/fragen` | Frage an die geladenen Dokumente stellen |
| `DELETE` | `/dokumente` | Gemeinsame Kollektion im laufenden Prozess leeren |

## Einstiegsangebot

Der erste Discovery-Termin kostet als Testangebot **199 € Festpreis**: 90 Minuten, ein Arbeitsablauf, bis zu zehn Fragen und eine Demo mit fiktiver Arbeitsanweisung. Das [Pilotangebot](docs/pilotangebot-wissenssuche.md) beschreibt Ergebnis und Grenzen.

## Technik

Python · FastAPI · ChromaDB · Google Gemini · React · TypeScript · Vite