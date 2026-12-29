"""Röhrenpads: Bibliothek, Maße, Netz, Drehen, Zeichnen, Gerber- und Bohrdateien, Dialog. Aufruf: python3 t290.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, re, math, zipfile, faulthandler
faulthandler.dump_traceback_later(100, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt290"); shutil.rmtree("/tmp/cfgt290", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QFileDialog, QMessageBox
from PySide6.QtGui import QImage, QPainter
from PySide6.QtCore import Qt, QRectF
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t290"; os.makedirs(OUT, exist_ok=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a))
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
app = QApplication([]); w = L.MainWindow(); w.resize(1500, 950); w.show(); app.processEvents(); m, v = w.model, w.view
def put(t, x, y, rot=0, val=""): c = v.make_comp(next(e for e in L.LIB if e[2] == t), x, y, rot, value=val); m.next_id += 1; m.components.append(c); return c
def new(kind="dot", W=160, H=100): o = {"w": W, "h": H, "kind": kind, "strip_dir": "h", "pad_n": 2, "pad_gap": .8}; m.components = []; m.wires.clear(); m.set_kind(o); m.reset(*L.board_grid(o), W, H); v.sel = None
def wire(a, b, layer="top"): m.wires.append({"a": list(a), "b": list(b), "color": L.WIRE_COLORS["Rot"], "layer": layer})
net = lambda p: L.compute_net(m, p)[0]
IDS = {"tube_pad_b7g": (7, 13), "tube_pad_loctal": (8, 19), "tube_pad_noval": (9, 17), "tube_pad_octal": (8, 19)}
ok("Vier Pads ohne Fehler", all(i in L.DEFS for i in IDS) and not L.LIB_ERRORS, L.LIB_ERRORS)
for i, (n, side) in IDS.items():
    d = L.DEFS[i]; it = L.carrier_items(d); W = side * 2.54; near = lambda a, b: math.hypot(a[1] - b[1], a[2] - b[2])
    ok(f"{i}: quadratisch, {n} Lötaugen 5 mm", d["glued"][2] == d["glued"][3] == side and sum(abs(q[3] - 5) < .001 for q in it["copper"]) == n and len(it["pth"]) == 3 * n)
    big = [q for q in it["npth"] if abs(q[3] - 4) < .001]; ok(f"{i}: vier Eckbohrungen 4 mm", sorted((round(q[1], 2), round(q[2], 2)) for q in big) == sorted((a, b) for a in (3.81, round(W - 3.81, 2)) for b in (3.81, round(W - 3.81, 2))), big)
    # Leitertest: jede Bahn verbindet genau ihre drei Bohrungen, Abstand zwischen den Anschlüssen
    import numpy as np
    from itertools import combinations
    groups = [it["copper"][3 * k:3 * k + 3] for k in range(n)]; tr = [it["trace"][2 * k:2 * k + 2] for k in range(n)]
    def pts(k):                                                                             # Randpunkte des Kupfers als (x, y, Radius)
        out = [(q[1], q[2], q[3] / 2) for q in groups[k]]
        for _l, (a, b), wd in tr[k]: out += [(a[0] + (b[0] - a[0]) * t / 40, a[1] + (b[1] - a[1]) * t / 40, wd / 2) for t in range(41)]
        return np.array(out)
    P = [pts(k) for k in range(n)]; dist = lambda A, B: (np.hypot(A[:, None, 0] - B[None, :, 0], A[:, None, 1] - B[None, :, 1]) - A[:, None, 2] - B[None, :, 2]).min()
    gap = min(dist(a, b) for a, b in combinations(P, 2)); hole = min(dist(a, np.array([[q[1], q[2], q[3] / 2] for q in it["npth"]])) for a in P); edge = min(min(a[:, 0] - a[:, 2]) for a in P)
    joined = all(any(abs(x - q[1]) + abs(y - q[2]) < .001 for ln in tr[k] for x, y in ln[1]) for k in range(n) for q in groups[k]) and all(any(near(h, q) < .001 and q[3] - h[3] >= .69 for q in it["copper"]) for h in it["pth"])
    print(f"     {i}: kleinster Kupferabstand {gap:.2f} mm, zu Bohrungen ohne Kupfer {hole:.2f} mm, zum Rand {edge:.2f} mm"); ok(f"{i}: Bahnen verbinden Bohrungen und Lötauge, Abstände", joined and gap > 1.3 and hole > 1.5 and edge > 1.2, (joined, gap, hole, edge))
    ang = [math.degrees(math.atan2(g[0][2] - W / 2, g[0][1] - W / 2)) % 360 for g in groups]; st = 360 / {7: 8, 9: 10, 8: 8}[n]; ok(f"{i}: Teilung {st}°, von oben gegen den Uhrzeigersinn, Lücke unten", all(abs((b - a) % 360 - st) < .1 for a, b in zip(ang, ang[1:])) and 270 < ang[0] < 360 and (ang[0] - ang[-1]) % 360 > st - .1, ang)
    new(); c = put(i, 20, 18, val="ECC83"); pins = L.comp_pins(c); ok(f"{i}: Anschlüsse im Raster auf den Lötaugen", len(set(pins)) == n and L.comp_pin_names(c) == [str(k + 1) for k in range(n)] and all(any(abs((p[0] - 20 + side / 2) * 2.54 - q[1]) + abs((side / 2 - (p[1] - 18)) * 2.54 - q[2]) < .01 for q in groups[k]) for k, p in enumerate(pins)))
    wire((0, pins[1][1]), (m.cols - 1, pins[1][1]), "bot"); wire(pins[0], (0, 0)); put("connection_pin", 0, 0, val="+250 V"); ok(f"{i}: isoliert, Draht am Lötauge", net(pins[1]) == {pins[1]} and (0, 0) in net(pins[0]) and len([q for q in L.find_open_pins(m)[0] if q[0] == c["id"]]) == n - 1 and not L.find_shorts(m), (net(pins[1]), (0, 0) in net(pins[0]), L.find_open_pins(m)[0], L.find_shorts(m))); m.wires.clear()
    for rot in (2, 4, 6): c["rot"] = rot; ok(f"{i}: Drehung {rot * 45}°", len(set(L.comp_pins(c))) == n and all(net(p) == {p} for p in L.comp_pins(c)))
    s = m.dump(); m.load_str(s); ok(f"{i}: Speichern und Laden", m.dump() == s and m.components[0]["value"] == "ECC83")
def shot(name, mirror, plain):
    v.mirror = mirror; v.scene_.plain = plain; v.refresh(); app.processEvents(); im = QImage(1800, 1150, QImage.Format_RGB32); im.fill(Qt.white); p = QPainter(im); p.setRenderHint(QPainter.Antialiasing); v.scene_.render(p, QRectF(im.rect()), QRectF(-20, -20, (m.cols + 1) * L.G, (m.rows + 1) * L.G)); p.end(); im.save(f"{OUT}/{name}.png")
new(); put("tube_pad_b7g", 9, 9, val="EF95"); put("tube_pad_noval", 27, 9, val="ECC83"); put("tube_pad_octal", 47, 10, val="EL34"); put("tube_pad_loctal", 11, 27, val="C3g"); wire((31, 16), (34, 25)); m.commit(); shot("oben", False, False); shot("loet", True, False); shot("tinte", False, True); v.mirror = v.scene_.plain = False; v.refresh()
said = []; QMessageBox.information = staticmethod(lambda *a: said.append(a[1])); d = L.CarrierDialog(w, tubes=True); d.show(); app.processEvents(); before = m.dump()
ok("Dialog: drei Größen, 9 Miniatur", [h for h in d.types] == [33.02, 43.18, 48.26] and "9 Röhrenpads auf 99,06 × 99,06 mm" == d.result.text() and "B7G" in d.width_box.itemText(0) and "Loktal (B8G), Oktal (K8A)" in d.width_box.itemText(2), (d.result.text(), d.width_box.itemText(2)))
for k, f in enumerate(("miniatur", "noval", "oktal_loktal")):
    d.width_box.setCurrentIndex(k); app.processEvents(); d.grab().save(f"{OUT}/dialog{k}.png"); QFileDialog.getSaveFileName = staticmethod(lambda *a, f=f: (f"{OUT}/{f}", "")); d.save_btn.click(); z = zipfile.ZipFile(f"{OUT}/{f}.zip"); t = {n.split("-", 1)[1]: z.read(n).decode() for n in z.namelist()}
    q = d.panel(); cnt = lambda x: len(re.findall(r"^X[-\d.]+Y[-\d.]+$", x, re.M)); strip = lambda x: re.sub(r"%TF.FileFunction.*", "", x)
    ok(f"ZIP {f}: 9 Dateien, Bohrungen, Kupfer beidseitig", len(t) == 9 and cnt(t["PTH.drl"]) == len(q["pth"]) > 0 and cnt(t["NPTH.drl"]) == sum(h[3] <= 5.6 for h in q["npth"]) > 0 and t["Edge_Cuts.gm1"].count("D01*") - 72 * sum(h[3] > 5.6 for h in q["npth"]) == sum(len(e[1]) - 1 for e in q["edge"]) and "C4.000" in t["NPTH.drl"] and strip(t["F_Cu.gtl"]) == strip(t["B_Cu.gbl"]) and "D01*" in t["B_Silkscreen.gbo"], list(t))
ok("Fenstertitel, Projekt unverändert", said == ["Röhrenpads fertigen"] * 3 and m.dump() == before); d.reject()
a = L.carrier_panel([L.DEFS["carrier_dip8"]], 1); L.write_carrier_zip(OUT + "/ic.zip", a); z = zipfile.ZipFile(OUT + "/ic.zip"); ok("IC-Klebeplatinen wie bisher", len(z.namelist()) == 7 and z.read("ic-PTH.drl") == b"M48\nFMAT,2\nMETRIC\n%\nG90\nG05\nM30\n" and b"D03" not in z.read("ic-B_Cu.gbl"))
ok("Zeichenvorrat", not {ch for i in IDS for x in L.DEFS[i]["shapes"] if x["shape"] == "print" for ch in x["text"]} - set(L.STROKES))
L.set_lang("en"); L.init_library(); d = L.CarrierDialog(w, tubes=True); d.reset_btn.click(); ok("Englisch", "9 tube pads" in d.result.text() and d.windowTitle() == "Manufacture tube pads" and "noval (B9A)" in d.width_box.itemText(1), (d.result.text(), d.width_box.itemText(1)))
ok("keine Fehler", not errs); os._exit(0)
