"""SMD-LEDs 0805/1206 und SMD-Tantalkondensatoren A bis D: Schaltzeichen, Polung, Kennwerte, Einrasten, Speichern, Ansichten. Aufruf: python3 t362.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, math, faulthandler
faulthandler.dump_traceback_later(90, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt362"); shutil.rmtree("/tmp/cfgt362", ignore_errors=True); sys.path.insert(0, sys.argv[1])
OUT = sys.argv[3] if len(sys.argv) > 3 else None
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a))
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QImage, QPainter
from PySide6.QtCore import Qt, QRectF
app = QApplication([]); w = L.MainWindow(); w.resize(1500, 950); w.show(); app.processEvents(); m, v = w.model, w.view
def new(kind="pad", n=2, W=100, H=70):
    o = {"w": W, "h": H, "kind": kind, "strip_dir": "h", "pad_n": n, "pad_gap": .8}; m.components, m.wires = [], []; m.set_kind(o); m.reset(*L.board_grid(o), W, H); v.sel = None
tpl = lambda t: next(x for x in L.LIB if x[2] == t)
def put(t, x, y, rot=0, val=None, snap=False):
    v.template, v.tpl_rot, v.tpl_mir, v.cur_at = tpl(t), rot, False, (x, y)
    c = v.comp_to_place(x, y) if snap else v.make_comp(tpl(t), x, y, rot); c["value"] = val or ""; m.next_id += 1; m.components.append(c); return c
LED = [f"smd_led_{f}_{s}" for s in ("0805", "1206") for f in ("red", "yellow", "green", "blue")]; TAN = [f"smd_tantalum_{q}" for q in "abcd"]
ok("Bibliothek ohne Fehler, alle Teile da", not L.LIB_ERRORS and all(t in L.DEFS for t in LED + TAN), L.LIB_ERRORS)
ok("Schaltzeichen", {L.symbol_kind(t) for t in LED} == {"led"} and {L.symbol_kind(t) for t in TAN} == {"cap_pol"})
new(); c = put("smd_led_red_0805", 5, 5); ok("LED: Lichtpfeile, Pins A und K, Name D1", L.comp_pin_names(c) == ["A", "K"] and c["ref"] == "D1" and sum(s[0] == "sym" for s in L.comp_shapes(c)) >= 12, (c, sum(s[0] == "sym" for s in L.comp_shapes(c))))
for t, n in zip(TAN, (1, 1, 2, 2)):
    c = put(t, 5, 5); p = L.comp_pins(c); ok(f"{t}: Plus an Pin 1, Pins {n} Rasterpunkte auseinander", L.comp_pin_names(c)[0] == "+" and p == [(5, 5), (5 + n, 5)], (L.comp_pin_names(c), p))
    xs = [x for s in L.comp_shapes(c) if s[0] == "poly" for x, y in s[1]]; bar = next(s for s in L.comp_shapes(c) if s[0] == "poly" and s[2] == "#4a2a10")
    ok(f"{t}: Strich liegt am Pluspol, Teil liegt mittig", max(x for x, y in bar[1]) < 5 + n / 2 and abs(min(xs) + max(xs) - 10 - n) < .01, bar)
for t in LED + TAN:
    note, rows = L.specs_of(t)[0], L.specs_of(t)[1]; ok("Kennwerte " + t, len(rows) >= 10 and "Quelle" in note and all(r.get("name_en") and r.get("unit") for r in L.DEFS[t]["specs"]), rows)
bad = []
for n in (1, 2, 3, 4):
    new(n=n)
    for t in ("smd_led_blue_1206", *TAN):
        for rot in range(0, 8, 2):
            for x in range(9, 9 + n):
                for y in range(9, 9 + n):
                    c = put(t, x, y, rot, snap=True)
                    if len({m.pad_at(p) for p in L.comp_pins(c)} - {None}) != 2 or not L.snaps_to_pads(m, c): bad.append((n, t, rot, x, y))
                    m.components = []
ok("Rasten auf der Pad-Platine ein, jeder Anschluss auf eigenem Pad", not bad, bad[:3])
bad = []
for n in (2, 3, 4):
    for t in ("smd_tantalum_c", "smd_led_red_0805"):
        new(n=n); c = put(t, 9, 9, snap=True); p0 = L.comp_pins(c); v.set_tool("select"); v.sels = [("c", c["id"])]; m.commit()
        for i in range(4):
            v.rotate(2); c = m.components[0]
            if L.find_pad_clashes(m): bad.append((n, t, i))
        if L.comp_pins(c) != p0: bad.append((n, t, "nicht zurück", p0, L.comp_pins(c)))
ok("Drehen passt, volle Drehung wie vorher", not bad, bad)
new("dot"); a = [put(t, 5, 3 + 3 * i, val="10 µ") for i, t in enumerate(TAN)]; put(LED[0], 12, 5); m.commit()
s = m.dump(); m.load_str(s); ok("Speichern und Laden", m.dump() == s and len(m.components) == 5)
ok("LED: Dreieck in der Leuchtfarbe, 45° ebenso", all([s[2] for s in L.comp_shapes(v.make_comp(tpl(t), 5, 5, r)) if len(s) == 8] == [L.DEFS[t]["shapes"][1]["fill"]] for t in LED for r in (0, 1)))
# Bilder: jede Ansicht
def fill():
    for i, t in enumerate(LED): put(t, 2 + 4 * (i % 4), 5 + 4 * (i // 4), snap=True)
    for i, (t, val) in enumerate(zip(TAN, ("1 µ", "10 µ", "47 µ", "100 µ"))): put(t, 2 + 4 * i + (i == 3), 14, val=val, snap=True)
    m.commit()
def shot(name, mirror, plain):
    v.sels = []; v.mirror = mirror; v.scene_.plain = v.scene_.printing = plain; v.refresh(); app.processEvents()
    k = 2.5; W, H = int(20 * 20 * k), int(17 * 20 * k); im = QImage(W, H, QImage.Format_RGB32); im.fill(Qt.white); p = QPainter(im); p.setRenderHint(QPainter.Antialiasing)
    if mirror: p.translate(W, 0); p.scale(-1, 1)
    v.scene_.render(p, QRectF(0, 0, W, H), QRectF(0, L.G, 20 * L.G, 17 * L.G)); p.end(); v.mirror = v.scene_.plain = v.scene_.printing = False
    if OUT: im.save(f"{OUT}/{name}.png")
    return len({im.pixel(x, y) for x in range(0, W, 7) for y in range(0, H, 7)})
new(); fill(); ok("Pad-Platine: nichts liegt falsch", not L.find_pad_clashes(m), L.find_pad_clashes(m)); n1 = shot("t_pad", False, False), shot("t_pad_tinte", False, True)
new("dot"); fill(); n2 = shot("t_loch_loet", True, False), shot("t_loch_loet_tinte", True, True), shot("t_loch_oben", False, False); ok("Alle Ansichten gezeichnet", min(n1 + n2) > 4, (n1, n2))
ok("Keine Ausnahme", not errs, errs)
sys.stdout.flush(); os._exit(0)
