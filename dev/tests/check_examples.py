"""Prüft, ob sich jedes Beispiel aus examples/ öffnen lässt. Das Ergebnis ist nur ein Hinweis, kein Testfehler.

Gibt je Beispiel eine Zeile aus: "geht <Pfad>" oder "HINWEIS <Pfad>: <Grund>". Aufruf: python check_examples.py <Programmordner>
Den Aufruf übernimmt dev/run_tests.py nach allen Tests, mit einer Kopie der echten Beispiele."""
import os
import sys
from pathlib import Path

os.environ["QT_QPA_PLATFORM"] = "offscreen"
sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication

L.SETTINGS = ("SketchAndSolder-Test", "examples")         # Einstellungen des Anwenders nicht anfassen
app = QApplication([])
w = L.MainWindow()
folder = Path(sys.argv[1]) / "examples"
for f in sorted(folder.rglob("*.lrp")):
    name = f.relative_to(folder).as_posix()
    try:
        good = w.load_project(str(f), quiet=True, as_copy=True)
        app.processEvents()
        reason = "" if good and w.model.components else "leer" if good else "lässt sich nicht öffnen"
    except Exception as ex:
        reason = repr(ex)
    print(f"HINWEIS {name}: {reason}" if reason else f"geht {name}", flush=True)
sys.stdout.flush()
os._exit(0)
