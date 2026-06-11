# reformulate

Markiere Text in **irgendeinem** Programm, löse einen Kurzbefehl aus, und der
markierte Text wird durch eine sanft verbesserte Fassung ersetzt — Grammatik
und Rechtschreibung korrigiert, Verständlichkeit und Lesefluss verbessert, aber
Sprache, Bedeutung, Länge und dein Ton bleiben erhalten.

Das Skript arbeitet ausschließlich über die **Zwischenablage** und hat keine
externen Python-Abhängigkeiten (nur Standardbibliothek). Es läuft auf **macOS**
und **Windows**.

## Ablauf

1. Text markieren und kopieren — `Cmd+C` (macOS) / `Ctrl+C` (Windows)
2. Kurzbefehl auslösen (siehe Einrichtung) → Skript ersetzt den
   Zwischenablage-Inhalt durch die verbesserte Fassung
3. Einfügen — `Cmd+V` (macOS) / `Ctrl+V` (Windows)

Bei leerer Zwischenablage oder einem Fehler bleibt die Zwischenablage
unverändert; ein anschließendes Einfügen setzt dann einfach das Original wieder
ein. Rückfallnetz ist zusätzlich `Cmd+Z` / `Ctrl+Z` nach dem Einfügen.

## OpenAI-Schlüssel

Das Skript liest den Schlüssel in dieser Reihenfolge:

1. Umgebungsvariable `OPENAI_API_KEY`
2. Datei `.env` neben dem Skript
3. Datei `.env` im Home-Verzeichnis

Einfachste Variante: eine Datei `.env` neben `reformulate.py` anlegen mit

```
OPENAI_API_KEY=sk-...
```

Die `.env` ist per `.gitignore` ausgeschlossen und landet nie im Repo.
Schlüssel erstellen unter <https://platform.openai.com/account/api-keys>.

## Modell

In `reformulate.py` oben:

```python
MODEL = "gpt-4.1-mini"
```

Eine Zeile ändern, um auf ein stärkeres Modell hochzustufen.

## Einrichtung macOS (Kurzbefehle)

1. Python 3 installiert? `python3 --version`
2. App **Kurzbefehle** öffnen, neuen Kurzbefehl anlegen
3. Aktion **Shell-Skript ausführen** hinzufügen, Shell `zsh`, Inhalt:
   ```
   python3 /PFAD/zu/reformulate/reformulate.py
   ```
4. Im Kurzbefehl ein Tastaturkürzel vergeben, z. B. `⌃⌥F`

## Einrichtung Windows (AutoHotkey)

1. **Python** installieren und im PATH (beim Installer „Add to PATH" anhaken)
2. **AutoHotkey v2** installieren
3. `reformulate.ahk` neben `reformulate.py` legen und starten
   (Doppelklick; für dauerhaft: Verknüpfung in den Autostart-Ordner)
4. Tastenkürzel ist `Ctrl+Alt+F` (im `.ahk` änderbar)
