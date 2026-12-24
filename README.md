# moocp-plugins

Der Marketplace für [moocp](https://github.com/Moodle-in-Niedersachsene-V/moocp): die Liste der Plugins, die moocp zum Installieren anbietet. Sie steht in [`moocp-plugins.json`](moocp-plugins.json) und wird als Release veröffentlicht. Der Marketplace in moocp ist noch nicht gebaut.

## Ein Plugin anbieten

1. Die Aufnahmeregeln unten erfüllen.
2. In diesem Repository einen Pull Request stellen, der `moocp-plugins.json` um einen Eintrag mit der Adresse deines Repositorys ergänzt.

Ein Beispiel mit erfundenen Daten:

```json
{
  "format": 1,
  "plugins": [
    {
      "shortName": "beispiel",
      "repository": "beispiel-org/moocp-beispiel",
      "audiences": ["Sek I", "BBS"]
    }
  ]
}
```

| Feld | Pflicht | Bedeutung |
|---|---|---|
| `shortName` | ja | wie in der `plugin.json` des Plugins |
| `repository` | ja | GitHub-Repository als `Besitzer/Name` |
| `audiences` | nein | `Grundschule`, `Sek I`, `Gymnasium`, `Sek II`, `BBS`; ohne Angabe für alle |
| `discontinued` | nein | `{ "reason": "…" }` |
| `recalls` | nein | Liste aus `{ "reason": "…", "versions": ["1.0.0"] }`; ohne `versions` das ganze Plugin |

Feldnamen sind englisch, weil sie im Code abgebildet sind; Werte wie die Zielgruppen bleiben deutsch, denn diese Schulformen gibt es so nur hier.

Name, Kurzbeschreibung, Version und Rechte stehen nicht in der Liste, moocp liest sie beim Plugin. Das Format beschreibt [`moocp-plugins.schema.json`](moocp-plugins.schema.json).

## Aufnahmeregeln

- Das Repository ist öffentlich und hat eine Lizenz. Empfohlener Name: `moocp-<shortName>`.
- Der Kurzname ist noch frei.
- Das neueste Release enthält die Archive (`.moocp`), je Archiv eine `.sha256` und zusätzlich einzeln die `plugin.json`.
  - Läuft der Inhalt auf allen Systemen (kein Programm oder eines, das überall läuft, etwa in Node oder Python), genügt **ein** Archiv: `<shortName>_<version>.moocp`.
  - Sonst je System eines: `<shortName>_<system>_<arch>_<version>.moocp` (`windows`, `macos`, `linux`; `x64`, `arm64`).
- Jede Zusatzadresse ist begründet.
- Eigene Datenwege sind offengelegt: welche Server das Plugin erreicht und was dorthin geht.
- Der Umgang mit personenbezogenen Daten ist beschrieben. Darauf liegt der Schwerpunkt der Prüfung.
- Issues und GitHubs private Meldung von Sicherheitslücken sind eingeschaltet. Kontakt läuft nur über GitHub: über ein Issue, bei Sicherheitslücken über die private Meldung.

## Was geprüft wird

- **Automatisch** bei jedem Pull Request: Format, doppelte Kurznamen und Repositorys; bei neuen oder geänderten Einträgen Sichtbarkeit, Lizenz, Issues, private Meldung, Dateien des neuesten Releases, die `plugin.json` gegen ihr [JSON Schema](https://github.com/Moodle-in-Niedersachsene-V/moocp/blob/main/docs/plugins/plugin.schema.json) und ihr Kurzname.
- **Von einem Menschen** vor der Aufnahme: vor allem der Umgang mit personenbezogenen Daten. Die Texte der Skills werden vollständig gelesen, denn sie sind Anweisungen an die KI. Das Plugin wird einmal installiert und gestartet.
- Dazu ein KI-Review.

Der Ablauf steht in [docs/pruefung.md](docs/pruefung.md).

Angesehen wird eine Version, nicht jede spätere: Installiert wird die neueste. Niemand verspricht, ein Plugin sei „geprüft“ oder „sicher“. Für sein Plugin, seine Fehler und seine Datenwege steht der Autor ein.

## Herkunft der Archive (Empfehlung)

Keine Aufnahmeregel, aber erwünscht: Wer baut, soll belegen können, dass die Archive eines Releases aus dem Bau-Lauf zum Tag stammen und danach nicht ausgetauscht wurden. Beides kostet bei öffentlichen Repositories nichts und ist für Autoren wenig Arbeit. Es sagt nichts über den Inhalt; gegen Schadcode in einer neuen Version vom Autor selbst oder von jemandem mit Schreibrecht hilft es nicht.

**1. Unveränderliche Releases** (Repository-Einstellung, braucht Admin-Recht): Dateien und Tag eines veröffentlichten Releases lassen sich nicht mehr ändern. Das Release muss zuerst als Entwurf angelegt, befüllt und dann veröffentlicht werden (`gh release create --draft`, `gh release upload`, `gh release edit --draft=false`).

```sh
gh api -X PUT repos/<Besitzer>/<Name>/immutable-releases    # einschalten
gh api repos/<Besitzer>/<Name>/immutable-releases           # Stand lesen
```

**2. Attestation** (signierter Herkunftsnachweis von GitHub). Im Build-Job, der das Archiv erzeugt, die Rechte ergänzen und nach dem Packen einen Schritt anhängen; `contents: write` wird dafür nicht gebraucht.

```yaml
permissions:
  contents: read
  id-token: write
  attestations: write
steps:
  # … Bau und Packen …
  - uses: actions/attest-build-provenance@4d101475d8b20a2381f78447822ac1eab6504dd8 # v4.2.2
    with:
      subject-path: dist/*.moocp
```

Prüfen kann jeder: `gh attestation verify <Archiv> -R <Besitzer>/<Name>`.

GitHub führt die Action inzwischen unter dem Namen `actions/attest` weiter; maßgeblich ist die [aktuelle Anleitung](https://docs.github.com/en/actions/how-tos/secure-your-work/use-artifact-attestations/use-artifact-attestations). Das Beispiel oben ist nicht in einem Bau ausprobiert.

Beides lässt sich auch von der KI des Autors einrichten; der Autor entscheidet über den Pull Request und gibt der KI für die Einstellung seinen `gh`-Zugang.

## Eingestellt und Rückruf

- **Eingestellt:** Das Plugin wird nicht mehr angeboten. Wo es installiert ist, läuft es weiter; die Lehrkraft erfährt den Grund und wird gefragt, ob sie es deinstallieren will.
- **Rückruf:** Bei einer ernsten Gefahr, etwa Schadcode oder einer Sicherheitslücke. moocp startet das Plugin oder die genannten Versionen nicht mehr und zeigt den Grund. Übergehen lässt sich das nicht, auch nicht bei Installation aus einer Datei.

Beides ist eine Änderung an `moocp-plugins.json`, wirksam mit dem nächsten Release. Einträge bleiben dafür stehen: Ein bloß gelöschter Eintrag ändert bei niemandem etwas.

## Liste veröffentlichen

Unter „Actions“ den Workflow „Veröffentlichen“ auf `main` starten.

## Lokal prüfen

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m unittest discover -s tests
.venv/bin/python scripts/check.py
```

## Lizenz

[GNU Affero General Public License, Version 3 oder später](LICENSE.md) (AGPL-3.0-or-later). Die angebotenen Plugins stehen unter ihren eigenen Lizenzen.

## Hintergrund (in moocp)

- [Glossar](https://github.com/Moodle-in-Niedersachsene-V/moocp/blob/main/GLOSSARY.md): Marketplace, Rückruf, Eingestellt, Plugin, Beschreibungsdatei, Zusatzadresse
- [E35 Plugins](https://github.com/Moodle-in-Niedersachsene-V/moocp/blob/main/docs/adr/0035-plugins.md)
- [E42 Plugin-Schnittstelle Version 2](https://github.com/Moodle-in-Niedersachsene-V/moocp/blob/main/docs/adr/0042-plugin-schnittstelle-version-2.md)
- [E46 Plugin-Marketplace](https://github.com/Moodle-in-Niedersachsene-V/moocp/blob/main/docs/adr/0046-plugin-marketplace.md)
- [Beschreibung der Schnittstelle](https://github.com/Moodle-in-Niedersachsene-V/moocp/blob/main/docs/plugins/schnittstelle-v2.md)
