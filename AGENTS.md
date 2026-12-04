# Meme Generator

Web-App, die eine Caption (Top text, Bottom text) im Meme-Stil auf ein hochgeladenes Bild schreibt. Python 3.13, FastAPI, Pillow, verwaltet mit uv. Alle Befehle laufen in diesem Ordner. Offene Anforderungen F1–F10 stehen als [Issues](https://github.com/BoP-haeger/meme-generator-kata/issues) in `BoP-haeger/meme-generator-kata`, Issue-Nummer = F-Nummer. Lesen auch aus einem Fork: `gh issue view <n> -R BoP-haeger/meme-generator-kata`.

## Aufbau

| Pfad | Inhalt |
| ---- | ------ |
| `src/meme_generator/app.py` | FastAPI-App: `GET /` (Seite), `POST /memes`, `GET /health` |
| `src/meme_generator/index.html` | Die Seite: eine Datei mit HTML, CSS und JavaScript, ohne Build-Schritt |
| `src/meme_generator/rendering.py` | Zeichnet die Caption auf das Bild |
| `src/meme_generator/fitting.py` | Schriftgröße und Randbreite |
| `src/meme_generator/limits.py` | Grenzwerte; angewendet wird bisher nur `MULTIPART_SPOOL_BYTES` |
| `src/meme_generator/logs.py` | Logger, bisher unbenutzt |
| `assets/fonts/` | Font Anton und seine Lizenz |
| `tests/` | Unit-Tests, ohne Server und Browser |
| `e2e/` | Tests gegen einen echten Server, über HTTP und im Browser (pytest-playwright) |
| `e2e/fixtures/` | Testbilder |

## Aufsetzen

```sh
uv sync
uv run playwright install chromium
```

## Start

```sh
uv run python -m meme_generator
```

Läuft auf <http://127.0.0.1:8000>. Umgebungsvariablen: `MEME_PORT`, `MEME_HOST`, `MEME_DOCS_ENABLED=false` schaltet die Swagger UI unter `/docs` ab.

## Tests

| Befehl | Was |
| ------ | --- |
| `uv run pytest` | Unit-Tests in `tests/` |
| `uv run pytest e2e` | Startet den Server selbst auf einem freien Port, dann HTTP- und Browser-Tests (Chromium, headless) |
| `uv run pytest e2e --video on --output videos --slowmo 500` | Dasselbe, mit einem Video je Browser-Test in `videos/<test>/video.webm`; ohne `--slowmo` fehlt das Ergebnis oft im Video |
| `uv run pytest e2e --headed --slowmo 500` | Browser sichtbar und verlangsamt |
| `uv run ruff check .`, `uv run ruff format --check .`, `uv run pyright` | Lint, Formatierung, Typen (strict) |

- Jeder pytest-Lauf leert zuerst sein Ausgabeverzeichnis (`--output`, Standard `test-results/`), auch `uv run pytest`. Videos deshalb immer mit `--output videos` aufnehmen, sonst löscht der nächste Testlauf sie.
- Die Fixture `base_url` in `e2e/conftest.py` startet den Server. In Browser-Tests öffnet `page.goto("/")` deshalb diesen Server.
- Browser-Tests und Videos haben 800 × 1000 px (`VIEWPORT` in `e2e/conftest.py`): Formular und ein quadratisches Meme passen ohne Scrollen ins Bild.

## Arbeitsweise für Tickets (Agenten)

Gilt für jedes Ticket. Rollen: **Mensch** (Gerd), **Implementierer** (du), **Prüf-Agent** (frischer Agent ohne deinen Arbeitskontext, Auftrag in `docs/agents/pruef-agent.md`). Der Mensch hat zwei Gates und ist per Nachricht im Chat erreichbar.

### Ablauf

1. **Ticket lesen.** Issue (`gh issue view <n> -R BoP-haeger/meme-generator-kata` oder Browser) und diese Datei. Branch `feature/F<n>-<kurz>` von `main`.
2. **Szenarien schreiben** in `docs/tickets/F<n>.md` (Vorlage `docs/tickets/_vorlage.md`): je Akzeptanzkriterium und Prüffall mindestens ein Szenario mit ID, erwartetem Ergebnis, geplantem Test. Annahmen und Auslegungen ausdrücklich notieren.
   Dazu einen **kurzen Umsetzungsplan** (höchstens eine Bildschirmseite) im selben Dokument: welche Dateien sich ändern, Lösungsansatz, Änderungen an API/Oberfläche, Teststrategie, geplante Refactorings, Risiken, Aufwandsschätzung.
3. **Gate 1 (Mensch):** Szenarien und Umsetzungsplan vorlegen. Dabei die eigenen Beispieltexte zeigen und fragen, ob der Mensch eigene Testtexte ergänzen will. Erst nach Freigabe weiter.
4. **Umsetzen mit TDD:** je Szenario zuerst ein roter Test, dann Code. Logik als Unit-Test in `tests/`, Verhalten über HTTP und Seite als E2E-Test in `e2e/`. Testnamen oder Docstrings nennen die Szenario-ID.
5. **Definition of Done** (alles grün):
   - `uv run pytest`, `uv run pytest e2e`, `uv run ruff check .`, `uv run ruff format --check .`, `uv run pyright`
   - jedes Szenario hat einen grünen Test (Spalte „Test“ in `F<n>.md` ausgefüllt)
   - Zufallsprüfung: zusätzlich zu den festen Prüffällen und den Texten des Menschen werden zufällige Texte erzeugt (Seed wird ausgegeben und in `F<n>.md` notiert), gerendert und gegen die Akzeptanzkriterien geprüft. Kein Herauspicken von Texten, von denen man weiß, dass sie grün sind.
6. **Prüf-Agent** starten (frischer Kontext, nur Issue, `F<n>.md`, Branch-Diff). Findet er Lücken: fixen, zurück zu 5, Prüf-Agent erneut. Sein letzter Befund kommt in den PR.
7. **Nachweise und Übergabe:** Bilder der Prüffälle, Bilder der Zufalls- und Nutzertexte, E2E-Video nach `docs/tickets/F<n>/`. Commit. PR-Text nach `docs/tickets/F<n>-pr.md`: Tabelle Kriterium → Szenario → Test → Nachweis, Annahmen, Befund Prüf-Agent, Risiken.
8. **Push und PR macht der Mensch** (`push.ps1`, PR-Text aus `F<n>-pr.md`). Der Agent pusht nie selbst.
9. **Gate 2 (Mensch):** Review im PR. Kommentare arbeitet der Agent einzeln ab, beantwortet jeden, zieht Szenarien und Tests mit und geht zurück zu 4.

### Regeln

- **Spielraum:** Code und Tests fürs Ticket frei. Aufräumen/Refactoring erlaubt, aber nur verhaltensneutral, in **eigenen Commits** (`refactor: …`) und im PR erwähnt. Neue Abhängigkeiten nur nach Rückfrage.
- **Anhalten und fragen**, statt weiterzumachen, wenn
  - dieselbe Prüfung nach 3 Anläufen rot bleibt,
  - ein Akzeptanzkriterium nur über eine neue Annahme erfüllbar ist, die nicht in Gate 1 freigegeben wurde,
  - die Umsetzung wesentlich vom freigegebenen Plan abweichen müsste (andere Dateien/Schnittstellen, anderer Ansatz),
  - ein bestehender Test gelöscht, gelockert oder umgeschrieben werden müsste.
  Befund vorher in `F<n>.md` unter „Offene Punkte“ schreiben.
- **Prozess-Protokoll:** Jede Abweichung vom Ablauf (Reparatur des Prozesses) mit Grund in `F<n>.md` unter „Protokoll“ notieren.
- **Gedächtnis:** `docs/tickets/F<n>.md` hält Status, Szenarien, Annahmen, offene Punkte. Ein neuer Agent ohne Vorwissen muss damit weitermachen können. Nach jedem Schritt aktualisieren.
- **Commits:** klein, Nachricht sagt was und welches Szenario. Zeilenenden wie im Repo (Windows-Checkout: `git -c core.autocrlf=true`).

Hinweis Umgebung: Ist das zur Playwright-Version passende Chromium nicht installierbar, läuft E2E auch mit installiertem Chrome: `uv run pytest e2e --browser-channel chrome`.
