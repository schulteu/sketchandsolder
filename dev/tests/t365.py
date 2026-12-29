"""SMD-Ferritperlen 0805/1206: Schaltzeichen, Kennwerte je Impedanz, Einrasten, Speichern, Ansichten. Aufruf: python3 t365.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, faulthandler
faulthandler.dump_traceback_later(90, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt365"); shutil.rmtree("/tmp/cfgt365", ignore_errors=True); sys.path.insert(0, sys.argv[1])
OUT = sys.argv[3] if len(sys.argv) > 3 else None
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a))
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QImage, QPainter
from PySide6.QtCore import Qt, QRectF
app = QApplication([]); w = L.MainWindow(); w.resize(1500, 950); w.show(); app.processEvents(); m, v = w.model, w.view
def new(kind="pad", n=2):
    o = {"w": 100, "h": 70, "kind": kind, "strip_dir": "h", "pad_n": n, "pad_gap": .8}; m.components, m.wires = [], []; m.set_kind(o); m.reset(*L.board_grid(o), 100, 70); v.sel = None
def put(t, x, y, rot=0, val=""):
    v.template, v.tpl_rot, v.tpl_mir, v.cur_at = next(q for q in L.LIB if q[2] == t), rot, False, (x, y)
    c = v.comp_to_place(x, y); c["value"] = val; m.next_id += 1; m.components.append(c); return c
SPU = ["smd_ferrite_bead_0805", "smd_ferrite_bead_1206"]
ok("Bibliothek ohne Fehler, alle Teile da", not L.LIB_ERRORS and all(t in L.DEFS and L.category_of(t) == "Inductors" and L.symbol_kind(t) == "bead" for t in SPU), L.LIB_ERRORS)
h = {"600 Ω": 600, "600R": 600, "600": 600, "1k": 1000, "1,5 kΩ": 1500, "600 Ω @ 100 MHz": 600, "120 Ω bei 100 MHz": 120, "": None, "Perle": None}
ok("Werte lesen", all(L.bead_ohm(k) == x for k, x in h.items()), {k: L.bead_ohm(k) for k in h})
get = lambda t, val: {r[0]: r[1:] for r in L.specs_of(t, val)[1]}
a, b, c = get(SPU[0], "600R"), get(SPU[1], "2k"), get(SPU[0], "250 Ω")
ok("600 Ω 0805: normal und Hochstrom", a["Strom (normale Ausführung)"][2] == "200" and a["Strom (Hochstromausführung)"][2] == "2000" and a["Gleichstromwiderstand (Hochstromausführung)"][2] == "0,090" and "Impedanz (100 MHz, ±25 %)" in a, a)
ok("2 kΩ 1206 bei 30 MHz, 250 Ω nur Hochstrom", "Impedanz (30 MHz, ±25 %)" in b and b["Strom (normale Ausführung)"][2] == "100" and "Strom (normale Ausführung)" not in c and c["Strom (Hochstromausführung)"][2] == "3000", (b, c))
ok("Hinweise ohne Wert und mit fremdem Wert", "Trage die Impedanz" in L.specs_of(SPU[0])[0] and "Nächste Werte: 600 Ω / 1000 Ω." in L.specs_of(SPU[0], "700 Ω")[0], L.specs_of(SPU[0], "700 Ω")[0][:120])
ok("Spulen wie bisher", {r[0]: r[1:] for r in L.specs_of("smd_inductor_0805_wire", "1 µH")[1]}["Strom"][2] == "180")
bad = []
for n in (1, 2, 3, 4):
    new(n=n)
    for t in SPU:
        for rot in (0, 2, 4, 6):
            for x in range(9, 9 + n):
                q = put(t, x, 9, rot)
                if len({m.pad_at(p) for p in L.comp_pins(q)} - {None}) != 2: bad.append((n, t, rot, x))
                m.components = []
ok("Rasten auf der Pad-Platine ein", not bad, bad[:3])
def fill():
    for i, (t, val) in enumerate(zip(SPU, ("600 Ω", "120 Ω"))): put(t, 2 + 4 * i, 5, val=val); put(t, 2 + 4 * i, 10, 1, val); put(t, 2 + 4 * i, 14, 2, val)
    m.commit()
def shot(name, mirror, plain):
    v.sels = []; v.mirror = mirror; v.scene_.plain = v.scene_.printing = plain; v.refresh(); app.processEvents()
    k = 3; W, H = int(14 * 20 * k), int(15 * 20 * k); im = QImage(W, H, QImage.Format_RGB32); im.fill(Qt.white); p = QPainter(im); p.setRenderHint(QPainter.Antialiasing)
    if mirror: p.translate(W, 0); p.scale(-1, 1)
    v.scene_.render(p, QRectF(0, 0, W, H), QRectF(0, 2 * L.G, 14 * L.G, 15 * L.G)); p.end(); v.mirror = v.scene_.plain = v.scene_.printing = False
    if OUT: im.save(f"{OUT}/{name}.png")
    return len({im.pixel(x, y) for x in range(0, W, 7) for y in range(0, H, 7)})
new(); fill(); s = m.dump(); m.load_str(s); ok("Speichern und Laden", m.dump() == s and [c["ref"] for c in m.components][:3] == ["FB1", "FB2", "FB3"])
n1 = [shot("fb_pad", False, False), shot("fb_pad_tinte", False, True)]; new("dot"); fill(); n1 += [shot("fb_loet", True, False), shot("fb_loet_tinte", True, True), shot("fb_oben", False, False)]
ok("Alle Ansichten gezeichnet", min(n1) > 4, n1); ok("Keine Ausnahme", not errs, errs)
sys.stdout.flush(); os._exit(0)
