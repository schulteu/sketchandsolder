"""Vorige Fassung (.lrp.bak) beim Speichern behalten und wiederherstellen.
Aufruf: python3 t96.py <Testkopie> new [Ausgabeordner]"""
import sys, os, json, shutil, faulthandler
from pathlib import Path
faulthandler.dump_traceback_later(50, exit=True)
os.environ["QT_QPA_PLATFORM"] = "offscreen"; sys.path.insert(0, sys.argv[1])
OUT = Path(sys.argv[3] if len(sys.argv) > 3 else "/tmp/t96"); shutil.rmtree(OUT, ignore_errors=True); OUT.mkdir(parents=True)
os.environ["XDG_CONFIG_HOME"] = str(OUT / "cfg"); os.environ["XDG_DATA_HOME"] = str(OUT / "data")
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QMessageBox as R
from PySide6.QtCore import QTimer
def ok(n, c): print(("ok   " if c else "FAIL ") + n)
app = QApplication([]); w = L.MainWindow(); w.show(); L.QSettings(*L.SETTINGS).setValue("ask_change_note", False)
P = OUT / "P" / "P.lrp"; P.parent.mkdir(); B = P.with_name("P.lrp.bak"); info = []
R.information = staticmethod(lambda *a, **k: info.append(a[2]))
def answer(**roles):
    """Fenster-Attribut -> Knopfrolle; beantwortet die Fragen in der Reihenfolge ihres Erscheinens."""
    def go():
        for k in list(roles):
            b = getattr(w, k, None)
            if b is not None and b.isVisible():
                b.grab().save(str(OUT / f"{k}_{L.LANG}.png")); texts.append(b.text()); r = roles.pop(k); next(x for x in b.buttons() if b.buttonRole(x) == r).click(); break
        if roles: QTimer.singleShot(50, go)
    texts.clear(); QTimer.singleShot(50, go)
texts = []; n = lambda f: len(json.loads(Path(f).read_text())["components"])
w.open_example(str(L.EXAMPLES_DIR / "power_supply_5v.lrp")); w.restore_previous(); ok("ohne Datei: Hinweis", len(info) == 1)
w.path = str(P); w.save_file(); n0 = n(P); ok("erstes Speichern: keine Kopie", not B.exists())
w.save_file(); ok("unveraendert speichern: keine Kopie", not B.exists())
v1 = P.read_bytes(); os.utime(P, (1700000000, 1700000000))
w.model.components.pop(); w.view.commit(); w.save_file(); v2 = P.read_bytes()
ok("vorige Fassung bytegleich, mit altem Datum", B.read_bytes() == v1 and int(B.stat().st_mtime) == 1700000000 and n(P) == n0 - 1)
w.save_file(); ok("nochmal speichern ohne Aenderung behaelt sie", B.read_bytes() == v1)
answer(_previous_box=R.RejectRole); ok("Abbrechen: nichts passiert", not w.restore_previous() and not w.is_dirty())
answer(_previous_box=R.AcceptRole); ok("Wiederherstellen: alter Stand, ungespeichert, Datei unberuehrt", w.restore_previous() and len(w.model.components) == n0 and w.is_dirty() and P.read_bytes() == v2 and w.path == str(P) and "14.11.2023" in texts[0])
w.save_file(); ok("Speichern tauscht: jetzige wird vorige", n(P) == n0 and B.read_bytes() == v2)
# offene Änderungen: dort „Speichern“ wählen darf die gewünschte Fassung nicht ersetzen
w.model.components.pop(); w.model.components.pop(); w.view.commit()
answer(_previous_box=R.AcceptRole, _discard_box=R.AcceptRole); ok("mit offenen Aenderungen gespeichert, trotzdem richtige Fassung", w.restore_previous() and len(w.model.components) == n0 - 1 and n(P) == n0 - 2)
w.load_project(str(P)); ok("erneutes Oeffnen verwirft die Wiederherstellung", not w.is_dirty() and len(w.model.components) == n0 - 2)
keep = B.read_bytes(); w.model.meta["description"] = "nur Daten"; L.write_meta_only(str(P), w.model.meta); ok("Projektdaten-Sofortspeichern laesst die Kopie stehen", B.read_bytes() == keep)
# Speichern unter über eine fremde Datei
Q = OUT / "Q" / "Q.lrp"; Q.parent.mkdir(); Q.write_bytes(v1)
L.QFileDialog.getSaveFileName = staticmethod(lambda *a, **k: (str(Q), "")); w.save_as(); ok("Speichern unter: ueberschriebene Datei aufgehoben", Path(str(Q) + ".bak").read_bytes() == v1)
L.EXAMPLES_DIR = OUT; ok(".bak nicht in der Beispielliste", len(L.example_files()) == 2 and all(str(f[0]).endswith(".lrp") for f in L.example_files()))
Path(str(Q) + ".bak").unlink(); Path(str(Q) + ".bak").mkdir(); (Path(str(Q) + ".bak") / "x").touch(); w.model.components.pop(); w.view.commit(); w.save_file()
ok("Kopie unmoeglich: gespeichert und gemeldet", n(Q) == len(w.model.components) and not w.is_dirty() and "aufgehoben" in w.statusBar().currentMessage())
w.load_project(str(P)); B.write_text("{kaputt"); R.warning = staticmethod(lambda *a, **k: info.append(a[2])); answer(_previous_box=R.AcceptRole)
k = len(w.model.components); ok("defekte Kopie: Meldung, Projekt bleibt", not w.restore_previous() and len(w.model.components) == k and "nicht gelesen" in info[-1])
B.write_bytes(v1); w.switch_language("en"); w = app._main_window; answer(_previous_box=R.RejectRole); w.restore_previous(); ok("Englisch", "Restore the version" in texts[0])
sys.stdout.flush(); os._exit(0)
