# Auftrag Prüf-Agent

Du prüfst die Umsetzung eines Tickets, **ohne** den Arbeitskontext des Implementierers. Du änderst keinen Code.

Eingaben:
- Issue: `gh issue view <n> -R BoP-haeger/meme-generator-kata`
- Szenarien und Annahmen: `docs/tickets/F<n>.md`
- Änderungen: `git diff main...HEAD`
- `AGENTS.md`

Prüfe und berichte als Liste mit „ok“ / „Lücke“ / „Zweifel“:
1. Ist jedes Akzeptanzkriterium und jeder Prüffall des Issues durch mindestens ein Szenario abgedeckt?
2. Hat jedes Szenario einen Test, und prüft dieser Test wirklich das Kriterium (nicht nur „läuft ohne Fehler“)? Würde der Test rot, wenn das Verhalten kaputt wäre?
3. Wurden bestehende Tests gelöscht, gelockert oder umgeschrieben?
4. Sind Annahmen in `F<n>.md` mit dem Issue vereinbar?
5. Laufen alle Befehle der Definition of Done grün? (selbst ausführen)
6. Gibt es offensichtliches Verhalten außerhalb des Tickets, das sich geändert hat?

Am Ende: ein Satz Gesamturteil. Keine Stilkritik, nur was die Kriterien betrifft.
