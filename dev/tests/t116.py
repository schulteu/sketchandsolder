"""Druckoptionen bleiben über den Neustart erhalten, auch bei Sprachwechsel; ungültige Einträge schaden nicht.
Aufruf: python3 t116.py <Testkopie> new"""
import sys, os, shutil, subprocess, json, faulthandler
faulthandler.dump_traceback_later(60, exit=True)
os.environ["QT_QPA_PLATFORM"] = "offscreen"; sys.path.insert(0, sys.argv[1]); CHILD = len(sys.argv) > 3
os.environ["XDG_CONFIG_HOME"] = "/tmp/cfg116"
if not CHILD: shutil.rmtree("/tmp/cfg116", ignore_errors=True)
import SketchAndSolder as L
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QDialog, QCheckBox, QComboBox, QDialogButtonBox
def ok(n, c): print(("ok   " if c else "FAIL ") + n)
app = QApplication([]); w = L.MainWindow(); D = L.MainWindow.print_opts
def ask(w, off=(), scale=None, accept=True):
    """Optionen öffnen, Häkchen mit den Textanfängen off abwählen, Maßstab setzen, OK oder Abbrechen. Rückgabe: Ergebnis, vorgefundene Häkchen."""
    seen = {}
    def fill():
        d = app.activeModalWidget()
        for c in d.findChildren(QCheckBox):
            seen[c.text()[:8]] = c.isChecked()
            if c.text().startswith(tuple(off)): c.setChecked(False)
        cb = d.findChild(QComboBox); seen["scale"] = cb.currentData()
        if scale: cb.setCurrentIndex(cb.findData(scale))
        (d.accept if accept else d.reject)()
    QTimer.singleShot(50, fill); return w.ask_print_options(), seen
if CHILD:                                  # zweiter Programmstart: nur lesen
    r, seen = ask(w, accept=False); print(json.dumps([w.print_opts, seen])); sys.stdout.flush(); os._exit(0)
ok("Erster Start: Standardwerte", w.print_opts == D)
r, _ = ask(w, off=("Tinte", "Beide"), scale="fit", accept=False); ok("Abbrechen merkt nichts", r is None and L.load_print_opts(D) == D)
r, _ = ask(w, off=("Tinte", "Beide"), scale="fit"); want = dict(D, plain=False, stacked=False, scale="fit"); ok("OK uebernimmt", r == want)
L.QSettings(*L.SETTINGS).sync(); out = subprocess.run([sys.executable, os.path.abspath(__file__), sys.argv[1], "new", "child"], capture_output=True, text=True, timeout=40).stdout.strip().splitlines()[-1]; o, seen = json.loads(out)
ok("Nach Neustart erhalten", o == want); ok("Dialog zeigt gemerkte Werte", seen["Tinte sp"] is False and seen["Beide An"] is False and seen["scale"] == "fit" and seen["Lötseite"] is True)
w.switch_language("en"); e = app._main_window; ok("Sprachwechsel behaelt sie", e.print_opts == want)
S = lambda v: (L.QSettings(*L.SETTINGS).setValue("print_opts", v), L.load_print_opts(D))[1]
ok("Ungueltiges faellt auf Standard zurueck", S("kaputt") == S("[1]") == S("") == S('{"scale": "9", "plain": "x", "fremd": true}') == S('{"top": false, "bottom": false, "lists": false}') == D and S('{"lists": false}') == dict(D, lists=False))
L.QSettings(*L.SETTINGS).setValue("lang", "de"); sys.stdout.flush(); os._exit(0)
