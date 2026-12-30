# Mitmachen / Contributing

## Deutsch

- **Fehler und Wünsche:** bitte als Issue, mit Version, Betriebssystem und den Schritten bis zum Fehler. Sicherheitslücken bitte nur wie in [SECURITY.md](SECURITY.md) beschrieben.
- **Zweige:** `main` enthält die geprüfte Fassung für Anwender, entwickelt wird in `develop`.
- **Änderungen:** als Pull Request gegen `develop` (nicht `main`), ein Thema je Pull Request. Jede Änderung wird vor der Übernahme durchgesehen, und die Tests müssen bestehen.
- **Regeln für den Code:**
  - Das Programm bleibt in einer Datei `SketchAndSolder.py`, Bauteile liegen als JSON in `library/`, Übersetzung und Handbuch in `languages/`.
  - Alte `.lrp`-Projekte müssen sich weiter öffnen lassen.
  - Texte der Oberfläche gibt es immer deutsch und englisch, Funktionen und Parameter sind dokumentiert.
  - Keine neuen Bibliotheken ohne Absprache. Kein `eval`, `exec` oder `pickle` für Projekt- und Bibliotheksdateien.
  - Keine Datenblätter von Herstellern und keine Zugangsdaten hochladen.
- **Testen:** Python ab 3.15, dann
  ```
  python -m pip install -r requirements.txt -r dev/requirements-dev.txt
  python dev/run_tests.py          # alle Tests, für Linux
  python dev/run_tests.py smoke    # Kurztest, auch für Windows
  python dev/gen_languages.py      # nach jeder Änderung in languages/, vor gen_sbom.py
  python dev/gen_sbom.py           # nach jeder Änderung am Programm
  ```
- **Lizenz:** Beiträge stehen unter der Lizenz des Projekts, der GPL v3, siehe [LICENSE](LICENSE). Reiche nur ein, was du selbst geschrieben hast oder unter dieser Lizenz weitergeben darfst.

## English

- **Bugs and ideas:** please open an issue with version, operating system and steps to reproduce. Report vulnerabilities only as described in [SECURITY.md](SECURITY.md).
- **Branches:** `main` holds the tested version for users, development happens in `develop`.
- **Changes:** send a pull request against `develop` (not `main`), one topic each. Every change is reviewed before merging, and the tests must pass.
- **Code rules:**
  - The program stays in one file, `SketchAndSolder.py`; parts are JSON files in `library/`, translation and manual are in `languages/`.
  - Old `.lrp` projects must keep opening.
  - User interface texts exist in German and English; functions and parameters are documented.
  - No new libraries without prior agreement. No `eval`, `exec` or `pickle` for project and library files.
  - Do not upload manufacturer datasheets or credentials.
- **Testing:** Python 3.15 or newer, then use the commands shown above. The full test run is meant for Linux, `smoke` also works on Windows.
- **License:** contributions are covered by the project's license, the GPL v3, see [LICENSE](LICENSE). Only submit what you wrote yourself or may share under this license.
