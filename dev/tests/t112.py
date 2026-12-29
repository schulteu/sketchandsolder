"""Drehkondensatoren Ø 5 mm (Raster 5,08 mm): Einträge, Pinabstand, Datenblatt, alte Einträge, Speichern/Laden, Bilder.
Aufruf: python3 t112.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, faulthandler, json
faulthandler.dump_traceback_later(60, exit=True)
os.environ["QT_QPA_PLATFORM"] = "offscreen"; sys.path.insert(0, sys.argv[1])
os.environ["XDG_CONFIG_HOME"] = "/tmp/cfg112"; shutil.rmtree("/tmp/cfg112", ignore_errors=True)
import SketchAndSolder as L
from PySide6.QtCore import QRectF
from PySide6.QtGui import QImage, QPainter
from PySide6.QtWidgets import QApplication
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t112"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n)
app = QApplication([]); w = L.MainWindow(); w.show(); m = w.model; v = w.view
raw = json.load(open(os.path.join(sys.argv[1], "library/variable_capacitors_vishay.json"), encoding="utf-8"))
new = [L._def_id(d) for d in raw if "Ø 5 mm" in d["name"].split("pF")[0]]; allids = [L._def_id(d) for d in raw]; lib = {t[2]: t for t in L.LIB}
ok("20 Eintraege, 6 neu, IDs eindeutig, geladen", len(allids) == 20 == len(set(allids)) and len(new) == 6 and all(i in lib for i in allids))
for i in new:
    for rot in (0, 2, 4, 6):                                 # 90°-Lagen (rot zählt in 45°-Schritten)
        (x0, y0), (x1, y1) = L.comp_pins_exact(v.make_comp(lib[i], 5, 5, rot, real=False))
        if abs(abs(x1 - x0) + abs(y1 - y0) - 2) > 1e-6: ok("Pinabstand 2 Loecher " + i, False)
ok("Pinabstand geprueft", True)
ok("Kein Eintrag in eigenen Datenblaettern", "BFC2808" not in json.dumps(L.load_user_ds()))
lab = lambda d: sorted((s["text"], min(range(len(d["pins"])), key=lambda i: (d["pins"][i]["x"] - s["x"]) ** 2 + (d["pins"][i]["y"] - s["y"]) ** 2)) for s in d["shapes"] if s.get("pinlabel"))
ok("R/S an jedem Pin, naechster Pin traegt den gleichen Namen", all(lab(d) == sorted((p["name"], i) for i, p in enumerate(d["pins"])) for d in raw))
def side(d):
    """Blech (Form #b0b0b0) liegt von der Gehäusemitte aus in Richtung Stator (Winkel < 5 Grad)."""
    import math
    pl = [s for s in d["shapes"] if s.get("fill") == "#b0b0b0"]
    if len(pl) != 1: return False
    ci = next(s for s in d["shapes"] if s["shape"] == "circ"); S = next(p for p in d["pins"] if p["name"] == "S")
    bx, by = (sum(p[i] for p in pl[0]["pts"]) / 4 for i in (0, 1)); w = math.atan2(by - ci["cy"], bx - ci["cx"]) - math.atan2(S["y"] - ci["cy"], S["x"] - ci["cx"])
    return abs(math.degrees(w)) < 5
ok("Blech auf der Statorseite (11 Typen)", [side(d) for d in raw if "Ø 5 mm" not in d["name"].split("pF")[0] and "liegend" not in d["name"]] == [True] * 11)
m.reset(L.holes_for(80), L.holes_for(55), 80, 55)
for k, i in enumerate(new + [allids[7], allids[11], allids[17], allids[19]]):
    c = v.make_comp(lib[i], 3 + (k % 4) * 7, 4 + (k // 4) * 5, 0); m.next_id += 1; m.components.append(c)
ok("Alle auf der Platine", all(m.pins_inside(c) for c in m.components)); v.commit()
f = f"{OUT}/t.lrp"; open(f, "w", encoding="utf-8").write(m.dump()); w.load_project(f)
ok("Speichern/Laden", [c["type"] for c in w.model.components] == new + [allids[7], allids[11], allids[17], allids[19]]); m = w.model
def shot(name, mirror=False, plain=False):
    v.mirror = mirror; v.scene_.plain = plain; v.refresh()
    r = QRectF(-20, -20, m.cols * L.G + 40, m.rows * L.G + 40); im = QImage(int(r.width() * 1.9), int(r.height() * 1.9), QImage.Format_RGB32); im.fill(0xffffffff)
    p = QPainter(im); p.setRenderHint(QPainter.Antialiasing); v.scene_.render(p, QRectF(im.rect()), r); p.end()
    (im.mirrored(True, False) if mirror else im).save(f"{OUT}/{name}.png")
shot("oben"); shot("loet", mirror=True); shot("sparen", plain=True)
sys.stdout.flush(); os._exit(0)
