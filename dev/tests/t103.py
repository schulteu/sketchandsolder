"""Lötseite: Klick unter einem Bauteil trifft die Lötbahn; Pins, Texte und Bestückungsseite wie bisher. Umschalten Lötseite per Menü.
Aufruf: python3 <Test>.py <Testkopie> new"""
import sys, os, shutil, faulthandler
faulthandler.dump_traceback_later(60, exit=True)
os.environ["QT_QPA_PLATFORM"] = "offscreen"; sys.path.insert(0, sys.argv[1])
os.environ["XDG_CONFIG_HOME"] = "/tmp/cfgprio"; shutil.rmtree("/tmp/cfgprio", ignore_errors=True)
import SketchAndSolder as L
from PySide6.QtCore import Qt, QEvent, QPointF
from PySide6.QtGui import QMouseEvent
from PySide6.QtWidgets import QApplication
def ok(n, c): print(("ok   " if c else "FAIL ") + n)
app = QApplication([]); w = L.MainWindow(); w.resize(1300, 850); w.show(); app.processEvents(); m = w.model; v = w.view
def drag(a, b):
    for t, q, bt, f in ((QEvent.MouseButtonPress, a, Qt.LeftButton, v.mousePressEvent), (QEvent.MouseMove, b, Qt.NoButton, v.mouseMoveEvent), (QEvent.MouseButtonRelease, b, Qt.LeftButton, v.mouseReleaseEvent)):
        p = QPointF(v.mapFromScene(QPointF(q[0] * L.G, q[1] * L.G))); f(QMouseEvent(t, p, p, bt, Qt.LeftButton, Qt.NoModifier))
def toggle(on):
    w.mirror_act.trigger(); app.processEvents(); return w.mirror_act.isChecked() == v.mirror == (v.transform().m11() < 0) == on
t = next(t for t in L.LIB if t[2].startswith("ic") or "DIP" in t[0]); c = v.make_comp(t, 10, 10, 0)
pins = L.comp_pins(c); x0, y0, x1, y1 = L.comp_bbox(c); cx, cy = (min(p[0] for p in pins) + max(p[0] for p in pins)) / 2, (min(p[1] for p in pins) + max(p[1] for p in pins)) / 2
gx = int(cx); m.components.append(c); m.next_id += 1
Y = next(y for y in range(int(y0), int(y1) + 1) if v.hit_comp(c, gx + .5, y) and not any(abs(p[1] - y) < 1 and abs(p[0] - gx) < 1.5 for p in pins))
m.wires.append({"a": [gx - 6, Y], "b": [gx + 7, Y], "color": "#d32f2f", "layer": "bot"}); m.wires.append({"a": [gx - 6, Y + 8], "b": [gx + 7, Y + 8], "color": "#d32f2f", "layer": "top"}); v.commit()
q = (gx + .5, Y); C, W = ("c", c["id"]), ("w", 0)
ok("Bestueckungsseite: Bauteil", v.hit(*q) == C); ok("Umschalten an", toggle(True)); ok("Loetseite: Bahn", v.hit(*q) == W)
ok("Pin bleibt Bauteil", all(v.hit(*p) == C for p in pins)); ok("neben der Bahn: Bauteil", v.hit(q[0], Y + .45) == C or not v.hit_comp(c, q[0], Y + .45))
drag((gx + 1, Y), (gx + 1, Y + 5)); ok("unter dem Bauteil knicken", len(m.wires) == 3 and [gx + 1, Y + 5] in (m.wires[0]["b"],) and (c["x"], c["y"]) == (10, 10)); v.undo()
v = w.view; m.wires[0]["b"] = [gx, Y]; v.sels = []; ok("Bahnende unter Bauteil greifbar", v.wire_end_at(gx, Y) == (0, "b"))
ok("Umschalten aus", toggle(False)); ok("Bestueckungsseite: Ende verdeckt", v.wire_end_at(gx, Y) is None)
for f in ("power_supply_5v.lrp",):
    w.load_project(os.path.join(sys.argv[1], "examples", f), quiet=True); ok("Umschalten mit Projekt " + f, all(toggle(b) for b in (True, False, True, False)))
sys.stdout.flush(); os._exit(0)
