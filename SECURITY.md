# Sicherheit / Security

## Deutsch

**Sicherheitslücke melden:** Bitte nicht als öffentliches Issue. Öffne im Repository den Reiter **Security** und wähle **Report a vulnerability**. Die Meldung ist nur für den Projektbetreiber sichtbar. Ohne GitHub-Konto geht es auch per E-Mail an info@sketchandsolder.de.

Hilfreich sind: Version (**Hilfe > Info**), Betriebssystem, die Schritte bis zum Fehler und, wenn beteiligt, die Projekt- oder Bibliotheksdatei.

**Ablauf:** SketchAndSolder ist ein privates Hobbyprojekt ohne feste Reaktionszeiten. Bestätigte Lücken werden so bald wie möglich behoben und danach im [Änderungsprotokoll](CHANGELOG.md) und als Security Advisory veröffentlicht. Bitte veröffentliche Einzelheiten erst, wenn eine korrigierte Version bereitsteht.

**Unterstützte Version:** Nur die neueste Version bekommt Korrekturen.

**Gewöhnliche Fehler** ohne Sicherheitsbezug bitte als Issue melden.

**Bestandteile:** [sbom.cdx.json](sbom.cdx.json) listet die Bestandteile und Fremdkomponenten auf (CycloneDX 1.6).

**Download prüfen:** Zu den ZIP-Dateien gehört `SHA256SUMS.txt`. Unter Windows zeigt `certutil -hashfile sketchandsolder_weitergabe.zip SHA256` die Prüfsumme, unter Linux prüft `sha256sum -c SHA256SUMS.txt --ignore-missing`.

## English

**Reporting a vulnerability:** Please do not open a public issue. Open the **Security** tab of the repository and choose **Report a vulnerability**. Only the project owner can see the report. Without a GitHub account, send an e-mail to info@sketchandsolder.de.

Please include the version (**Help > About**), your operating system, the steps to reproduce and, if involved, the project or library file.

**What happens next:** SketchAndSolder is a private hobby project without guaranteed response times. Confirmed vulnerabilities are fixed as soon as possible and then published in the [changelog](CHANGELOG.md) and as a security advisory. Please do not publish details before a fixed version is available.

**Supported version:** Only the latest version receives fixes.

**Ordinary bugs** without security impact: please open an issue.

**Components:** [sbom.cdx.json](sbom.cdx.json) lists the components and third-party dependencies (CycloneDX 1.6).

**Verifying a download:** `SHA256SUMS.txt` belongs to the ZIP files. On Windows, `certutil -hashfile sketchandsolder_weitergabe.zip SHA256` prints the checksum; on Linux, run `sha256sum -c SHA256SUMS.txt --ignore-missing`.
