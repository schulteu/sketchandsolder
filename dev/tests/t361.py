"""Kleine SMD-Teile rasten auf der Pad-Platine ein: SOT-23 auf einer Kreuzung, Teile mit zwei Pins über einem Trennspalt. Aufruf: python3 t361.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, math, faulthandler
faulthandler.dump_traceback_later(90, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt361"); shutil.rmtree("/tmp/cfgt361", ignore_errors=True); sys.path.insert(0, sys.argv[1])
OUT = sys.argv[3] if len(sys.argv) > 3 else None
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a))
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt, QPoint, QPointF
from PySide6.QtTest import QTest
app = QApplication([]); w = L.MainWindow(); w.resize(1500, 950); w.show(); app.processEvents(); m, v = w.model, w.view
def new(kind="pad", n=2, W=100, H=70, **k):
    o = {"w": W, "h": H, "kind": kind, "strip_dir": "h", "pad_n": n, "pad_gap": .8, **k}; m.components, m.wires = [], []; m.set_kind(o); m.reset(*L.board_grid(o), W, H); m.commit(); v.sel = None; v.refresh(); v.fit(); app.processEvents()
def pick(t, rot=0): v.set_template(next(i for i, x in enumerate(L.LIB) if x[2] == t)); v.tpl_rot = rot
def spot(x, y): return v.mapFromScene(QPointF(x * L.G, y * L.G))
def click(x, y):
    """Mit der Maus auf die Rasterstelle x/y fahren und klicken. Rückgabe: (Vorschau, gesetztes Bauteil, Mausposition im Raster)."""
    q = spot(x, y); QTest.mouseMove(v.viewport(), q); QTest.qWait(1); fx, fy, gx, gy = v.to_grid(q)
    v.cur, v.cur_at = (gx, gy), (fx, fy); pre = v.comp_to_place(gx, gy, real=False); n = len(m.components)
    QTest.mouseClick(v.viewport(), Qt.LeftButton, Qt.NoModifier, q)
    return pre, m.components[-1] if len(m.components) > n else None, (fx, fy)
def hover(x, y):
    """Wie click, aber ohne Klick: das Bauteil kommt aus derselben Funktion, die auch der Klick benutzt."""
    at = tuple(v.mapToScene(spot(x, y)).toTuple()); at = at[0] / L.G, at[1] / L.G; v.cur_at = at
    c = v.comp_to_place(round(at[0]), round(at[1]), real=False); return c, c, at
mid = lambda c: [(min(q) + max(q)) / 2 for q in zip(*L.comp_pins(c))]
own = lambda c: len({m.pad_at(p) for p in L.comp_pins(c)} - {None}) == len(L.comp_pins(c))
for n in (1, 2, 3, 4):
    bad = []
    for rot in range(8):
        new(n=n); pick("smd_bc846_7_8", rot)
        for dx in range(n + 1):
            for dy in range(n + 1):
                pre, c, at = click(9 + dx + .2, 9 + dy - .3) if dx == rot % (n + 1) and dy == n // 2 else hover(9 + dx + .2, 9 + dy - .3); d = math.dist(mid(c), at) if c else None
                if not c or not own(c) or L.comp_pins(pre) != L.comp_pins(c) or d > n / 2 * math.sqrt(2) + (.8 if n == 1 else .75): bad.append((rot, dx, dy, c and L.comp_pins(c), d))
                m.components = []
    ok(f"{n} Punkte je Pad: aus jeder Lage und Drehung eigene Pads, nahe der Maus, wie in der Vorschau", not bad, bad[:3])
new(); types = [x[2] for x in L.LIB if x[2].startswith("smd_") and "sot" in (x[0] + x[2]).lower() and len(L.geometry(v.make_comp(x, 5, 5, 0))[0]) == 3]
bad = []
for t in types:
    pick(t); c = click(9, 9)[1]; bad += [] if c and own(c) and not L.find_pad_clashes(m) else [t]; m.components = []
ok(f"Alle {len(types)} Typen im SOT-23 rasten ein", len(types) >= 15 and not bad, (types, bad))
new(); pick("smd_bc846_7_8"); v.mirror_sel(); c = click(9, 9)[1]; ok("Gespiegelt rastet ein", c and own(c), c)
new(); bad = []
for x, y in ((0, 0), (m.cols - 1, 0), (0, m.rows - 1), (m.cols - 1, m.rows - 1)):
    pick("smd_bc846_7_8"); c = click(x, y)[1]; bad += [] if c and own(c) and m.pins_inside(c) else [(x, y)]
ok("In den Platinenecken auf der Platine", not bad, bad)
m.undo(); ok("Ein Klick ist ein Schritt in der Rückgängig-Liste", len(m.components) == 3, len(m.components))
# Was nicht einrasten darf
def stays(t, name, **k):
    new(**k); bad = []
    for x in (8, 9):
        for y in (8, 9):
            pick(t); c = click(x, y)[1]; bad += [] if c and (c["x"], c["y"]) == (x, y) else [(x, y, c and (c["x"], c["y"]))]
    ok(name, not bad, bad)
stays("smd_bc846_7_8", "Lochraster unverändert", kind="dot"); stays("smd_bc846_7_8", "Streifenraster unverändert", kind="strip")
stays("smd_resistor_0805", "SMD-Widerstand auf Lochraster unverändert", kind="dot")
stays(next(x[2] for x in L.LIB if x[0].startswith("BC546")), "Bedrahteter Transistor unverändert")
reg = next(x[2] for x in L.LIB if "DPAK" in x[0]); new(); c = v.make_comp(next(x for x in L.LIB if x[2] == reg), 9, 9, 0); ok("DPAK-Regler unverändert", L.pad_shift(m, c, (9, 9)) == (0, 0))
# Massefläche: nur einrasten, wo jedes Beinchen getrennt liegt, sonst an der Maus bleiben
grounds = [k for k in (3, 4) ]; res = []
for g in grounds:
    try: new(n=2, pad_ground=g)
    except Exception as ex: res.append(repr(ex)); continue
    for x in range(7, 11):
        pick("smd_bc846_7_8"); c = click(x, 9)[1]
        if not c or not (own(c) or (c["x"], c["y"]) == (x, 9)): res.append((g, x, c))
ok("Pad-Platine mit Massefläche: passt oder bleibt an der Maus", bool(m.ground) and len(grounds) == 2 and not res, (m.ground, res))
new(); pick("smd_bc846_7_8"); c = click(9, 9)[1]; v.set_tool("select"); v.sels = [("c", c["id"])]; x = c["x"]; QTest.keyClick(v, Qt.Key_Right)
ok("Pfeiltaste schiebt danach frei um einen Rasterpunkt", m.components[0]["x"] == x + 1, m.components[0])
# Verschieben mit der Maus
from PySide6.QtGui import QMouseEvent
from PySide6.QtCore import QEvent
def mouse(kind, x, y, held=True):
    q = QPointF(spot(x, y)); b = Qt.NoButton if kind == QEvent.MouseMove else Qt.LeftButton
    ev = QMouseEvent(kind, q, v.viewport().mapToGlobal(q), b, Qt.LeftButton if held else Qt.NoButton, Qt.NoModifier)
    {QEvent.MouseButtonPress: v.mousePressEvent, QEvent.MouseMove: v.mouseMoveEvent, QEvent.MouseButtonRelease: v.mouseReleaseEvent}[kind](ev)
def drag(c, tx, ty, steps=6):
    """Bauteil c an der Mitte greifen und um tx/ty ziehen. Rückgabe: Lagen unterwegs, auf denen es nicht passte."""
    x, y = mid(c); bad = []; mouse(QEvent.MouseButtonPress, x, y)
    for i in range(1, steps + 1):
        mouse(QEvent.MouseMove, x + tx * i / steps, y + ty * i / steps)
        if not own(c) and (c["x"], c["y"]) != start: bad.append((i, c["x"], c["y"]))
    mouse(QEvent.MouseButtonRelease, x + tx, y + ty, False); return bad
for n in (1, 2, 3, 4):
    bad = []
    for tx, ty in ((1.2, 0), (-1.2, 0), (0, 1.2), (0, -1.2), (5.3, 3.4), (-3.3, 2.6)):
        new(n=n); pick("smd_bc846_7_8"); c = click(9, 9)[1]; v.set_tool("select"); start = c["x"], c["y"]; a = mid(c); way = drag(c, tx, ty); c = m.components[0]; b = mid(c)
        if way or not own(c) or math.dist(b, (a[0] + tx, a[1] + ty)) > n / 2 * math.sqrt(2) + .8: bad.append((tx, ty, a, b, way))
    ok(f"{n} Punkte je Pad: Ziehen mit der Maus rastet auch unterwegs ein", not bad, bad[:3])
new(); pick("smd_bc846_7_8"); c = click(9, 9)[1]; v.set_tool("select"); a = mid(c); start = c["x"], c["y"]; drag(c, 1.2, 0); r1 = mid(m.components[0]); m.undo(); c = m.components[0]; back = mid(c); drag(c, -1.2, 0)
ok("Nach rechts und links gleich weit, ein Schritt zurück", (r1[0] - a[0], mid(m.components[0])[0] - a[0], back) == (2, -2, a), (r1, a, back, mid(m.components[0])))
new(); pick("smd_bc846_7_8"); c = click(9, 9)[1]; v.set_tool("select"); v.sels = [("c", c["id"])]; QTest.keyClick(v, Qt.Key_Right); c = m.components[0]; at = c["x"], c["y"]; start = at; drag(c, .2, .1, 2)
ok("Mit Pfeiltaste frei gestellt: bloßes Anklicken bewegt nichts", (c["x"], c["y"]) == at and not own(c), c)
drag(c, 1.1, 0); ok("Danach mit der Maus gezogen: rastet wieder ein", own(m.components[0]), m.components[0])
# Drehen
for n in (2, 3, 4):
    bad = []
    for mir in (0, 1):
        for s in (1, 2, -2):
            new(n=n); pick("smd_bc846_7_8"); v.tpl_mir = bool(mir); c = click(9, 9)[1]; v.set_tool("select"); v.sels = [("c", c["id"])]; a, p0 = mid(c), L.comp_pins(c)
            for i in range(8):
                v.rotate(s); c = m.components[0]
                if not own(c) or mid(c) != a: bad.append((mir, s, i, mid(c), a))
            if L.comp_pins(c) != p0: bad.append("nicht zurück")
    ok(f"{n} Punkte je Pad: Drehen bleibt auf der Kreuzung, volle Drehung wie vorher", not bad, bad[:3])
new(); pick("smd_bc846_7_8"); c = click(0, 0)[1]; v.set_tool("select"); v.sels = [("c", c["id"])]; [v.rotate(2) for _ in range(3)]; ok("Drehen in der Ecke", own(m.components[0]) and m.components[0]["rot"] == 6, m.components[0])
def free(name, t="smd_bc846_7_8", **k):
    """Bauteil t auf einer Platine k ziehen und drehen: genau um den Mausweg, gedreht um Pin 1."""
    new(**k); pick(t); c = click(9, 9)[1]; v.set_tool("select"); a = c["x"], c["y"]; global start; start = a; v.sels = [("c", c["id"])]
    v.drag = {"orig": v.snapshot_sel(), "cur": (0, 0)}; v.apply_move(1, 0, (1.1, 0)); v.drag = None; b = c["x"], c["y"]; m.commit(); v.rotate(2); d = m.components[0]["x"], m.components[0]["y"]
    ok(name, b == (a[0] + 1, a[1]) == d, (a, b, d))
free("Lochraster: Verschieben und Drehen wie bisher", kind="dot"); free("SMD-Widerstand auf Lochraster wie bisher", "smd_resistor_0805", kind="dot"); free("Pad-Platine mit Massefläche: wie bisher", pad_ground=4)
new(); pick("smd_bc846_7_8"); click(9, 9); click(15, 9); v.set_tool("select"); v.sels = [("c", q["id"]) for q in m.components]; a = [(q["x"], q["y"]) for q in m.components]
v.drag = {"orig": v.snapshot_sel(), "cur": (0, 0)}; v.apply_move(1, 0, (1, 0)); v.drag = None; ok("Mehrere Teile zusammen: Abstand bleibt, kein Einrasten", [(q["x"] - 1, q["y"]) for q in m.components] == a, a)
# Zwei Pins: über den nächsten Trennspalt
two = [x[2] for x in L.LIB if L.DEFS[x[2]].get("smd") and len(L.geometry(v.make_comp(x, 5, 5, 0))[0]) == 2]; new(); bad = []
for t in two:
    pick(t); c = click(8, 9)[1]; bad += [] if c and own(c) and (c["y"] == 9) else [(t, c and L.comp_pins(c))]; m.components = []
ok(f"Alle {len(two)} SMD-Typen mit zwei Pins rasten ein", len(two) >= 11 and not bad, (two, bad))
for n in (2, 3, 4):
    bad = []; new(n=n)
    for rot in range(8):
        pick("smd_resistor_1206", rot)
        for dx in range(n):
            for dy in range(n):
                c, _, at = hover(9 + dx + .2, 9 + dy - .3); d = math.dist(mid(c), at)
                if not own(c) or d > n / 2 + .75: bad.append((rot, dx, dy, L.comp_pins(c), d))
    for tx, ty in ((1.2, 0), (-1.2, 0), (0, 1.2), (5.3, 3.4)):
        new(n=n); pick("smd_resistor_0805"); c = click(9, 9)[1]; v.set_tool("select"); start = c["x"], c["y"]; a = mid(c); way = drag(c, tx, ty); c = m.components[0]
        if way or not own(c) or math.dist(mid(c), (a[0] + tx, a[1] + ty)) > n / 2 + .8 or not tx and c["y"] != start[1] + 1: bad.append(("ziehen", tx, ty, a, mid(c), way))
    ok(f"{n} Punkte je Pad: Widerstand rastet beim Setzen und Ziehen ein, am Spalt entlang frei", not bad, bad[:3])
    bad = []
    for y in range(9, 9 + n):
        for s in (1, 2, -2):
            new(n=n); pick("smd_resistor_0805"); c = click(9, y)[1]; v.set_tool("select"); v.sels = [("c", c["id"])]; a, p0 = mid(c), L.comp_pins(c)
            for i in range(8):
                v.rotate(s); c = m.components[0]
                if not own(c) or math.dist(mid(c), a) > n + 1 or c["rot"] != (i + 1) * s % 8: bad.append((y, s, i, mid(c), a, c["rot"]))
            if L.comp_pins(c) != p0: bad.append((y, s, "nicht zurück", p0, L.comp_pins(c)))
    ok(f"{n} Punkte je Pad: Widerstand passt nach jeder Drehung, volle Drehung wie vorher", not bad, bad[:3])
bad = []
for g in (3, 4):
    new(pad_ground=g)
    for x in range(7, 11):
        for y in range(7, 11): pick("smd_resistor_0805"); c = hover(x, y)[0]; bad += [] if own(c) else [(g, x, y, L.comp_pins(c))]
ok("Mit Massefläche: Widerstand liegt immer zwischen Insel und Masse", not bad, bad[:3])
new(); pick("smd_resistor_0805"); c = click(8, 9)[1]; v.set_tool("select"); v.sels = [("c", c["id"])]; x = c["x"]; QTest.keyClick(v, Qt.Key_Right); ok("Widerstand mit Pfeiltaste frei", m.components[0]["x"] == x + 1)
if OUT:
    new(W=60, H=40); [(pick("smd_bc846_7_8", r), click(4 + 5 * i, 6), pick(("smd_resistor_0805", "smd_capacitor_1206", "smd_1n4148w", "smd_ss12_14")[i], r), click(4 + 5 * i, 11)) for i, r in enumerate((0, 2, 4, 6))]; v.set_tool("select"); v.sels = []; v.refresh(); app.processEvents(); v.grab().save(OUT + "/einrasten.png")
ok("Keine Ausnahme", not errs, errs)
sys.stdout.flush(); os._exit(0)
