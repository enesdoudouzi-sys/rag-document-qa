# RAG-Demo: Beschädigte Sendung

Diese Demo nutzt eine vollständig fiktive Arbeitsanweisung. Sie prüft, ob die RAG-App belegte Antworten mit Quelle liefert und bei einer nicht dokumentierten Frist keine Zahl erfindet.

## Lokal starten

Im ersten Terminal aus dem Repository-Root:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export GOOGLE_API_KEY="dein-api-key"
uvicorn main:app --reload
```

Im zweiten Terminal aus dem Repository-Root:

```bash
curl -X POST http://localhost:8000/dokument \\
  -F "datei=@examples/logistics-sop/damaged-shipment-sop.md"
```

Dann eine Frage senden:

```bash
curl -X POST http://localhost:8000/fragen \\
  -H "Content-Type: application/json" \\
  -d '{"frage":"Was soll mit beschädigter Ware passieren, bevor sie geprüft wurde?"}'
```

Vergleiche Antwort und Quellen mit [questions.json](questions.json). Wiederhole es mit der Frage nach der Reklamationsfrist: Das Beispieldokument nennt keine Frist, daher sollte die App das ausdrücklich sagen.

## Grenzen

Die Beispieldaten sind erfunden. Der aktuelle Backend-Prozess verwendet eine gemeinsame, flüchtige Chroma-Kollektion ohne Anmeldung oder Trennung nach Nutzer:innen. Jeder Zugriff auf dieselbe API kann Dokumente abfragen oder die Kollektion leeren. Nach einem Neustart ist der Speicher nicht dauerhaft.

Außerdem gehen Dokumenttext und Fragen für Embeddings und Antwortgenerierung an die konfigurierte Google Gemini API. Verwende deshalb nur diese fiktiven Inhalte, solange Zugriffssteuerung, Mandantentrennung, Aufbewahrung und Datenverarbeitung nicht für einen konkreten Einsatz eingerichtet und geprüft wurden. Die Quellenangabe macht eine Antwort nachvollziehbar, garantiert aber nicht, dass sie korrekt ist.