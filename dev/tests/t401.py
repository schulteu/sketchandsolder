"""Kontaktadresse: Info-Fenster (DE und EN) zeigt sie als anklickbaren Link, README, SECURITY, NOTICE und SBOM nennen dieselbe."""
import json, os, sys
from pathlib import Path
os.environ["QT_QPA_PLATFORM"] = "offscreen"; sys.path.insert(0, sys.argv[1])
os.environ["XDG_CONFIG_HOME"] = "/tmp/cfg401"
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QDialog, QLabel
app = QApplication([])
seen = []


def fake_exec(self):
    """Statt das Fenster anzuzeigen: Beschriftungen merken."""
    seen.append([(x.text(), x.openExternalLinks()) for x in self.findChildren(QLabel)])
    if os.environ.get("SHOT"):
        self.show(); app.processEvents(); self.grab().save(f"{os.environ['SHOT']}_{L.LANG}.png")
    return 0


QDialog.exec = fake_exec
for lang, word in (("de", "Kontakt:"), ("en", "Contact:")):
    L.LANG = lang
    seen.clear()
    w = L.MainWindow()
    w.show_about()
    hit = [ok for t, ok in seen[0] if word in t and f"mailto:{L.APP_EMAIL}" in t]
    print("OK  " if hit == [True] else "FAIL", "Info-Fenster", lang, hit)
root = Path(L.__file__).resolve().parent
for name, n in (("README.md", 2), ("SECURITY.md", 2), ("NOTICE", 1)):
    if (root / name).is_file():
        c = (root / name).read_text(encoding="utf-8").count(L.APP_EMAIL)
        print("OK  " if c == n else "FAIL", name, c)
if (root / "sbom.cdx.json").is_file():
    m = json.loads((root / "sbom.cdx.json").read_text(encoding="utf-8"))["metadata"]["manufacturer"]
    print("OK  " if m.get("contact") == [{"email": L.APP_EMAIL}] else "FAIL", "SBOM", m)
sys.stdout.flush(); os._exit(0)
