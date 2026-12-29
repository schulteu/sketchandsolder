"""Lizenz GPL v3: vollständiger Lizenztext, Info-Fenster deutsch und englisch, Begleitdateien, SBOM und kein Rest der alten Lizenz.
Aufruf: python3 t404.py <Testkopie> new [Bildordner]"""
import hashlib, json, os, sys
from pathlib import Path
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt404")
sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QDialog, QLabel, QPlainTextEdit
OUT = sys.argv[3] if len(sys.argv) > 3 else None
ROOT = Path(__file__).resolve().parents[2]                       # Projektordner mit den Begleitdateien
OLD = ("Apache", "Commons Clause")                               # Bezeichnungen der alten Lizenz


def ok(name, good, extra=""):
    """Ergebnis einer Prüfung ausgeben. name: Bezeichnung; good: bestanden; extra: Einzelheiten bei einem Fehler."""
    print(("ok   " if good else "FAIL ") + name, extra if not good else "", flush=True)


app = QApplication([])
lic = (ROOT / "LICENSE").read_text(encoding="utf-8")
ok("LICENSE ist der unveränderte Text der GPL v3",
   hashlib.sha256(lic.encode()).hexdigest() == "3972dc9744f6499f0f9b2dbf76696f2ae7ad8af9b23dde66d6af86c9dfb36986")
w = L.MainWindow()
seen = []


def fake_exec(self):
    """Statt eines modalen Fensters: Text merken und auf Wunsch ein Bild ablegen."""
    self.show(); QApplication.processEvents()
    seen.append(" ".join(x.text() for x in self.findChildren(QLabel)) + "".join(x.toPlainText() for x in self.findChildren(QPlainTextEdit)))
    if OUT:
        self.grab().save(f"{OUT}/lizenz_{L.LANG}_{len(seen)}.png")
    self.close()
    return 0


QDialog.exec = fake_exec
for lang, words in (("de", ("Version 3 (GPL v3)", "freie Software", "keine Gewährleistung")), ("en", ("version 3 (GPL v3)", "free software", "no warranty"))):
    L.set_lang(lang); seen.clear()
    w.show_about(); w.show_license()
    ok(f"Info-Fenster {lang}", all(x in seen[0] for x in words + ("Copyright 2026 Uwe Schultes",)) and not any(x in seen[0] for x in OLD), seen[0])
    ok(f"Lizenztext anzeigen {lang}", "GNU GENERAL PUBLIC LICENSE" in seen[1] and "END OF TERMS AND CONDITIONS" in seen[1])
for n in ("SketchAndSolder.py", "NOTICE", "README.md", "CONTRIBUTING.md", "languages/en.json", "languages/manual_de.json", "languages/manual_en.json", "sbom.cdx.json"):
    s = (ROOT / n).read_text(encoding="utf-8")
    ok(f"keine alte Lizenz in {n}", not any(x in s for x in OLD))
ok("Kopf der Programmdatei", "SPDX-License-Identifier: GPL-3.0-only" in (ROOT / "SketchAndSolder.py").read_text(encoding="utf-8")[:600])
main = json.loads((ROOT / "sbom.cdx.json").read_text(encoding="utf-8"))["metadata"]["component"]
ok("SBOM nennt die GPL v3", main["licenses"][0]["expression"] == "GPL-3.0-only", main.get("licenses"))
os._exit(0)
