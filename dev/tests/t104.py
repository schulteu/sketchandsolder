"""Z-, Schottky- und Kapazitätsdioden: Erkennung am Wert, Handeinstellung „Diodenart“, Speichern, eigene Zeichen.
Aufruf: python3 t104.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, math, faulthandler
faulthandler.dump_traceback_later(60, exit=True)
os.environ["QT_QPA_PLATFORM"] = "offscreen"; sys.path.insert(0, sys.argv[1])
os.environ["XDG_CONFIG_HOME"] = "/tmp/cfg104"; shutil.rmtree("/tmp/cfg104", ignore_errors=True)
import SketchAndSolder as L
from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QImage, QPainter
from PySide6.QtWidgets import QApplication, QComboBox
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t104"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n)
app = QApplication([]); w = L.MainWindow(); w.show(); m = w.model; v = w.view
D = lambda val, t="diode_do_41_liegend", **k: dict({"type": t, "p": {}, "x": 5, "y": 5, "value": val}, **k)
want = {"zener": "BZX55C5V1 BZX85 BZV85-C12 ZPD5.1 ZPD_5V6 ZPY12 ZF5V1 1N4733A 1N4728 1N4764 1N5231B 1N5349 1N5919 1N751A 5V1 5,1_V 12V 12_V Zener_9V".split(),
        "schottky": "1N5817 1N5819 1N5822 1N5711 BAT42 BAT85 BAT54 BAS70 SB140 SB560 SR540 MBR1045 MBRS340 HP5082-2800 HP_5082-2800 HSMS-2820".split(),
        "varicap": "BB112 BB204 BB139 BBY40 MV209 MV2109 MVAM115 1SV149 KV1235".split(),
        "diode": ["", "1N4148", "1N914", "1N4001", "1N4007", "1N5400", "1N5408", "BY255", "BA479", "AA119", "OA90", "UF4007", "BAV21", "BYV27", "1N4448", "BAS16", "1000 V", "1N4150", "FR107", "1N4007 1000V"]}
bad = [(x, k, L.diode_kind(D(x.replace("_", " ")))) for k, l in want.items() for x in l if L.diode_kind(D(x.replace("_", " "))) != k]
ok("Erkennung am Wert", not bad); print(bad)
ok("Hand vor Automatik", L.diode_kind(D("1N4148", diode="zener")) == "zener" and L.diode_kind(D("BAT42", diode="diode")) == "diode" and L.diode_kind(D("BAT42", diode="quatsch")) == "schottky")
ok("LED, Elko, Widerstand ohne Diodenart", not any(L.diode_kind(D("5V1", t)) for t in ("led_5_mm_rot", "elko_radial", "widerstand_0207_0_25_0_6_w_liegend")))
L.register_def(dict(L.DEFS["diode_do_35_liegend"], id="x_own", name="BZX55C, DO-35 liegend"), hidden=True)
L.register_def(dict(L.DEFS["diode_do_35_liegend"], id="x_sym", name="abc", symbol="varicap"), hidden=True)
ok("Eigener Typ und JSON-Feld", L.diode_kind(D("", "x_own")) == "zener" and L.diode_kind(D("", "x_sym")) == "varicap")
sym = lambda c: [s for s in L.comp_shapes(c) if s[0] == "sym" and len(s) == 6]
sig = {k: str(sym(D("", diode=k))) for k in L.DIODE_KINDS}; ok("Vier verschiedene Zeichen", len(set(sig.values())) == 4)
def gap(c):
    """Lücke in Pinrichtung zwischen den Teilen des Zeichens (nur Kapazitätsdiode > 0)."""
    (x0, y0), (x1, y1) = L.comp_pins_exact(c); n = math.hypot(x1 - x0, y1 - y0); r = []
    for s in sym(c):
        a = [((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / n for x, y in s[1]]; r.append((min(a), max(a)))
    end = g = 0
    for a, b in sorted(r): g = max(g, a - end); end = max(end, b)
    return g
dio = [t for t in L.LIB if L.symbol_kind(t[2]) == "diode"]
ok("Luecke nur bei Kapazitaetsdiode", all((gap(dict(v.make_comp(t, 9, 9, r, real=False), diode=k)) > 0.05) == (k == "varicap") for t in dio for k in L.DIODE_KINDS for r in (0, 2, 5)))
def inside(c):
    b = [s for s in L.comp_shapes(c) if s[0] == "poly"]; ys = [y for s in b for _, y in s[1]]
    return all(min(ys) <= y <= max(ys) for s in sym(c) for _, y in s[1])
ok("Liegend: Zeichen bleibt auf dem Koerper", all(inside(dict(v.make_comp(t, 9, 9, 0, real=False), diode=k)) for t in dio if "liegend" in t[2] for k in L.DIODE_KINDS))
m.reset(L.holes_for(130), L.holes_for(60), 130, 60)
def put(tid, x, y, rot=0, val="", **k):
    t = next(t for t in L.LIB if t[2] == tid); c = v.make_comp(t, x, y, rot, value=val); c.update(k); m.next_id += 1; m.components.append(c); return c
vals = ("1N4148", "BZX55", "BAT42", "BB112")
for j, val in enumerate(vals):
    x = 2 + 12 * j
    put("diode_do_35_liegend", x, 2, val=val); put("diode_do_41_liegend", x + 5, 4, val=val); put("diode_do_201_liegend", x, 7, val=val)
    put("diode_do_35_stehend", x, 11, val=val); put("diode_do_41_stehend", x + 3, 11, val=val); put("diode_do_15_stehend", x + 6, 11, val=val)
    put("diode_do_41_liegend", x, 14, 1, val=val); put("diode_do_41_stehend", x + 6, 14, 3, val=val); put("diode_do_41_liegend", x + 8, 14, 2, val=val)
v.commit(); c = m.components[0]; v.select(("c", c["id"])); app.processEvents()
def combo(): return next(x for x in w.findChildren(QComboBox) if x.findData("varicap") >= 0)
cb = combo(); ok("Auswahl zeigt Automatik", cb.currentIndex() == 0 and "Diode (normal)" in cb.itemText(0))
cb.setCurrentIndex(cb.findData("schottky")); app.processEvents(); app.processEvents()
c = m.comp(c["id"]); ok("Auswahl wirkt", c["diode"] == "schottky" and combo().currentData() == "schottky")
w.val_edit.setText("ZPD5V1"); w.apply_props(); app.processEvents(); app.processEvents(); ok("Erkannte Art frisch angezeigt", "Z-Diode" in combo().itemText(0))
f = f"{OUT}/t.lrp"; data = m.dump()
open(f, "w", encoding="utf-8").write(data); w.load_project(f); ok("Speichern/Laden", w.model.comp(c["id"])["diode"] == "schottky"); m = w.model
v.select(("c", c["id"])); app.processEvents(); combo().setCurrentIndex(0); app.processEvents(); ok("Zurueck auf Automatik", "diode" not in m.comp(c["id"]) and L.diode_kind(m.comp(c["id"])) == "zener")
v.undo(); app.processEvents(); ok("Rueckgaengig", w.model.comp(c["id"]).get("diode") == "schottky"); m = w.model; m.comp(c["id"]).pop("diode"); m.comp(c["id"])["value"] = "1N4148"; v.select(None)
def shot(name, mirror=False, plain=False):
    v.mirror = mirror; v.scene_.plain = plain; v.refresh()
    r = QRectF(-20, -20, m.cols * L.G + 40, 20 * L.G); im = QImage(int(r.width() * 1.9), int(r.height() * 1.9), QImage.Format_RGB32); im.fill(0xffffffff)
    p = QPainter(im); p.setRenderHint(QPainter.Antialiasing); v.scene_.render(p, QRectF(im.rect()), r); p.end()
    (im.flipped(Qt.Horizontal) if mirror else im).save(f"{OUT}/{name}.png")
shot("oben"); shot("loet", mirror=True); shot("sparen", plain=True); v.mirror = False; v.scene_.plain = False
w.switch_language("en"); app.processEvents(); w2 = app._main_window; w2.load_project(f); v2 = w2.view; v2.select(("c", w2.model.components[1]["id"])); app.processEvents()
cb = next(x for x in w2.findChildren(QComboBox) if x.findData("varicap") >= 0); print("    ", [cb.itemText(i) for i in range(5)]); ok("Englisch", cb.itemText(2) == "Zener diode" and cb.itemText(0).startswith("automatic: "))
L.QSettings(*L.SETTINGS).setValue("lang", "de"); sys.stdout.flush(); os._exit(0)
