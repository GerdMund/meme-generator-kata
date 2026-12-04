# F3 Lange Captions

Setzt [Issue #3](https://github.com/BoP-haeger/meme-generator-kata/issues/3) um. Ablauf nach `AGENTS.md`. Szenarien, Plan, Annahmen und Protokoll stehen in [`docs/tickets/F3.md`](docs/tickets/F3.md), Gate 1 wurde am 04.12. um 15:47 freigegeben.

## Was sich ändert

- `fitting.py`: `fit_caption` bricht Top text und Bottom text unabhängig voneinander an Wortgrenzen auf 90 % der Breite um und verkleinert die Schrift, bis der Block höchstens 1/4 der Bildhöhe hoch ist. Gestartet wird bei 1/10 der Höhe, Untergrenze ist max(14 px, 1/30 der Höhe). Passt der Text auch dann nicht, wirft die Funktion `CaptionTooLong`.
- `rendering.py`: setzt die Zeilen zentriert, den Top-Block ab dem oberen Rand und den Bottom-Block ab dem unteren.
- `app.py`: Ein zu langer Text führt zu 422 `{"error": "caption_too_long", "message": "Top text is too long …"}`. Die Seite zeigt diese Meldung über die vorhandene Fehleranzeige.
- `README.md`: Abschnitt „Was der Dienst kann“ aktualisiert.
- Kein Refactoring außerhalb des Tickets.

## Kriterium → Szenario → Test → Nachweis

| Akzeptanzkriterium / Prüffall | Szenario | Test | Nachweis |
| --- | --- | --- | --- |
| Start bei 1/10 der Höhe | S1 | `test_fitting::test_s1_…` | `F3/s1-kurz-hilfslinien.png` |
| Umbruch an Wortgrenzen bei 90 % | S2, S6 | `test_fitting::test_s2_…`, `test_fitting_random` | alle Bilder (rote Linien) |
| Schrift wird kleiner, solange Block > 1/4 | S3, S9 | `test_fitting::test_s3_…`, `test_rendering::test_s9_…` | `F3/s9-…` |
| Untergrenze 1/30, min. 14 px, sonst 422 + Meldung | S4, S5, S11 | `test_fitting::test_s4/s5`, `test_app::test_s5_s8_…`, `e2e::test_s11_…` | `F3/seite-s11-zu-lang-422.png` |
| Nie abschneiden, auch kein überlanges Wort | S6, S7, S8 | `test_fitting::test_s7/s8`, `test_fitting_random` (Logik + Pixel) | `F3/s7-…`, Zufallsbilder |
| Top/Bottom unabhängig | S10 | `test_fitting::test_s10_…`, `test_rendering::test_s10_…` | `F3/s10-…` |
| Prüffall 150 Zeichen auf 400 × 400 | S9 | `test_fitting`, `test_rendering`, `test_app`, `e2e::test_s9_…` | `F3/s9-150-zeichen-400x400-hilfslinien.png`, `F3/seite-s9-…` |
| Prüffall Wort mit 60 Zeichen | S7, S8 | `test_fitting::test_s7/s8`, `test_app::test_s5_s8_…` | 400 × 400 → 422; 1200 × 800 → `F3/s7-…` |
| Bisheriges Verhalten | S12 | bestehende Tests unverändert grün | |

Übersicht aller Bilder: [`docs/tickets/F3/README.md`](docs/tickets/F3/README.md) (rote Linien: 90 % Breite, je Block ein Band von 1/4 Höhe).

## Definition of Done

`uv run pytest` 26 grün · `uv run pytest e2e` 5 grün · `ruff check` · `ruff format --check` · `pyright` (strict) ohne Befund.
Zufallsprüfung: Bei jedem Testlauf kommt ein neuer Seed zum Einsatz, die Nachweisbilder nutzen den Seed 951768.

## Befund Prüf-Agent

Drei Runden, jeweils frischer Agent ohne Kontext des Implementierers. Er hat die Definition of Done selbst ausgeführt und Fehler absichtlich in eine Kopie eingebaut (Mutationen).

| Runde | Befund | Folge |
| --- | --- | --- |
| 1 | **Lücke:** Die Render-Tests prüften nur Obergrenzen. 5 eingebaute Fehler blieben grün: Zeilen fehlen, Zeilen gekürzt, Zeilen übereinander, Top und Bottom gemeinsam eingepasst, Bottom aus dem Bild geschoben. | Die Tests vergleichen jetzt die gezeichnete Tinte mit dem berechneten Block. Alle 5 Fehler sind rot. |
| 2 | **Lücke:** 15 von 17 Fehlern rot. Ein fehlendes Wort in einer Zeile, die nicht die breiteste ist, fing nur der Zufallstest, und das nicht zuverlässig. | Der feste Test prüft jetzt jede Zeile einzeln. |
| 3 | **Abnahmereif.** DoD grün, alle 6 neuen Fehler rot, kein Test abgeschwächt. | Bleibender Zweifel, für die Kriterien nicht kritisch: Ersetzter Text mit gleicher Breite fällt nicht auf. Läuft die Verkleinerung in größeren Schritten, merkt `test_s3` das nicht. |

## Abweichungen vom Prozess (siehe Protokoll in F3.md)

- Die Tests sind direkt nach dem Code entstanden, nicht davor. Als Ausgleich ist belegt, dass die neuen Verhaltenstests gegen den alten Stand rot sind.
- Statt eines Videos gibt es Seiten-Screenshots, weil das Video in der Agent-Umgebung technisch nicht möglich war. Lokal lässt es sich aufnehmen mit `uv run pytest e2e --video on --output videos --slowmo 500`.

## Risiken

- „Etwa“ ist exakt umgesetzt. Ein einzelnes Wort wird nie getrennt, ein zu langes Wort ergibt deshalb 422 statt eines Umbruchs (Annahme aus Gate 1).
- **Laufzeit:** Die Schleife probiert die Schriftgrößen einzeln durch. Gemessen: 1600 × 1600 px mit 40 Wörtern ≈ 0,8 s pro Text, 400 × 400 px ≈ 0,2 s. Für die Agentur reicht das. Bei Last (F8/F9) wäre eine Binärsuche über die Schriftgröße der nächste Schritt.
- Die Fehlermeldung ist englisch und schlicht. Feinschliff gehört zu F1/F5.
