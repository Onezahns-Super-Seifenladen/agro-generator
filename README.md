# Agro Generator (OpenAI + cache + path generation)

Kurzbeschreibung (Deutsch):
Dieses Projekt bietet eine Weboberfläche (/) für freie Prompts und zusätzlich eine path-basierte Generierung:

- HTTP GET /<dein/pfad/hier> — der Pfad wird als Prompt an die OpenAI API geschickt (temperature=0) und das Ergebnis wird lokal gecached.

Wichtig:

- Alle Texte im Code sind auf Englisch.
- API-Anfragen: temperature = 0 (fest).
- Antworten werden in einer lokalen sqlite-Datenbank (`cache.db`) gespeichert.

Voraussetzungen:

- Python 3.8+
- OpenAI API Key
