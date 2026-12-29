"""Kondensatoren mit Schaltzeichen: keine Linie von Pin zu Pin, Lücke zwischen den Platten, Elko gepolt.
Aufruf: python3 t98.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, math, faulthandler
faulthandler.dump_traceback_later(60, exit=True)
os.environ["QT_QPA_PLATFORM"] = "offscreen"; sys.path.insert(0, sys.argv[1])
os.environ["XDG_CONFIG_HOME"] = "/tmp/cfg98"; shutil.rmtree("/tmp/cfg98", ignore_errors=True)
import SketchAndSolder as L
from PySide6.QtCore import QRectF
from PySide6.QtGui import QImage, QPainter
from PySide6.QtWidgets import QApplication
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t98"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n)
app = QApplication([]); w = L.MainWindow(); w.show(); m = w.model; v = w.view

def along(c):
    """(Bereiche der leitenden Teile längs der Pinachse) eines Bauteils."""
    (x0, y0), (x1, y1) = L.comp_pins_exact(c); n = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / n, (y1 - y0) / n
    r = []
    for s in L.comp_shapes(c):
        pts = s[1] if s[0] == "sym" else [(s[1], s[2]), (s[3], s[4])] if s[0] == "line" else None
        if pts:
            a = [(x - x0) * ux + (y - y0) * uy for x, y in pts]; r.append((min(a), max(a)))
    return n, sorted(r)
def gap(c):
    """Breite der größten Lücke zwischen den Pins, 0 = Kurzschlusslinie."""
    n, r = along(c); end = 0; g = 0
    for a, b in r:
        g = max(g, a - end); end = max(end, b)
    return g
caps = [t for t in L.LIB if L.category_of(t[2]) == "Capacitors"]
print(len(caps), "Kondensatoren in der Bibliothek")
bad = []
for t in caps:
    ps = [t[3] if len(t) > 3 and isinstance(t[3], dict) else {}]
    for rot in range(8):
        for mir in (False, True):
            c = v.make_comp(t, 10, 10, rot, real=False, mir=mir)
            for span in ((1, 2, 5, 10) if "span" in L.DEFS[t[2]]["params"] else (None,)):
                if span: c["p"] = dict(c["p"], span=span)
                if gap(c) < 0.17: bad.append((t[0], rot, mir, span, gap(c)))
ok("Luecke in jeder Lage und Groesse", not bad and caps); print(bad[:5])
sym = lambda tid: [s for s in L.geometry({"type": tid, "p": {}})[1] if s[0] == "sym"]
ok("Folie/Keramik ungepolt: zwei gefuellte Platten", all([s[5] for s in sym(t)] == [False, False, True, True] for t in ("cap", "folienkondensator_wima")))
ok("Elko: Plus offen, Minus gefuellt", all([s[5] for s in sym(t)] == [False, False, False, True] for t in ("elko", "elko_radial")))
ok("Elko: genau ein Plus", all(sum(s[0] == "text" and s[3] == "+" for s in L.geometry({"type": t, "p": {}})[1]) == 1 for t in ("elko", "elko_radial")))
others = [t for t in L.DEFS if L.category_of(t) not in ("Capacitors", "Diodes", "Crystals") and L.symbol_kind(t) not in ("coil", "bead") and any(s[0] == "sym" for s in L.geometry({"type": t, "p": {}})[1])]
ok("Andere Bauteile unveraendert", not others)
L.register_def({"id": "x_none", "name": "x", "prefix": "C", "pins": [[0, 0], [2, 0]], "symbol": "none"}, hidden=True)
L.register_def({"id": "x_rev", "name": "x", "prefix": "C", "pins": [[0, 0], [0, 3]], "pin_names": ["-", "+"]}, hidden=True)
L.register_def(dict(L.BUILTIN[2], id="x_own", name="Eigener C, radial", own_type="x", category="Capacitors"), hidden=True)
ok("symbol none", not sym("x_none")); r = sym("x_rev")
ok("Pinfolge -/+: offene Platte bei +", r[2][5] is False and min(p[1] for p in r[2][1]) > 1.5)
ok("Eigener Typ (alte Kopie) ohne Strich", sym("x_own") and not any(s[0] == "line" for s in L.geometry({"type": "x_own", "p": {}})[1]))
w.load_project(os.path.join(sys.argv[1], "examples/power_supply_5v.lrp")); m = w.model
ok("Altes Projekt", all(gap(c) > 0.17 for c in m.components if L.category_of(c["type"]) == "Capacitors"))
m.reset(L.holes_for(130), L.holes_for(80), 130, 80)
def put(tid, x, y, rot=0, val="", **p):
    t = next(t for t in L.LIB if t[2] == tid); c = v.make_comp(t, x, y, rot, value=val); c["p"].update(p); m.next_id += 1; m.components.append(c)
for i, sp in enumerate((1, 2, 3, 5)):
    put("cap", (2, 6, 11, 17)[i], 3, val="100 nF", span=sp); put("elko", (2, 6, 11, 17)[i], 7, val="10 µF", span=sp if sp < 5 else 4)
for i, (f, d) in enumerate(((25, 63), (50, 100), (75, 160), (100, 220))): put("elko_radial", (2, 7, 14, 24)[i], 14, val="47 µF", f=f, d=d)
for i, (f, l, b) in enumerate(((25, 46, 30), (50, 72, 40), (100, 130, 50), (150, 180, 60))): put("folienkondensator_wima", (26, 30, 35, 41)[i], 3, val="1 µF", f=f, l=l, w=b)
for i in range(4): put("elko_radial", 34 + 4 * i, 9, 2 * i + (i == 3), val="22 µF"); put("cap", 38 + 3 * i, 14, i, val="1 nF")
m.wires.append({"a": [2, 5], "b": [22, 5], "color": "#c0392b", "layer": "bot"})
def shot(name, mirror=False, plain=False):
    v.mirror = mirror; v.scene_.plain = plain; v.refresh()
    r = QRectF(-20, -20, m.cols * L.G + 40, 22 * L.G); im = QImage(int(r.width() * 1.6), int(r.height() * 1.6), QImage.Format_RGB32); im.fill(0xffffffff)
    p = QPainter(im); p.setRenderHint(QPainter.Antialiasing); v.scene_.render(p, QRectF(im.rect()), r); p.end()
    (im.mirrored(True, False) if mirror else im).save(f"{OUT}/{name}.png")
shot("oben"); shot("loet", mirror=True); shot("sparen", plain=True)
sys.stdout.flush(); os._exit(0)
