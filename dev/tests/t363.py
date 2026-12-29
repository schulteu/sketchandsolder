"""SMD-Induktivitäten 0805/1206: Spulenzeichen, Kennwerte je Wert, Einrasten, Speichern, Ansichten. Aufruf: python3 t363.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, faulthandler
faulthandler.dump_traceback_later(90, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt363"); shutil.rmtree("/tmp/cfgt363", ignore_errors=True); sys.path.insert(0, sys.argv[1])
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
WIRE, CHIP, BIG = SPU = ["smd_inductor_0805_wire", "smd_inductor_0805_chip", "smd_inductor_1206_chip"]
ok("Bibliothek ohne Fehler, alle Teile da", not L.LIB_ERRORS and all(t in L.DEFS and L.category_of(t) == "Inductors" and L.symbol_kind(t) == "coil" for t in SPU), L.LIB_ERRORS)
h = {"4,7 µH": 4700, "4.7uH": 4700, "4u7": 4700, "4µ7": 4700, "4700n": 4700, "2,2 nH": 2.2, "2n2": 2.2, "0.1 µH": 100, "1 mH": 1e6, "10": None, "": None, "T50-2": None, "1µ": 1000}
ok("Werte lesen", all(L.henry_in(k) == x for k, x in h.items()), {k: L.henry_in(k) for k in h})
get = lambda t, val: {r[0]: r[1:] for r in L.specs_of(t, val)[1]}
a, b, c = get(WIRE, "1 µH"), get(CHIP, "0,1µH"), get(BIG, "33u")
ok("Kennwerte 1 µH drahtgewickelt", a["Güte (50 MHz)"][0] == "35" and a["Eigenresonanz"][0] == "200" and a["Gleichstromwiderstand"][2] == "2,13" and a["Strom"][2:] == ("180", "mA"), a)
ok("Kennwerte 100 nH 0805 und 33 µH 1206 Vielschicht", b["Eigenresonanz"][0] == "279" and b["Strom"][2] == "250" and c["Eigenresonanz"][0] == "15" and c["Strom"][2] == "5", (b, c))
ok("Ohne Wert und mit fremdem Wert ein Hinweis", "Trage die Induktivität" in L.specs_of(WIRE)[0] and "Nächste Werte: 1 µH / 1,2 µH." in L.specs_of(WIRE, "1,1 µH")[0] and "Nächste Werte: 10 µH." in L.specs_of(WIRE, "1 mH")[0], L.specs_of(WIRE, "1,1 µH")[0][:140])
ok("Tabellen vollständig", [len(L.DEFS[t]["specs_by_value"]) for t in SPU] == [43, 35, 30] and all(len(r) == 5 for t in SPU for r in L.DEFS[t]["specs_by_value"].values()), [len(L.DEFS[t]["specs_by_value"]) for t in SPU])
ok("Z-Dioden wie bisher", any("5" in r[0] or r[1] for r in L.specs_of("smd_diode_bzt52", "5V1")[1]) if "smd_diode_bzt52" in L.DEFS else True)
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
    for i, (t, val) in enumerate(zip(SPU, ("150 nH", "1 µH", "10 µH"))): put(t, 2 + 4 * i, 5, val=val); put(t, 2 + 4 * i, 10, 1, val); put(t, 2 + 4 * i, 14, 2, val)
    m.commit()
def shot(name, mirror, plain):
    v.sels = []; v.mirror = mirror; v.scene_.plain = v.scene_.printing = plain; v.refresh(); app.processEvents()
    k = 3; W, H = int(14 * 20 * k), int(15 * 20 * k); im = QImage(W, H, QImage.Format_RGB32); im.fill(Qt.white); p = QPainter(im); p.setRenderHint(QPainter.Antialiasing)
    if mirror: p.translate(W, 0); p.scale(-1, 1)
    v.scene_.render(p, QRectF(0, 0, W, H), QRectF(0, 2 * L.G, 14 * L.G, 15 * L.G)); p.end(); v.mirror = v.scene_.plain = v.scene_.printing = False
    if OUT: im.save(f"{OUT}/{name}.png")
    return len({im.pixel(x, y) for x in range(0, W, 7) for y in range(0, H, 7)})
new(); fill(); s = m.dump(); m.load_str(s); ok("Speichern und Laden", m.dump() == s and [c["ref"] for c in m.components][:3] == ["L1", "L2", "L3"])
n1 = [shot("l_pad", False, False), shot("l_pad_tinte", False, True)]; new("dot"); fill(); n1 += [shot("l_loet", True, False), shot("l_loet_tinte", True, True), shot("l_oben", False, False)]
ok("Alle Ansichten gezeichnet", min(n1) > 4, n1); ok("Keine Ausnahme", not errs, errs)
sys.stdout.flush(); os._exit(0)
