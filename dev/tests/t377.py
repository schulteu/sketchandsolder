"""Trennstellen verschwinden mit dem gelöschten IC, Ausschneiden nimmt sie mit. Aufruf: python3 t377.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, json, faulthandler
faulthandler.dump_traceback_later(60, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt377"); shutil.rmtree("/tmp/cfgt377", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtCore import Qt, QPointF
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t377"; os.makedirs(OUT, exist_ok=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a))
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
app = QApplication([]); w = L.MainWindow(); w.resize(1350, 850); w.show(); app.processEvents(); m, v = w.model, w.view
def new(kind="strip"):
    o = {"w": 100, "h": 80, "kind": kind, "strip_dir": "h", "pad_n": 2, "pad_gap": .8, "pad_ground": 0, "mount": False}
    m.components, m.wires, m.cuts = [], [], []; m.set_kind(o); m.reset(*L.board_grid(o), 100, 80); w._short_state = None; v.sel = None; v.set_tool("select"); v.commit()
def put(t, x, y, rot=0, val=""): c = v.make_comp(next(e for e in L.LIB if e[2] == t), x, y, rot, value=val); m.next_id += 1; m.components.append(c); v.commit(); app.processEvents(); return c
def menu(cs, at=None, word="verbunden"):
    v.sels = [("c", c["id"]) for c in cs]; v.cur = at or (0, 0); mn = v.context_menu(); return mn, [a for a in mn.actions() if word in a.text()]
bad = lambda: [(c["ref"], a, b) for c, a, b in L.find_pad_clashes(m)]
R, IC, D = "widerstand_0207_0_25_0_6_w_liegend", "opamp_ne5532_dip8", "ttl_7400_dip14"
def turn(t, x, y, axis=0):
    """Bauteil so gedreht setzen, dass sich die Pinreihen in Richtung axis gegenüberliegen."""
    for r in (0, 2):
        c = put(t, x, y, r)
        if L.pin_rows(c, axis): return c
        m.components.remove(c)
C = lambda: sorted(map(tuple, m.cuts)); S = lambda *cs: setattr(v, "sels", [("c", c["id"]) for c in cs])
def fresh(axis=0, x=12, y=9):
    """Neue Platine mit einem IC samt gesetzten Trennstellen. Rückgabe: Bauteil."""
    new(); c = turn(IC, x, y, axis); S(c); v.set_row_cuts(); said.clear(); return c
def drag(dx, dy, c, steps=1):
    """Ausgewähltes Bauteil c mit der Maus ziehen, in steps Zwischenschritten."""
    p = lambda x, y: v.mapFromScene(QPointF(x * L.G, y * L.G)); ps = L.comp_pins(c); x, y = sum(a for a, _b in ps) / len(ps), sum(b for _a, b in ps) / len(ps)
    x, y = round(x), round(y); QTest.mousePress(v.viewport(), Qt.LeftButton, Qt.NoModifier, p(x, y))
    for k in range(1, steps + 1): QTest.mouseMove(v.viewport(), p(x + dx * k / steps, y + dy * k / steps)); app.processEvents()
    QTest.mouseRelease(v.viewport(), Qt.LeftButton, Qt.NoModifier, p(x + dx, y + dy)); app.processEvents()
key = lambda k, n=1: [QTest.keyClick(v, k) for _ in range(n)]; plus = lambda cs, dx, dy: sorted((x + dx, y + dy) for x, y in cs)
wire = lambda a, b, layer="top": m.wires.append({"a": list(a), "b": list(b), "layer": layer, "color": "#d02020"}); said = []; v.message.connect(said.append)
c = fresh(); old = C(); m.cuts.append([2, 2]); v.commit(); s = m.dump(); hist = m.hi; key(Qt.Key_Right, 0); S(c); v.delete_selected()
ok("Löschen: eigene weg, fremde bleibt, mit Meldung", C() == [(2, 2)] and not m.components and "mit entfernt: 4" in said[-1], (C(), said[-1:])); v.undo(); ok("Rückgängig in einem Schritt", m.dump() == s and m.hi == hist)
c = fresh(); old = C(); m.cuts += [[q[0] + 5, q[1]] for q in old[:2]]; v.commit(); drag(5, 0, c); S(c); v.delete_selected(); ok("Vorher vorhandene am neuen Platz bleiben", C() == plus(old[:2], 5, 0), C())
c = fresh(); d = turn(D, 24, 16); S(d); v.set_row_cuts(); keep = [q for q in C() if q[0] > 18]; S(c); v.delete_selected(); ok("Trennstellen anderer ICs bleiben", C() == keep and len(keep) == 7, C()); S(d); v.delete_selected(); ok("Zweites IC: alles weg", not m.cuts)
def pair():
    """Fassung mit eingestecktem IC und Trennstellen. Rückgabe: (IC, Fassung)."""
    new(); c = turn(IC, 12, 9); f = turn("ic_socket_narrow", 20, 9); f.get("params", {}).update(n=8); p, q = min(L.comp_pins(c)), min(L.comp_pins(f)); f["x"] += p[0] - q[0]; f["y"] += p[1] - q[1]; S(c); v.set_row_cuts(); return c, f
c, f = pair(); S(c); v.delete_selected(); ok("IC weg, Fassung bleibt: Trennstellen bleiben", len(C()) == 4); S(f); v.delete_selected(); ok("Dann die Fassung: weg", not m.cuts)
c, f = pair(); c["own_cuts"] = []; v.commit(); S(f); v.delete_selected(); ok("Nur die Fassung weg: das IC behält die Trennstellen", len(C()) == 4 and not bad()); c, f = pair(); S(c, f); v.delete_selected(); ok("Beide zugleich: weg", not m.cuts)
r = put(R, 10, 10); m.cuts = [[11, 10]]; v.commit(); S(r); v.delete_selected(); ok("Widerstand: Trennstelle bleibt", C() == [(11, 10)])
# Ausschneiden, Kopieren
c = fresh(); old = C(); x0, y0 = min(L.comp_pins(c)); S(c); v.cut_selected(); ok("Ausgeschnitten", not m.cuts and not m.components); v.paste((x0 + 6, y0 + 3)); c = m.components[0]; ok("Eingefügt: Trennstellen wieder da", C() == plus(old, 6, 3) and not bad() and "own_cuts" not in c, (C(), c)); v.paste((x0, y0 + 12)); ok("Noch einmal eingefügt", len(C()) == 8 and not bad(), C())
c = fresh(); old = C(); S(c); v.copy_selected(); v.paste((20, 20)); ok("Kopie bringt keine mit", C() == old and "own_cuts" not in m.components[-1])
c = fresh(); S(c); v.cut_selected(); new("dot"); v.paste((8, 8)); ok("Auf Lochraster eingefügt: keine", not m.cuts and "own_cuts" not in m.components[0]); c = put(IC, 20, 9); m.cuts = [[21, 9]]; S(c); v.delete_selected(); ok("Lochraster löschen", len(m.components) == 1)
v.set_tool("delete"); c = None; new(); c = turn(IC, 12, 9); S(c); v.set_row_cuts(); v.set_tool("delete"); p = L.comp_pins(c)[0]; QTest.mouseClick(v.viewport(), Qt.LeftButton, Qt.NoModifier, v.mapFromScene(QPointF(p[0] * L.G, p[1] * L.G))); ok("Werkzeug Löschen", not m.cuts and not m.components)
ok("keine Fehler", not errs, errs); os._exit(0)
