"""Knopf „Standardwerte“ in den Druckoptionen: stellt alle Felder zurück, gilt erst mit OK, DE/EN.
Aufruf: python3 <Test>.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, faulthandler
faulthandler.dump_traceback_later(60, exit=True)
os.environ["QT_QPA_PLATFORM"] = "offscreen"; sys.path.insert(0, sys.argv[1])
os.environ["XDG_CONFIG_HOME"] = "/tmp/cfgdef"; shutil.rmtree("/tmp/cfgdef", ignore_errors=True)
import SketchAndSolder as L
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QCheckBox, QComboBox, QDialogButtonBox
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/tdef"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n)
app = QApplication([]); L.install_qt_translator(app); w = L.MainWindow(); D = dict(L.MainWindow.print_opts); ODD = dict(D, top=False, plain=False, stacked=False, titleblock=False, lists=False, scale="fit")
def ask(w, accept, label="Standardwerte"):
    seen = {}
    def fill():
        d = app.activeModalWidget(); st = lambda: [c.isChecked() for c in d.findChildren(QCheckBox)] + [d.findChild(QComboBox).currentData()]
        seen["vor"] = st(); b = next(x for x in d.findChild(QDialogButtonBox).buttons() if x.text() == label); b.click(); seen["nach"] = st()
        seen["frei"] = all(c.isEnabled() for c in d.findChildren(QCheckBox)); seen["offen"] = d.isVisible(); d.grab().save(f"{OUT}/optionen_{L.LANG}.png"); (d.accept if accept else d.reject)()
    QTimer.singleShot(50, fill); return w.ask_print_options(), seen
w.print_opts = dict(ODD); L.QSettings(*L.SETTINGS).setValue("print_opts", L.json.dumps(ODD))
r, s = ask(w, False); ok("Felder zurueckgestellt, Fenster bleibt offen", s["vor"] == [False, True, False, False, False, False, "fit"] and s["nach"] == [True] * 6 + ["1:1"] and s["frei"] and s["offen"])
ok("Abbrechen behaelt die alten Werte", r is None and w.print_opts == ODD == L.load_print_opts(D))
r, s = ask(w, True); ok("OK uebernimmt und merkt", r == w.print_opts == D == L.load_print_opts(ODD))
w.print_opts = dict(ODD); w.switch_language("en"); e = app._main_window; e.print_opts = dict(ODD); r, s = ask(e, True, "Defaults"); ok("Englisch", r == D)
ok("Standardwerte selbst unveraendert", L.MainWindow.print_opts == D)
L.QSettings(*L.SETTINGS).setValue("lang", "de"); sys.stdout.flush(); os._exit(0)
