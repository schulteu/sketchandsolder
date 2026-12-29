"""Hinweis vor dem Drucken nennt Pins auf demselben Streifen oder Pad: Text, Knöpfe, Wiederholung, DE/EN. Aufruf: python3 t372.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, faulthandler
faulthandler.dump_traceback_later(60, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt372"); shutil.rmtree("/tmp/cfgt372", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtCore import Qt, QTimer
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QMessageBox
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t372"; os.makedirs(OUT, exist_ok=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a))
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
app = QApplication([]); w = L.MainWindow(); w.resize(1350, 850); w.show(); app.processEvents(); m, v = w.model, w.view; seen = []; opts = []
def run(press, fn=None):
    """Druckvorschau (oder fn) aufrufen und im Hinweis den Knopf press drücken (None = Esc). Rückgabe: (Hinweis kam, Druckoptionen kamen)."""
    seen.clear(); opts.clear(); w.ask_print_options = lambda: opts.append(1)
    def click():
        b = app.activeModalWidget()
        if isinstance(b, QMessageBox):
            seen.append(b.text()); b.grab().save(f"{OUT}/hinweis_{L.LANG}_{len(b.text())}.png")
            if press is None: QTest.keyClick(b, Qt.Key_Escape)
            else: next(x for x in b.buttons() if x.text() == press).click()
    QTimer.singleShot(50, click); (fn or w.print_preview)(); QTest.qWait(80); return bool(seen), bool(opts)
def new(kind="strip", ground=0):
    o = {"w": 100, "h": 80, "kind": kind, "strip_dir": "h", "pad_n": 2, "pad_gap": .8 if not ground else .5, "pad_ground": ground, "mount": False}
    m.components, m.wires, m.cuts = [], [], []; m.set_kind(o); m.reset(*L.board_grid(o), 100, 80); w._short_state = None; v.sel = None; v.set_tool("select"); v.commit()
def put(t, x, y, rot=0, val=""): c = v.make_comp(next(e for e in L.LIB if e[2] == t), x, y, rot, value=val); m.next_id += 1; m.components.append(c); v.commit(); app.processEvents(); return c
def free():
    """Alle offenen Pins als absichtlich frei kennzeichnen, damit nur die Meldung über Streifen und Pads bleibt."""
    for cid, k in list(v.open_pins[0]): m.comp(cid).setdefault("free", []).append(k)
    v.commit(); app.processEvents()
GO, SHOW = "Trotzdem fortfahren", "Auf der Platine zeigen"; R, T = "widerstand_0207_0_25_0_6_w_liegend", "bc546_7_8_npn"
new(); c = put(R, 10, 10, val="1k"); free(); ok("Vorbereitung: keine offenen Pins", not v.open_pins[0], v.open_pins[0])
ok("Streifen: Hinweis, Esc bricht ab", run(None) == (True, False) and "auf demselben Streifen" in seen[0] and "Bitte prüfe" in seen[0] and "Offene" not in seen[0], seen)
v.sels = []; ok("Zeigen wählt das Bauteil und druckt nicht", run(SHOW, w.export_pdf) == (True, False) and v.sels == [("c", c["id"])] and not v.show_open)
ok("Trotzdem: Druckoptionen kommen", run(GO) == (True, True)); ok("Gleicher Stand: kein zweiter Hinweis", run(GO, w.export_pdf) == (False, True))
a, b = L.comp_pins(c); m.cuts = [[(a[0] + b[0]) // 2, a[1]]]; v.commit(); ok("Mit Trennstelle: kein Hinweis", run(GO) == (False, True), seen)
m.cuts = []; put(T, 12, 14); ok("Mit offenen Pins oder ohne: Streifen genannt", run(None)[0] and seen[0].count("demselben Streifen") == 3, seen)
[put(R, 10, y) for y in range(20, 24)]; ok("Viele: fünf Zeilen und Rest", run(None)[0] and seen[0].count("demselben Streifen") == 5 and "und 2 weitere" in seen[0], seen)
new("pad"); c = put(R, 4, 4); L.pull_lead(c, 1, (5, 5)); L.pull_lead(c, 0, (4, 4)); v.commit(); free(); ok("Pad-Platine: auf demselben Pad", run(None)[0] and "auf demselben Pad" in seen[0], (seen, L.comp_pins(c)))
new("pad", 4); g = [(x, y) for x in range(8, 14) for y in range(8, 14) if m.pad_at((x, y)) == L.GROUND]; c = put(R, 10, 10); L.pull_lead(c, 0, g[0]); L.pull_lead(c, 1, g[-1]); v.commit(); ok("Beide auf Masse", run(None)[0] and "beide auf der Massefläche" in seen[0], seen)
new("dot"); c = put(R, 10, 10); free(); ok("Lochraster: kein Hinweis", run(GO) == (False, True), seen)
new(); put(R, 10, 10); s = m.dump(); w.switch_language("en"); w = app._main_window; m, v = w.model, w.view; app.processEvents(); ok("Englisch", run("Continue anyway") == (True, True) and "Please check the board" in seen[0] and "on the same strip" in seen[0], seen)
L.QSettings(*L.SETTINGS).setValue("lang", "de"); ok("keine Fehler", not errs, errs); os._exit(0)
