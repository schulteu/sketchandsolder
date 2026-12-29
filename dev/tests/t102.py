"""Dioden und LEDs mit Schaltzeichen: Dreieck zeigt zur Kathode, keine Linie von Pin zu Pin, LED mit Lichtpfeilen.
Aufruf: python3 t102.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, math, faulthandler
faulthandler.dump_traceback_later(60, exit=True)
os.environ["QT_QPA_PLATFORM"] = "offscreen"; sys.path.insert(0, sys.argv[1])
os.environ["XDG_CONFIG_HOME"] = "/tmp/cfg102"; shutil.rmtree("/tmp/cfg102", ignore_errors=True)
import SketchAndSolder as L
from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QImage, QPainter
from PySide6.QtWidgets import QApplication
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t102"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n)
app = QApplication([]); w = L.MainWindow(); w.show(); m = w.model; v = w.view
dio = [t for t in L.LIB if L.category_of(t[2]) == "Diodes"]; print(len(dio), "Dioden und LEDs in der Bibliothek")
syms = lambda c: [s for s in L.comp_shapes(c) if s[0] == "sym" and len(s) == 6]      # ohne Rand
def points_to_k(c):
    """True, wenn die Dreieckspitze näher an der Kathode liegt als die Grundseite und kein Strich Pin-Pin da ist."""
    s = syms(c); names = L.comp_pin_names(c); k = L.comp_pins(c)[names.index("K")]; a = L.comp_pins(c)[names.index("A")]
    tri = next(x[1] for x in s if len(x[1]) == 3); d = lambda p, q: math.dist(p, q)
    leads = [x[1] for x in s if len(x[1]) == 2][:2]
    lines = [x for x in L.comp_shapes(c) if x[0] == "line"]
    return d(tri[1], k) < min(d(tri[0], k), d(tri[2], k)) and d(leads[0][0], a) < 1e-6 and d(leads[1][1], k) < 1e-6 and not lines
dio = [t for t in dio if L.symbol_kind(t[2])]        # ohne Doppeldioden im SOT-23: drei Pins, kein Zeichen
bad = [(t[0], r, mi) for t in dio for r in range(8) for mi in (False, True) if not points_to_k(v.make_comp(t, 10, 10, r, real=False, mir=mi))]
ok("Spitze zeigt zur Kathode, jede Lage", dio and not bad); print(bad[:4])
arrows = {t[0]: sum(len(x[1]) == 3 for x in syms(v.make_comp(t, 9, 9, 0, real=False))) - 1 for t in dio}
ok("Zwei Lichtpfeile nur bei LEDs", any(n == 2 for n in arrows.values()) and all(n == (2 if L.symbol_kind(t[2]) == "led" else 0) for t, n in zip(dio, arrows.values())))
ok("Auch alte Typen diode/led", points_to_k({"type": "diode", "p": {}, "x": 5, "y": 5}) and points_to_k({"type": "led", "p": {}, "x": 5, "y": 5}))
def reg(i, **k): L.register_def(dict({"id": i, "name": i, "prefix": "D", "pins": [[0, 0], [3, 0]]}, **k), hidden=True); return {"type": i, "p": {}, "x": 5, "y": 5}
ok("Kathode zuerst", points_to_k(reg("x_ka", pin_names=["K", "A"])))
ok("Ohne A/K kein Zeichen", not syms(reg("x_ohne"))); ok("symbol none", not syms(reg("x_none", pin_names=["A", "K"], symbol="none")))
other = [t for t in L.DEFS if L.category_of(t) not in ("Diodes", "Capacitors", "Crystals") and L.symbol_kind(t) not in ("coil", "bead") and any(s[0] == "sym" for s in L.geometry({"type": t, "p": {}})[1])]
ok("Andere Bauteile unveraendert", not other)
m.reset(L.holes_for(130), L.holes_for(60), 130, 60)
def put(tid, x, y, rot=0, val=""):
    t = next(t for t in L.LIB if t[2] == tid); c = v.make_comp(t, x, y, rot, value=val); m.next_id += 1; m.components.append(c)
for i, k in enumerate(("35", "41", "15", "201")): put(f"diode_do_{k}_liegend", (2, 9, 16, 24)[i], 3); put(f"diode_do_{k}_stehend", (2, 6, 10, 15)[i], 8)
for i, k in enumerate(("rot", "gr_n", "gelb")): put(f"led_3_mm_{k}", 21 + 4 * i, 8); put(f"led_5_mm_{k}", 34 + 5 * i, 8)
for r in range(8): put("diode_do_41_liegend", 5 + 6 * r, 14, r); put("led_5_mm_rot", 4 + 6 * r, 19, r)
def shot(name, mirror=False, plain=False):
    v.mirror = mirror; v.scene_.plain = plain; v.refresh()
    r = QRectF(-20, -20, m.cols * L.G + 40, 22 * L.G); im = QImage(int(r.width() * 1.6), int(r.height() * 1.6), QImage.Format_RGB32); im.fill(0xffffffff)
    p = QPainter(im); p.setRenderHint(QPainter.Antialiasing); v.scene_.render(p, QRectF(im.rect()), r); p.end()
    (im.flipped(Qt.Horizontal) if mirror else im).save(f"{OUT}/{name}.png")
shot("oben"); shot("loet", mirror=True); shot("sparen", plain=True)
sys.stdout.flush(); os._exit(0)
