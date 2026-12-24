# moocp-plugins

Marketplace für die Plugins der Desktop-App moocp: `moocp-plugins.json`, veröffentlicht als Release.

## Maßgeblich (Repository `Moodle-in-Niedersachsene-V/moocp`)

- `docs/adr/0046-plugin-marketplace.md`, dazu `0035` und `0042`
- `docs/plugins/schnittstelle-v2.md`
- `GLOSSARY.md`

Aufnahmeregeln und Format: [README](README.md). Format ändern heißt Schema, README, Prüfskript und Tests zusammen ändern; bricht es moocp, steigt `format`.

## Pull Request prüfen

Zuerst [docs/pruefung.md](docs/pruefung.md) lesen. Gibt es `CLAUDE.local.md` (privat, nicht eingecheckt), gilt sie zusätzlich.

## Regeln

- Öffentliches Repository: keine echten Schulen, Personen, Instanzadressen, lokalen Pfade. Beispiele mit erfundenen Daten.
- Nur von „Plugins, die mit personenbezogenen Daten arbeiten“ sprechen, ohne Anwendungsfälle zu nennen. Keine nicht öffentlichen Plugins nennen.
- Wörter: „Marketplace“ (nie Katalog oder Store), „Rückruf“ (nie Sperre).
- Ein Plugin heißt nirgends „geprüft“ oder „sicher“.
- Texte für Menschen auf Deutsch mit echten Umlauten, Code und Commits auf Englisch.
- Workflows: kleinste Rechte, fremde Actions auf Commit-SHA, nie Code aus einem Plugin oder fremden Pull Request mit Schreibrechten ausführen.
- Datenfelder heißen englisch, weil sie im Code abgebildet sind (`shortName`, `recalls`). Werte bleiben deutsch, wo sie Deutsches meinen (Schulformen); sie nicht übersetzen.
- Schlank bleiben.

Prüfen: siehe README, „Lokal prüfen“.
