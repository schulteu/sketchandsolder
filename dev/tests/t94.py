"""Rückfrage bei ungespeicherten Änderungen: Schließen, Neu, Öffnen, Zuletzt geöffnet, Beispiel; Platine und Projektdaten.
Aufruf: python3 t94.py <Testkopie> new [Ausgabeordner]"""
import sys, os, json, shutil, faulthandler
from pathlib import Path
faulthandler.dump_traceback_later(50, exit=True)
os.environ["QT_QPA_PLATFORM"] = "offscreen"; sys.path.insert(0, sys.argv[1])
os.environ["XDG_CONFIG_HOME"] = "/tmp/cfg94"; shutil.rmtree("/tmp/cfg94", ignore_errors=True)
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QMessageBox
from PySide6.QtCore import QTimer
OUT = Path(sys.argv[3] if len(sys.argv) > 3 else "/tmp/t94"); shutil.rmtree(OUT, ignore_errors=True); OUT.mkdir(parents=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n)
app = QApplication([]); w = L.MainWindow(); w.show(); ex = str(L.EXAMPLES_DIR / "power_supply_5v.lrp")
asked = []
def answer(role):
    """Nächste Rückfrage mit dem Knopf der Rolle beantworten; True, wenn gefragt wurde."""
    def go():
        b = getattr(win(), "_discard_box", None)
        if b is not None and b.isVisible():
            asked.append(b.text()); b.grab().save(str(OUT / f"frage_{L.LANG}.png")); next(x for x in b.buttons() if b.buttonRole(x) == role).click()
    asked.clear(); QTimer.singleShot(50, go)
def win(): return getattr(app, "_main_window", None) or w
R = QMessageBox
ok("frisch: nicht geaendert", not w.is_dirty()); w.open_example(ex); ok("Kopie unveraendert: keine Frage", not w.is_dirty() and w.confirm_discard())
w.model.meta["description"] += " neu"
answer(R.RejectRole); ok("nur Projektdaten: Schliessen fragt, Abbrechen bleibt", w.close() is False and asked and w.isVisible())
opened = []; L.QFileDialog.getOpenFileName = staticmethod(lambda *a, **k: (opened.append(1), ("", ""))[1]); w.ask_board = lambda new=False: opened.append(2)
for name, fn in (("Neu", w.new_file), ("Oeffnen", w.open_file), ("Zuletzt", lambda: w.open_recent(ex)), ("Beispiel", lambda: w.open_example(ex))):
    answer(R.RejectRole); fn(); ok(f"{name}: fragt, Abbrechen bleibt", len(asked) == 1 and not opened and w.model.meta["description"].endswith(" neu"))
L.QFileDialog.getSaveFileName = staticmethod(lambda *a, **k: ("", ""))
answer(R.AcceptRole); ok("Speichern, dann Dialog abgebrochen: bleibt", w.confirm_discard() is False and asked)
L.QFileDialog.getSaveFileName = staticmethod(lambda *a, **k: (str(OUT / "P.lrp"), ""))
answer(R.AcceptRole); ok("Speichern: gespeichert, weiter", w.confirm_discard() is True and json.loads((OUT / "P/P.lrp").read_text())["meta"]["description"].endswith(" neu") and not w.is_dirty())
w.model.components.pop(); w.view.commit(); ok("Platine geaendert", w.is_dirty())
w.switch_language("en"); w2 = app._main_window; ok("Sprachwechsel: keine Frage, Aenderung bleibt offen", w2 is not w and w2.is_dirty() and w2.path == w.path)
answer(R.DestructiveRole); ok("Nicht speichern: schliesst", w2.close() is True and "unsaved" in asked[0])
L.QSettings(*L.SETTINGS).setValue("lang", "de"); sys.stdout.flush(); os._exit(0)
