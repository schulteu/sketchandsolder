"""Drahtbrücken und Lötbahnen in der Mitte anfassen und knicken, Knick weiterziehen, Alt = ganzer Draht.
Aufruf: python3 <Test>.py <Testkopie> new [Ausgabeordner]"""
import sys, os, json, shutil, faulthandler
faulthandler.dump_traceback_later(60, exit=True)
os.environ["QT_QPA_PLATFORM"] = "offscreen"; sys.path.insert(0, sys.argv[1])
os.environ["XDG_CONFIG_HOME"] = "/tmp/cfgbend"; shutil.rmtree("/tmp/cfgbend", ignore_errors=True)
import SketchAndSolder as L
from PySide6.QtCore import Qt, QEvent, QPointF
from PySide6.QtGui import QMouseEvent
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/tbend"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n)
app = QApplication([]); w = L.MainWindow(); w.resize(1300, 850); w.show(); app.processEvents(); m = w.model; v = w.view
def ev(t, x, y, b, mod=Qt.NoModifier):
    p = QPointF(v.mapFromScene(QPointF(x * L.G, y * L.G)))
    e = QMouseEvent(t, p, p, b if t != QEvent.MouseMove else Qt.NoButton, b, mod)
    {QEvent.MouseButtonPress: v.mousePressEvent, QEvent.MouseMove: v.mouseMoveEvent, QEvent.MouseButtonRelease: v.mouseReleaseEvent}[t](e)
def drag(*pts, mod=Qt.NoModifier, release=True):
    ev(QEvent.MouseButtonPress, *pts[0], Qt.LeftButton, mod)
    for p in pts[1:]: ev(QEvent.MouseMove, *p, Qt.LeftButton, mod)
    if release: ev(QEvent.MouseButtonRelease, *pts[-1], Qt.LeftButton, mod)
def ws(): return sorted((*x["a"], *x["b"], x["layer"]) for x in m.wires)
def start(*wires, comps=()):
    m.reset(m.cols, m.rows, m.w_mm, m.h_mm); v.sels = []; v.bent = []
    for a, b, lay in wires: m.wires.append({"a": list(a), "b": list(b), "color": "#d32f2f", "layer": lay})
    m.components += comps; m.next_id += len(comps); m.hist = [m.dump()]; m.hi = 0; v.refresh()
for lay in ("top", "bot"):
    start(((2, 5), (10, 5), lay)); drag((6, 5), (6, 6), (6, 8))
    ok(lay + ": Mitte ziehen knickt", ws() == [(2, 5, 6, 8, lay), (6, 8, 10, 5, lay)])
    ok(lay + ": ein Rueckgaengig-Schritt", len(m.hist) == 2); w.grab().save(f"{OUT}/{lay}.png")
    drag((6, 8), (7, 3)); ok(lay + ": Knick weiterziehen", ws() == [(2, 5, 7, 3, lay), (7, 3, 10, 5, lay)])
    drag((8.5, 4), (9, 8)); ok(lay + ": zweiter Knick", len(m.wires) == 3 and len(v.sels) == 3)
    drag((9, 8), (10, 5)); ok(lay + ": Knick aufs Ende = weg", ws() == [(2, 5, 7, 3, lay), (7, 3, 10, 5, lay)])
    drag((7, 3), (7, 5)); ok(lay + ": gerade gezogen = ein Draht", ws() == [(2, 5, 10, 5, lay)] and v.sels == [("w", 0)])
    v.undo(); v.undo(); v.undo(); v.undo(); v.undo(); ok(lay + ": Rueckgaengig bis Anfang", ws() == [(2, 5, 10, 5, lay)] and not m.can_undo())
start(((2, 5), (10, 5), "top")); drag((6, 5), (6, 8), (6, 5)); ok("hin und zurueck aendert nichts", len(m.wires) == 1 and len(m.hist) == 1)
drag((6, 5)); ok("Klick markiert nur", v.sels == [("w", 0)] and len(m.hist) == 1)
drag((6, 5), (6, 8), release=False); QTest.keyClick(v, Qt.Key_Escape); ev(QEvent.MouseButtonRelease, 6, 8, Qt.LeftButton); ok("Esc bricht ab", ws() == [(2, 5, 10, 5, "top")] and len(m.hist) == 1)
drag((6, 5), (6, 8), release=False); v.delete_selected(); ev(QEvent.MouseMove, 7, 8, Qt.LeftButton); ev(QEvent.MouseButtonRelease, 7, 8, Qt.LeftButton); ok("Entf beim Ziehen", not m.wires)
start(((2, 5), (10, 5), "top")); drag((6, 5), (7, 7), mod=Qt.AltModifier); ok("Alt verschiebt ganz", ws() == [(4, 7, 11, 7, "top")] or ws() == [(3, 7, 11, 7, "top")])
start(((2, 5), (6, 8), "bot"), ((6, 8), (10, 5), "bot")); drag((6, 8), (6, 9), mod=Qt.AltModifier); ok("Alt loest ein Ende", sorted(ws()) != [] and sum(x["a"] == [6, 9] or x["b"] == [6, 9] for x in m.wires) == 1)
start(((2, 5), (6, 8), "bot"), ((6, 8), (10, 5), "bot"), ((6, 8), (6, 12), "bot")); drag((6, 8), (7, 9)); ok("Abzweig mit 3 Bahnen: nur ein Ende", sum([7, 9] in (x["a"], x["b"]) for x in m.wires) == 1)
start(((2, 5), (10, 5), "top"), ((2, 9), (10, 9), "top")); v.sels = [("w", 0), ("w", 1)]; drag((6, 5), (6, 6)); ok("Mehrfachauswahl wandert ganz", ws() == [(2, 6, 10, 6, "top"), (2, 10, 10, 10, "top")])
v.group_selected(); v.sels = []; drag((6, 6), (6, 7)); ok("Gruppe wandert ganz", ws() == [(2, 7, 10, 7, "top"), (2, 11, 10, 11, "top")])
# Knick auf einen Bauteilpin und wieder weg; Netz stimmt; alte Datei/Speicherformat
r = next(t for t in L.LIB if len(L.comp_pins(v.make_comp(t, 6, 9, 0))) == 2); c = v.make_comp(r, 6, 9, 0); px, py = L.comp_pins(c)[0]
start(((2, 5), (10, 5), "bot"), comps=[c]); drag((6, 5), (px, py)); ok("Knick auf Pin", len(m.wires) == 2 and {(2, 5), (10, 5), (px, py)} <= L.compute_net(m, (2, 5))[0])
drag((px, py), (px, py - 2)); ok("Knick vom Pin wieder weg", all([px, py - 2] in (x["a"], x["b"]) for x in m.wires))
d = json.loads(m.dump()); ok("Dateiformat unveraendert", d["version"] == 3 and all(set(x) == {"a", "b", "color", "layer"} for x in d["wires"]))
v.delete_selected(); ok("Entf loescht beide Teile", not m.wires)
start(((2, 5), (10, 5), "bot")); w.view.mirror = True; v.fit(); v.refresh(); drag((6, 5), (6, 8)); ok("Loetseite gespiegelt", ws() == [(2, 5, 6, 8, "bot"), (6, 8, 10, 5, "bot")]); w.grab().save(f"{OUT}/loet.png")
drag((6, 8), (-9, 99)); ok("bleibt auf der Platine", all(0 <= p[0] < m.cols and 0 <= p[1] < m.rows for x in m.wires for p in (x["a"], x["b"])))
seen = []; w.switch_language("en"); w2 = app._main_window; v = w2.view; m = w2.model; v.message.connect(seen.append)
start(((2, 5), (10, 5), "top")); drag((6, 5), (6, 8)); drag((6, 8), (6, 5)); ok("Englisch", "Bend placed at hole (7, 9)" in seen and any(s.startswith("Bend removed") for s in seen))
L.QSettings(*L.SETTINGS).setValue("lang", "de"); sys.stdout.flush(); os._exit(0)
