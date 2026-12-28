"""Erzeugt sbom.cdx.json, die Stückliste der Software (SBOM) von SolderCraft.
Generates sbom.cdx.json, the software bill of materials (SBOM) of SolderCraft.

Format: CycloneDX 1.6 (JSON), Felder nach BSI TR-03183-2 Version 2.1.0. Aufgeführt sind die ausführbaren Dateien der
Lieferung, die Sprachdateien (languages/) und die erste Ebene der Fremdkomponenten, die nicht mitgeliefert werden (Python, PySide6-Essentials,
shiboken6) mit der kleinsten unterstützten Version. Schwachstellen gehören nach der TR nicht in eine SBOM.

Aufruf (aus dem Programmordner):
  python dev/gen_sbom.py            SBOM neu schreiben, wenn sich etwas geändert hat
  python dev/gen_sbom.py --check    nur prüfen; Rückgabewert 1, wenn die SBOM nicht zum Programm passt
"""
import hashlib
import json
import re
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "sbom.cdx.json"
URL = "https://github.com/schulteu/SolderCraft"        # Projektseite
MAKER = {"name": "Uwe Schultes, DL9UWE", "url": [URL], "contact": [{"email": "info@soldercraft.de"}]}   # Hersteller mit Kontaktadresse
FILES = ("SolderCraft.py", "SolderCraft.bat", "SolderCraft.sh")
LANG_FILES = ("languages/en.json", "languages/manual_de.json", "languages/manual_en.json")      # Texte, nicht ausführbar
LICENSE = "GPL-3.0-only"
QT_LICENSE = "LGPL-3.0-only OR GPL-2.0-only OR GPL-3.0-only"


def read(name):
    """Textdatei name aus dem Programmordner lesen. Rückgabe: Inhalt als str."""
    return (ROOT / name).read_text(encoding="utf-8")


def versions():
    """Liest die Versionen aus den Quellen, damit nichts doppelt gepflegt wird.

    Rückgabe: (Version von SolderCraft, kleinste Python-Version, kleinste PySide6-Version)."""
    app = re.search(r'^VERSION = "([^"]+)"', read("SolderCraft.py"), re.M).group(1)
    py = re.search(r"sys\.version_info >= \((\d+), (\d+)\)", read("SolderCraft.sh"))
    qt = re.search(r"^PySide6-Essentials>=([\d.]+)", read("requirements.txt"), re.M).group(1)
    return app, f"{py.group(1)}.{py.group(2)}", qt


def file_component(name, version):
    """Eintrag für eine mitgelieferte Datei. name: Pfad ab dem Programmordner; version: Version von SolderCraft."""
    sha = hashlib.sha512((ROOT / name).read_bytes()).hexdigest()
    return {"type": "file", "bom-ref": f"file:{name}", "manufacturer": MAKER,
            "name": name, "version": version, "hashes": [{"alg": "SHA-512", "content": sha}],
            "licenses": [{"expression": LICENSE, "acknowledgement": "concluded"}],
            "externalReferences": [{"type": "distribution", "url": f"{URL}/blob/HEAD/{name}",
                                    "hashes": [{"alg": "SHA-512", "content": sha}]}],
            "properties": [{"name": "bsi:component:filename", "value": name.split("/")[-1]},
                           {"name": "bsi:component:executable", "value": "executable" if name in FILES else "non-executable"},
                           {"name": "bsi:component:archive", "value": "no archive"},
                           {"name": "bsi:component:structured", "value": "unstructured"}]}


def external(name, version, kind, purl, creator, url, lic, source):
    """Eintrag für eine Fremdkomponente, die der Anwender selbst installiert (nicht Teil der Lieferung).

    name, version, purl: Kennung; kind: CycloneDX-Typ; creator, url: Hersteller; lic: SPDX-Lizenz; source: Quelltext-Adresse."""
    return {"type": kind, "bom-ref": purl, "manufacturer": {"name": creator, "url": [url]}, "name": name, "version": version,
            "description": "Kleinste unterstützte Version, nicht mitgeliefert / minimum supported version, not shipped",
            "licenses": [{"expression": lic, "acknowledgement": "declared"}], "purl": purl,
            "externalReferences": [{"type": "source-distribution", "url": source}]}


def build():
    """Baut die SBOM als dict, ohne Zeitstempel und Seriennummer."""
    app, py, qt = versions()
    main = f"pkg:github/schulteu/soldercraft@{app}"
    p_py, p_qt, p_sh = f"pkg:generic/python@{py}", f"pkg:pypi/pyside6-essentials@{qt}", f"pkg:pypi/shiboken6@{qt}"
    qt_src = "https://code.qt.io/cgit/pyside/pyside-setup.git/"
    ext = [external("Python", py, "platform", p_py, "Python Software Foundation", "https://www.python.org/", "Python-2.0.1", "https://github.com/python/cpython"),
           external("PySide6-Essentials", qt, "library", p_qt, "The Qt Company", "https://www.qt.io/", QT_LICENSE, qt_src),
           external("shiboken6", qt, "library", p_sh, "The Qt Company", "https://www.qt.io/", QT_LICENSE, qt_src)]
    f = {n: f"file:{n}" for n in FILES + LANG_FILES}
    return {"$schema": "http://cyclonedx.org/schema/bom-1.6.schema.json", "bomFormat": "CycloneDX", "specVersion": "1.6", "version": 1,
            "metadata": {"manufacturer": MAKER,
                         "component": {"type": "application", "bom-ref": main, "manufacturer": MAKER,
                                       "name": "SolderCraft", "version": app, "purl": main,
                                       "description": "Editor für Lochraster-, Streifenraster- und Pad-Platinen / perfboard, stripboard and pad board editor",
                                       "licenses": [{"expression": LICENSE, "acknowledgement": "concluded"}],
                                       "externalReferences": [{"type": "source-distribution", "url": URL}]}},
            "components": [file_component(n, app) for n in FILES + LANG_FILES] + ext,
            "dependencies": [{"ref": main, "dependsOn": list(f.values())},
                             {"ref": f["SolderCraft.py"], "dependsOn": [p_py, p_qt, p_sh] + [f[n] for n in LANG_FILES]},
                             {"ref": f["SolderCraft.bat"], "dependsOn": [f["SolderCraft.py"], p_py]},
                             {"ref": f["SolderCraft.sh"], "dependsOn": [f["SolderCraft.py"], p_py]},
                             *({"ref": f[n], "dependsOn": []} for n in LANG_FILES),
                             {"ref": p_py, "dependsOn": []}, {"ref": p_qt, "dependsOn": [p_sh]}, {"ref": p_sh, "dependsOn": []}],
            # vollständig: Programm; unvollständig: Startdateien (Shell des Systems fehlt) und nicht mitgelieferte Komponenten
            "compositions": [{"aggregate": "complete", "dependencies": [main, f["SolderCraft.py"]] + [f[n] for n in LANG_FILES]},
                             {"aggregate": "incomplete", "dependencies": [f["SolderCraft.bat"], f["SolderCraft.sh"], p_py, p_qt, p_sh]}]}


def main():
    """Schreibt oder prüft die SBOM. Rückgabe: Rückgabewert für das Betriebssystem."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    new, old = build(), None
    if OUT.exists():
        old = json.loads(OUT.read_text(encoding="utf-8"))
        same = json.loads(json.dumps(old))
        same.pop("serialNumber", None)
        same["metadata"].pop("timestamp", None)
        if same == new:
            print("SBOM ist aktuell:", new["metadata"]["component"]["version"])
            return 0
    if "--check" in sys.argv[1:]:
        print("SBOM passt nicht zum Programm. Bitte ausführen: python dev/gen_sbom.py")
        return 1
    new["serialNumber"] = f"urn:uuid:{uuid.uuid4()}"
    new["metadata"]["timestamp"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    OUT.write_text(json.dumps(new, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print("SBOM geschrieben:", OUT.name, new["metadata"]["component"]["version"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
