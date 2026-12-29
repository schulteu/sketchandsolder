"""Warnung: Massefläche auf der Lötseite berührt benutztes Kupfer. Aufruf: python3 t181.py <Testkopie> new [Bilddatei]"""
import sys, os, shutil, faulthandler
faulthandler.dump_traceback_later(60, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt181"); shutil.rmtree("/tmp/cfgt181", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QCheckBox
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a))
app = QApplication([]); L.set_lang("de"); L.init_library(); w = L.MainWindow(); w.resize(1350, 860); w.show(); m, v = w.model, w.view
conn = next(t for t in L.LIB if t[2] == L.CONN_ID)
def board(kind="dot"): m.reset(L.holes_for(80), L.holes_for(60), 80, 60); m.kind, m.strip_dir = kind, "h"; m.hist = [m.dump()]; m.hi = 0; v.sel = None; v.set_mirror(True); v.fit()
def pin(x, y, t): m.components.append(v.make_comp(conn, x, y, 0, value=t)); m.next_id += 1
def plane(a, b, sold=(), layer="bot"): p = L.new_sheet("plane", a, b, "cu", layer); L.set_joints(p, sold); m.wires.append(p); return p
def wire(a, b, layer="bot"): m.wires.append({"a": list(a), "b": list(b), "color": "#e63946", "layer": layer})
def spots(): v.commit(); app.processEvents(); return {p for _i, p in L.find_sheet_copper(m)}
board(); p = plane((5, 5), (15, 12)); ok("Leere Lötaugen stören nicht", not spots() and not w.sheet_warn.isVisible())
pin(8, 8, "+12 V"); ok("Pin unter dem Blech", spots() == {(8, 8)} and w.sheet_warn.isVisible() and "(1)" in w.sheet_warn.text())
L.set_joints(p, [(8, 8)]); ok("Verlötet: keine Warnung", not spots() and not w.sheet_warn.isVisible()); L.set_joints(p, [])
wire((8, 8), (8, 20)); ok("Lötbahn unter dem Blech", spots() == {(8, y) for y in range(8, 13)}); pin(8, 20, "GND"); ok("Über die Bahn woanders verlötet zählt", (L.set_joints(p, [(8, 10)]), spots())[1] == set()); L.set_joints(p, [])
wire((2, 2), (12, 6), "top"); ok("Drahtende von oben", (12, 6) in spots() and (2, 2) not in spots())
p["layer"] = "top"; ok("Bestückungsseite: kein Kupfer", not spots()); p["layer"] = "bot"
spots()
if len(sys.argv) > 3: w.sheet_warn.click(); app.processEvents(); w.grab().save(sys.argv[3])
w.sheet_warn.click(); ok("Knopf wählt die Fläche", v.sels == [("w", 0)]); cb = next(c for c in w.findChildren(QCheckBox) if c.text() == "Isoliert aufgelegt"); cb.click(); app.processEvents(); ok("Isoliert: Warnung weg, gespeichert", p.get("iso") is True and not w.sheet_warn.isVisible() and '"iso": true' in m.dump())
w.undo(); app.processEvents(); ok("Rückgängig: Warnung zurück", w.sheet_warn.isVisible() and "iso" not in m.wires[0])
board("strip"); plane((5, 5), (8, 6)); pin(20, 5, "+5 V"); ok("Streifen mit Pin außerhalb", spots() == {(x, 5) for x in range(5, 9)}); m.cuts = [[12, 5]]; ok("Trennstelle dazwischen", not spots())
board("pad"); plane((0, 0), (6, 6)); pin(2, 2, "GND"); ok("Pad-Platine ausgenommen", not spots())
L.set_lang("en"); e = L.MainWindow(m); board(); plane((5, 5), (9, 9)); pin(6, 6, "GND"); e.view.commit(); ok("EN", "Ground sheet touches copper (1)" in e.sheet_warn.text(), e.sheet_warn.text())
ok("keine Fehler", not errs); os._exit(0)
