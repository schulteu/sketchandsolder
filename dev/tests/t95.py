"""Automatische Sicherung: schreiben, löschen, nach hartem Abbruch (SIGKILL) wiederherstellen, zweites Fenster, Einstellung.
Aufruf: python3 t95.py <Testkopie> new [Ausgabeordner]. Mit „kind“ als 4. Argument läuft es als abzuschießendes Programm."""
import sys, os, json, shutil, subprocess, signal, time, faulthandler
from pathlib import Path
faulthandler.dump_traceback_later(70, exit=True)
os.environ["QT_QPA_PLATFORM"] = "offscreen"; sys.path.insert(0, sys.argv[1])
OUT = Path(sys.argv[3] if len(sys.argv) > 3 else "/tmp/t95"); KIND = sys.argv[4:5] == ["kind"]
if not KIND: shutil.rmtree(OUT, ignore_errors=True); OUT.mkdir(parents=True)
os.environ["XDG_CONFIG_HOME"] = str(OUT / "cfg"); os.environ["XDG_DATA_HOME"] = str(OUT / "data")
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QMessageBox as R
from PySide6.QtCore import QTimer
def ok(n, c): print(("ok   " if c else "FAIL ") + n)
P = OUT / "P" / "P.lrp"
files = lambda: sorted(f.name for f in L.autosave_dir().glob("*")) if L.autosave_dir().is_dir() else []
if KIND and sys.argv[5] == "main":                        # echter Programmstart über main() mit vorhandener Sicherung
    sys.argv = ["SketchAndSolder.py"]
    def go():
        w = next((x for x in QApplication.topLevelWidgets() if isinstance(x, L.MainWindow)), None); b = getattr(w, "_recovery_box", None)
        if b is None or not b.isVisible(): return QTimer.singleShot(100, go)
        next(x for x in b.buttons() if b.buttonRole(x) == R.AcceptRole).click()
        QTimer.singleShot(200, lambda: (print("MAIN", w.path, w.model.meta["description"], w.is_dirty(), flush=True), os._exit(0)))
    ex = L.QApplication.exec; L.QApplication.exec = lambda *a: (QTimer.singleShot(100, go), ex())[1]
    L.main()
app = QApplication([])
if KIND:                                                  # Projekt ändern, den Zeitgeber sichern lassen, auf SIGKILL warten
    w = L.MainWindow()
    if sys.argv[5] == "pfad": w.load_project(str(P))
    else: w.open_example(str(L.EXAMPLES_DIR / "power_supply_5v.lrp"))
    w.model.components.pop(); w.view.commit(); w.model.meta["description"] = "vor Absturz " + sys.argv[5]
    w._autosave_timer.start(100); app.exec()
def crash(mode, kill=True):
    n = len(files())
    p = subprocess.Popen([sys.executable, __file__, *sys.argv[1:3], str(OUT), "kind", mode], stderr=subprocess.DEVNULL)
    t = time.time()
    while len([f for f in files()]) < n + 2 and time.time() - t < 20: time.sleep(.1)
    time.sleep(.3)
    if kill: p.send_signal(signal.SIGKILL); p.wait()
    return p
seen = []
def answer(w, *roles):
    todo = list(roles)
    def go():
        b = getattr(w, "_recovery_box", None)
        if b is not None and b.isVisible():
            seen.append(b.text()); b.grab().save(str(OUT / f"box_{L.LANG}_{len(seen)}.png"))
            r = todo.pop(0); next(x for x in b.buttons() if b.buttonRole(x) == r).click()
        if todo: QTimer.singleShot(50, go)
    seen.clear(); QTimer.singleShot(50, go)
# Vorbereitung: gespeichertes Projekt
w = L.MainWindow(); w.show(); w.load_project(str(L.EXAMPLES_DIR / "power_supply_5v.lrp"), as_copy=True); P.parent.mkdir()
w.path = str(P); w.save_file(); orig = P.read_bytes(); n0 = len(w.model.components)
ok("ohne Aenderung keine Sicherung", not w.autosave_now() and not files())
w.model.components.pop(); w.view.commit(); ok("geaendert: gesichert, .lrp unberuehrt", w.autosave_now() and len(files()) == 2 and P.read_bytes() == orig)
ok("eigene laufende Sicherung wird nicht angeboten", L.orphaned_autosaves() == [])
w.view.undo() if hasattr(w.view, "undo") else w.model.undo()
ok("Rueckgaengig: Sicherung wieder weg", not w.is_dirty() and not w.autosave_now() and not files())
w.model.meta["description"] = "x"; w.autosave_now(); w.save_file(); ok("Speichern loescht Sicherung", not files()); orig = P.read_bytes()
# zweites Programm lebt noch / wird abgeschossen
p = crash("pfad", kill=False); ok("laufendes zweites Programm: nichts angeboten", len(files()) == 2 and not w.offer_recovery())
p.send_signal(signal.SIGKILL); p.wait()
answer(w, R.RejectRole); ok("nach SIGKILL angeboten, Spaeter behaelt sie", not w.offer_recovery() and len(seen) == 1 and any(f.endswith(".json") for f in files()))
ok("andere Datei per Doppelklick: keine Frage", not w.offer_recovery(str(OUT / "andere.lrp")))
answer(w, R.AcceptRole); r = w.offer_recovery(str(P))
ok("Wiederherstellen: Stand, Pfad, ungespeichert", r and len(w.model.components) == n0 - 1 and w.model.meta["description"] == "vor Absturz pfad" and w.path == str(P) and w.is_dirty())
ok(".lrp dabei unberuehrt, nur eigene Sicherung uebrig", P.read_bytes() == orig and [f for f in files() if f.endswith(".json")] == [w._autosave_file.name])
L.QSettings(*L.SETTINGS).setValue("ask_change_note", False); w.save_file(); ok("danach speichern: alles weg", "vor Absturz" in P.read_text() and not files())
crash("pfad"); o = subprocess.run([sys.executable, __file__, *sys.argv[1:3], str(OUT), "kind", "main"], capture_output=True, text=True, timeout=30).stdout
ok("echter Start ueber main(): " + o.strip()[-60:], f"MAIN {P} vor Absturz pfad True" in o)
answer(w, R.DestructiveRole); w.offer_recovery(); ok("aufgeraeumt", not files())
# nie gespeichert (Beispielkopie), Englisch, dann Löschen
crash("neu"); w.switch_language("en"); w = app._main_window
answer(w, R.AcceptRole); ok("nie gespeichertes Projekt: wieder da, ohne Pfad", w.offer_recovery() and w.path is None and w.suggest_name == "power_supply_5v.lrp" and "unexpectedly" in seen[0] and w.is_dirty())
w.switch_language("de"); w = app._main_window; ok("Sprachwechsel: Sicherung bleibt", w.is_dirty() and len([f for f in files() if f.endswith(".json")]) == 1)
w.confirm_discard = lambda: True; w.close(); ok("bewusst geschlossen: Sicherung weg", not files())
crash("pfad"); w = L.MainWindow(); time.sleep(1.1); os.utime(P); answer(w, R.DestructiveRole)
ok("Loeschen, Hinweis auf neuere Projektdatei", not w.offer_recovery() and "neuer" in seen[0] and not files())
L.autosave_dir().joinpath("kaputt.json").write_text('{"form'); ok("defekte Sicherung stoert nicht", not w.offer_recovery())
w.set_autosave_minutes(0); w.model.meta["description"] = "geaendert"; ok("Aus: keine Sicherung, Timer steht", w.is_dirty() and not w.autosave_now() and not w._autosave_timer.isActive() and len(files()) == 1)
w.set_autosave_minutes(5); ok("5 Minuten", w._autosave_timer.interval() == 300000)
L.autosave_dir = lambda: Path("/proc/x"); w._autosave_file = Path("/proc/x/y.json"); ok("Schreibfehler: nur Meldung", not w.autosave_now() and "fehlgeschlagen" in w.statusBar().currentMessage())
sys.stdout.flush(); os._exit(0)
