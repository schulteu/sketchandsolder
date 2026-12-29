"""Pad-Platine mit Massefläche: Raster, Masse als Netz, Kurzschluss, Bohrungen, Speichern, Dialog, G-Code, Ätz-PDF, Gerber. Aufruf: python3 t305.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, json, re, math, time, zipfile, faulthandler
faulthandler.dump_traceback_later(150, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt305"); shutil.rmtree("/tmp/cfgt305", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
import numpy as np, pymupdf
from pathlib import Path
from PySide6.QtWidgets import QApplication, QFileDialog, QMessageBox
from PySide6.QtGui import QImage, QPainter
from PySide6.QtCore import Qt, QRectF, QTimer
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t305"; os.makedirs(OUT, exist_ok=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a))
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
app = QApplication([]); w = L.MainWindow(); w.resize(1500, 950); w.show(); app.processEvents(); m, v = w.model, w.view
def opt(ground=4, gap=0.5, W=160, H=100, kind="pad"): return {"w": W, "h": H, "kind": kind, "strip_dir": "h", "pad_n": 2, "pad_gap": gap, "pad_ground": ground}
def new(**k): o = opt(**k); m.components, m.wires = [], []; m.set_kind(o); m.reset(*L.board_grid(o), o["w"], o["h"]); w._short_state = None; v.sel = None
def put(t, x, y, rot=0, val="", **p): c = v.make_comp(next(e for e in L.LIB if e[2] == t), x, y, rot, value=val); c["p"].update(p); m.next_id += 1; m.components.append(c); return c
def wire(a, b, layer="top"): m.wires.append({"a": list(a), "b": list(b), "color": L.WIRE_COLORS["Rot"], "layer": layer})
G = L.GROUND
# Raster, Inseln, Bohrungen
for g, grid, n in ((4, (15, 9), 131), (3, (20, 12), 236)):
    new(ground=g); ok(f"Europakarte Raster {g}: {n} Inseln", m.pad_grid() == grid and len(m.pads()) == n, (m.pad_grid(), len(m.pads())))
    rects = [m.pad_rect(i, j) for i, j in m.pads()]; ok("  Inselmaß 4,58 mm", all(abs(q.width() * 2.54 - 4.58) < 1e-6 for q in rects))
    a, b = m.pad_rect(0, 1), m.pad_rect(grid[0] - 1, grid[1] - 2); (x0, y0), (x1, y1) = m.board_mm(a.left(), a.top()), m.board_mm(b.right(), b.bottom()); ok("  Inselfeld mittig", abs(x0 - (160 - x1)) < 1e-6 and abs(y0 - (100 - y1)) < 1e-6, (x0, x1, y0, y1))
    clear = min(math.hypot(max(p[0] - hx, 0, hx - q[0]), max(p[1] - hy, 0, hy - q[1])) for r in [m.pad_rect(i, j, m.pad_gap) for i, j in m.pads()] for p, q in [(m.board_mm(r.left(), r.top()), m.board_mm(r.right(), r.bottom()))] for hx, hy in m.mount_holes()); ok("  Bohrungen frei von Inseln", len(m.mount_holes()) == 4 and clear >= 4.5, clear)
    # jeder Rasterpunkt sitzt klar auf Kupfer: mindestens 0,5 mm neben jeder Kante
    bad = []
    for x in range(m.cols):
        for y in range(m.rows):
            at = m.pad_at((x, y))
            for i, j in m.pads():
                r, o = m.pad_rect(i, j), m.pad_rect(i, j, m.pad_gap)
                if at == (i, j) and min(x - r.left(), r.right() - x, y - r.top(), r.bottom() - y) * 2.54 < .5: bad.append((x, y))
                if at == G and max(o.left() - x, x - o.right(), o.top() - y, y - o.bottom()) * 2.54 < .5: bad.append((x, y))
    ok("  Alle Lötpunkte klar auf Kupfer", not bad, bad[:5]); ok("  Punkte in der Bohrung sind kein Kupfer", all(m.pad_at(p) is None for p in ((1, 1), (m.cols - 2, m.rows - 2))))
for W, H in ((10, 10), (17, 40), (18, 18), (80, 20), (60, 40), (70, 50), (90, 70), (500, 500)):
    for g in (3, 4):
        for gap in (.2, 1.5): new(ground=g, W=W, H=H, gap=gap); m.pad_info(); s = m.pad_start(); assert min(s) >= 0 and len(m.mount_holes()) == (4 if min(W, H) >= 18 else 0), (W, H)
ok("Andere Größen", True)
# Netz
new(); a, b = m.pad_start(); t0 = time.time(); net = L.compute_net(m, (0, 0))[0]; ok("Massefläche ist ein einziges Netz", net == m.ground_spots() and len(net) > 1500 and time.time() - t0 < 1.5, (len(net), len(m.ground_spots()), time.time() - t0))
px, py = a + 4, b + 4; ok("Insel = 4 Punkte, von Masse getrennt", L.compute_net(m, (px, py))[0] == {(px + k, py + n) for k in (0, 1) for n in (0, 1)})
r = put("smd_resistor_0805", px + 1, py); ok("SMD von Insel auf Masse", [m.pad_at(p) for p in L.comp_pins(r)] == [(1, 1), G] and not L.find_pad_clashes(m), [m.pad_at(p) for p in L.comp_pins(r)])
c = put("smd_capacitor_1206", px + 5, py); ok("Zwei Bauteile an Masse gelten als verbunden", len(L.find_open_pins(m)[0]) == 2, L.find_open_pins(m))
wire((px, py), (px + 4, py)); ok("Draht über Masse bleibt isoliert", len(L.compute_net(m, (px, py))[0]) == 8 and not L.find_open_pins(m)[0]); m.wires[0]["layer"] = "bot"; ok("Lötbrücke nimmt die Masse mit", len(L.compute_net(m, (px, py))[0]) > 1500)
# Kurzschluss gegen die Massefläche
new(); p1 = put("connection_pin", px, py, val="+12 V"); m.commit(); w.update_undo_state(); ok("+12 V auf Insel: nichts", not L.find_shorts(m) and not w.short_btn.isVisible())
p1["x"] = px + 2; m.commit(); w.update_undo_state(); s = L.find_shorts(m); ok("+12 V auf Masse: Kurzschluss", len(s) == 1 and s[0]["short"] and "Platinenmasse" in w.short_btn.text(), (s, w.short_btn.text())); w.check_shorts(); app.processEvents(); t = w._shorts_dlg.list.item(0).text(); ok("Fenster nennt die Massefläche", "direkt auf der Massefläche" in t, t); w._shorts_dlg.close()
p1["x"] = px; wire((px, py), (px + 2, py), "bot"); s = L.find_shorts(m); ok("Weg bis zur Masse gezeigt", len(s) == 1 and s[0]["path"][-1] != s[0]["path"][0] and len(s[0]["path"]) == 3, s)
p1["value"] = "GND"; ok("GND an Masse: nichts", not L.find_shorts(m)); m.wires.clear(); p1["value"] = "HF Eingang"; p1["x"] = px + 2; s = L.find_shorts(m); ok("Signal auf Masse: prüfen, kein sicherer Kurzschluss", len(s) == 1 and not s[0]["short"], s)
new(ground=0); put("connection_pin", 2, 2, val="+12 V"); ok("Pad-Platine ohne Masse: unverändert", not L.find_shorts(m) and m.ground == 0)
# Pins auf derselben Kupferfläche
new(); r = put("smd_resistor_0805", px + 2, py); m.commit(); w.update_undo_state(); ok("Beide Pins auf Masse gemeldet", len(L.find_pad_clashes(m)) == 1 and "beide auf der Massefläche" in w.pad_btn.text(), w.pad_btn.text())
for g in (4, 3):
    new(ground=g); a, b = m.pad_start(); good = []
    for x in range(a + g, a + 2 * g):
        m.components = []; c = put("bc546_7_8_npn", x + 3, b + g); kinds = [m.pad_at(p) for p in L.comp_pins(c)]; good.append(kinds.count(G) == 1 and len(set(kinds)) == 3 and not L.find_pad_clashes(m))
    ok(f"TO-92 Raster {g}: zwei Inseln und Masse erreichbar", any(good), good)
new(); sma = next(e for e in L.LIB if "SMA" in e[0] and "stehend" in e[0]); c = put(sma[2], a + 6, b + 6); print("     SMA:", [m.pad_at(p) for p in L.comp_pins(c)], L.find_pad_clashes(m)); ok("HF-Buchse: Massepins auf Masse nicht gemeldet", not [k for _c, k, n in L.find_pad_clashes(m) if m.pad_at(L.comp_pins(c)[k]) == G])
# Speichern, alte Dateien
new(ground=3, gap=.6); put("smd_resistor_0805", 5, 5); m.commit(); s = m.dump(); new(ground=0); ok("Ohne Masse kein neues Feld", "pad_ground" not in m.dump()); old = m.dump(); m.load_str(s); ok("Speichern und Laden", m.ground == 3 and m.pad_gap == .6 and m.dump() == s); m.load_str(old); ok("Alte Pad-Platine öffnet ohne Masse", m.ground == 0)
d = json.loads(s); d["pad_ground"] = 77; m.load_str(json.dumps(d)); ok("Unsinniger Wert -> ohne Masse", m.ground == 0); m.load_str(s); f = OUT + "/p.lrp"; L.write_project_json(f, m); ok("Projektdaten-JSON", json.load(open(L.project_json_path(f)))["board"]["pad_ground"] == 3)
new(kind="dot"); ok("Lochraster unverändert", m.ground == 0 and "pad" not in str({k for k in json.loads(m.dump())}) and (m.cols, m.rows) == (62, 39))
# Dialog
def pick(key, shot=None):
    def go():
        d = w._board_dialog; d.cards["pad"].click(); d.ground.setChecked(key == "ground"); d.mount.setChecked(key == "ground"); app.processEvents()
        if shot: d.grab().save(f"{OUT}/{shot}.png")
        seen.append([l.text() for l in d.findChildren(L.QLabel) if l.isVisible()]); d.accept()
    return go
seen = []; QTimer.singleShot(150, pick("ground", "dialog")); w.board_size(); ok("Dialog: Typ gewählt, 131 Inseln", m.ground == 4 and m.pad_gap == .5 and any("131 Inseln" in t for t in seen[0]) and "131 Inseln" in w.windowTitle(), (seen, w.windowTitle()))
QTimer.singleShot(150, pick("ground")); w.board_size(); ok("Dialog erneut geöffnet behält alles", m.ground == 4 and m.pad_gap == .5); QTimer.singleShot(150, pick("pad")); w.board_size(); ok("Zur Pad-Platine: 5,08/0,8", (m.ground, m.pad_n, m.pad_gap, m.cols) == (0, 2, .8, 62), (m.ground, m.pad_n, m.pad_gap, m.cols)); v.undo(); ok("Rückgängig", m.ground == 4)
# Fräsen: nachfahren
def run(text):
    pos, segs, bad = [0, 0, 5.0], [], []
    for ln in text.splitlines():
        if ln[:3] not in ("G0 ", "G1 "): continue
        d = dict(re.findall(r"([A-Z])(-?\d+(?:\.\d+)?)", ln)); to = [float(d.get(k, pos[i])) for i, k in enumerate("XYZ")]
        if ln[:2] == "G0" and to[:2] != pos[:2] and min(pos[2], to[2]) < 1: bad.append(ln)
        segs.append((ln[:2], pos, to)); pos = to
    return segs, bad
def cut(segs, dia, W, H, res=.05, z=0.0):
    ny, nx = round(H / res), round(W / res); keep = np.ones((ny, nx), bool)
    for c, a, b in segs:
        if c == "G1" and max(a[2], b[2]) < z + 1e-9 and min(a[2], b[2]) < z:
            R = dia / 2; i0, i1 = max(0, int((min(a[0], b[0]) - R) / res) - 1), min(nx, int((max(a[0], b[0]) + R) / res) + 2); j0, j1 = max(0, int((min(a[1], b[1]) - R) / res) - 1), min(ny, int((max(a[1], b[1]) + R) / res) + 2)
            Y, X = np.mgrid[j0:j1, i0:i1]; X = (X + .5) * res; Y = (Y + .5) * res; dx, dy = b[0] - a[0], b[1] - a[1]; q = dx * dx + dy * dy; t = np.clip(((X - a[0]) * dx + (Y - a[1]) * dy) / q, 0, 1) if q else 0
            keep[j0:j1, i0:i1] &= np.hypot(X - a[0] - t * dx, Y - a[1] - t * dy) > R - 1e-6
    return keep
O = dict(tool="cyl", dia=.5, tip=.2, angle=30, depth=.15, feed=150, plunge=40, rpm=10000, outline=True, holes=True, thick=1.6, out_dia=2.0, out_step=.4)
def want(W, H, grow_out=0, res=.05):
    """Sollbild Kupfer: True = Insel oder Masse, ohne Bohrungen."""
    keep = np.ones((round(H / res), round(W / res)), bool); ix = lambda q: tuple(round(z / res) for z in (*m.board_mm(q.left(), q.top()), *m.board_mm(q.right(), q.bottom())))
    for i, j in m.pads():
        x0, y0, x1, y1 = ix(m.pad_rect(i, j, m.pad_gap)); keep[y0:y1, x0:x1] = False; x0, y0, x1, y1 = ix(m.pad_rect(i, j)); keep[y0:y1, x0:x1] = True
    return keep
for g, gap, o in ((4, .5, {}), (4, .5, {"tool": "v"}), (3, .5, {}), (3, .8, {"dia": .4})):
    new(ground=g, gap=gap, W=50, H=40); q = {**O, **o}; segs, bad = run(L.gcode(L.isolation_moves(m, q), 1, [])); k = cut(segs, L.mill_width(q), 50, 40)[::-1]; diff = (k != want(50, 40)).mean(); ok(f"G-Code Raster {g}, Spalt {gap}, Schnitt {L.mill_width(q):.2f}: Kupfer wie gezeichnet", not bad and diff < .012 and m.pads(), (diff, bad[:2]))
new(W=50, H=40)
for dia in (.8, 1.5, 2.0, 3.0, 4.0):
    q = {**O, "out_dia": dia}; segs, bad = run(L.gcode(L.hole_moves(m, q), 1, [])); k = cut(segs, dia, 50, 40, z=-1.6); area = [(~k[s]).sum() * .0025 for s in (np.s_[:200, :200], np.s_[:200, -200:], np.s_[-200:, :200], np.s_[-200:, -200:])]; low = min(s[2][2] for s in segs)
    if dia == 4.0: ok("Bohrung mit 4-mm-Fräser: nur eintauchen", len({tuple(s[2][:2]) for s in segs}) == 5 and abs(low + 1.8) < 1e-6 and not bad, bad); continue
    ok(f"Bohrungen mit {dia}-mm-Fräser: 4 × Ø 4 mm ganz ausgeräumt", not bad and abs(low + 1.8) < 1e-6 and all(abs(a - math.pi * 4) < .25 for a in area), (area, low, bad[:2]))
try: L.hole_moves(m, {**O, "out_dia": 4.5}); ok("Zu dicker Fräser", False)
except ValueError: ok("Zu dicker Fräser", True)
# Ätz-PDF
new(); L.write_etch_pdf(m, OUT + "/etch.pdf", "Test"); L.write_etch_pdf(m, OUT + "/neg.pdf", "Test", True)
def pdf(f, dpi=508): x = pymupdf.open(f)[0].get_pixmap(dpi=dpi, colorspace="gray"); a = np.frombuffer(x.samples, np.uint8).reshape(x.h, x.stride)[:, :x.w] < 128; return a[round(98.5 / .05):round(198.5 / .05), round(25 / .05):round(185 / .05)]
A, W = pdf(OUT + "/etch.pdf"), want(160, 100); ok("Ätz-PDF: Kupfer wie gezeichnet, 1:1", (A != W).mean() < .02 and A[50 * 20, 2] and not A[100, 100], (A != W).mean()); ok("Negativ ist die Umkehrung", (pdf(OUT + "/neg.pdf") != A).mean() > .97)
# Gerber: eigenes Rasterbild aus der Datei
def raster(txt, W, H, res=.05):
    img = np.zeros((round(H / res), round(W / res)), bool); ap = {k: (t, [float(z) for z in s.split("X")]) for k, t, s in re.findall(r"%ADD(\d+)([RC]),([\d.X]+)\*%", txt)}; cur = None; dark = True
    for ln in txt.splitlines():
        if ln.startswith("%LP"): dark = ln[3] == "D"
        elif re.fullmatch(r"D\d+\*", ln): cur = ap[ln[1:-1]]
        elif ln.endswith("D03*"):
            x, y = (int(z) / 1e6 for z in re.match(r"X(-?\d+)Y(-?\d+)", ln).groups()); t, z = cur; a, b = (z[0] / 2, z[-1] / 2); i0, i1, j0, j1 = (round(q / res) for q in (x - a, x + a, y - b, y + b))
            if t == "R": img[max(0, j0):j1, max(0, i0):i1] = dark
            else: Y, X = np.mgrid[j0:j1, i0:i1]; s = img[j0:j1, i0:i1]; s[np.hypot((X + .5) * res - x, (Y + .5) * res - y) < a] = dark
    return img[::-1]
L.write_board_zip(OUT + "/platine 1.zip", m); z = zipfile.ZipFile(OUT + "/platine 1.zip"); files = {n.split("-", 1)[1]: z.read(n).decode() for n in z.namelist()}; ok("Gerber: 7 Dateien", set(files) == {"F_Cu.gtl", "F_Mask.gts", "F_Silkscreen.gto", "B_Cu.gbl", "B_Mask.gbs", "Edge_Cuts.gm1", "NPTH.drl"}, set(files))
E = want(160, 100); e = np.zeros_like(E); e[6:-6, 6:-6] = E[6:-6, 6:-6]; M = raster(files["F_Mask.gts"], 160, 100); ok("Lack frei auf Inseln und Masse", (M != e).mean() < .004, (M != e).mean()); C = raster(files["F_Cu.gtl"], 160, 100); hole = (M & ~C).sum() * .0025; ok("Kupfer wie Lack, dazu Abstand um die Bohrungen", not (C & ~M).any() and abs(hole - 4 * math.pi * 2.3 ** 2) < 1, hole)
ok("Bohrdatei: 4 × 4 mm", "T1C4.000" in files["NPTH.drl"] and [tuple(map(float, q)) for q in re.findall(r"X([\d.]+)Y([\d.]+)", files["NPTH.drl"])] == [(5, 95), (155, 95), (5, 5), (155, 5)], files["NPTH.drl"])
new(ground=0, gap=.8); L.write_board_zip(OUT + "/pads.zip", m); z = zipfile.ZipFile(OUT + "/pads.zip"); ok("Gerber auch ohne Masse", z.read("pads-F_Cu.gtl").decode().count("D03*") == 589 and "pads-PTH.drl" in z.namelist())
# Fertigungsdialog
new(); before = m.dump(); said = []; QMessageBox.information = staticmethod(lambda *a: said.append(a[2])); QMessageBox.question = staticmethod(lambda *a: QMessageBox.No); d = L.FabDialog(w); d.show(); app.processEvents(); t = d.result.text(); ok("Dialog: 131 Schnitte, Bohrungen", "131 Schnitte" in t and "Bohrungen: 4 × 4 mm" in t and d.mill_btn.isEnabled() and d.dia.value() == .5 and d.out_dia.isVisible(), t); print("     " + t.replace("\n", " | ")); d.grab().save(OUT + "/fab.png")
[p.unlink() for p in Path(OUT).glob("x_*.nc")]; QFileDialog.getSaveFileName = staticmethod(lambda *a: (OUT + "/x_isolation", "")); d.outline.setChecked(True); d.mill_btn.click(); ok("Drei G-Code-Dateien", {p.name for p in Path(OUT).glob("x_*.nc")} == {"x_isolation.nc", "x_holes.nc", "x_outline.nc"}); d.tabs.setCurrentIndex(2); app.processEvents(); d.grab().save(OUT + "/fab_gerber.png")
QFileDialog.getSaveFileName = staticmethod(lambda *a: (OUT + "/y", "")); d.gerber_btn.click(); ok("Gerber gespeichert", Path(OUT, "y.zip").exists()); d.reject(); ok("Projekt unverändert", m.dump() == before); new(ground=0, gap=.8); d = L.FabDialog(w); ok("Ohne Masse: keine Bohrungen, eigener Fräserwert", d.dia.value() == .8 and "Bohrungen" not in d.result.text() and not d.form.isRowVisible(d.holes))
# Beispielschaltung: HF-Verstärkerstufe, Bilder, Druck
new(W=80, H=50); a, b = m.pad_start(); y = b + 8; put("connection_pin", a + 4, y, val="HF Eingang"); put("cap", a + 5, y, 0, "10n", span=3); put("bc546_7_8_npn", a + 8, y + 1, 4); put("smd_resistor_0805", a + 9, y, 0, "10k")
m.components[2]["x"] += a + 9 - L.comp_pins(m.components[2])[1][0]; res = next(e[2] for e in L.LIB if e[0].startswith("Widerstand 0204") and "liegend" in e[0])
put(res, a + 13, y - 3, 2, "1k", span=3); put(res, a + 8, y - 3, 2, "47k", span=3); wire((a + 9, y - 4), (a + 12, y - 4)); put("connection_pin", a + 12, y - 3, val="+12 V"); put("smd_capacitor_0805", a + 13, y - 4, 0, "100n"); put("cap", a + 13, y + 1, 0, "10n", span=3); put("connection_pin", a + 17, y + 1, val="HF Ausgang"); put("connection_pin", a + 6, y + 6, val="GND")
T = m.components[2]; ok("Verstärkerstufe: Emitter direkt auf Masse, nichts offen, kein Kurzschluss", dict(zip(L.comp_pin_names(T), map(m.pad_at, L.comp_pins(T))))[next(n for n in L.comp_pin_names(T) if n.upper().startswith("E"))] == G and not L.find_open_pins(m)[0] and not L.find_shorts(m) and not L.find_pad_clashes(m), (L.comp_pin_names(T), L.comp_pins(T), L.find_open_pins(m), L.find_shorts(m), L.find_pad_clashes(m)))
m.commit(); w.update_undo_state(); v.refresh(); v.fit(); app.processEvents(); w.grab().save(OUT + "/fenster.png")
def shot(name, mirror=False, plain=False, k=2.4):
    v.mirror, v.scene_.plain, v.scene_.printing = mirror, plain, plain; v.refresh(); app.processEvents(); b = v.ext_rect(); im = QImage(int(b.width() * k), int(b.height() * k), QImage.Format_RGB32); im.fill(Qt.white); p = QPainter(im); p.setRenderHint(QPainter.Antialiasing)
    v.scene_.render(p, QRectF(im.rect()), b); p.end(); im.save(f"{OUT}/{name}.png"); v.mirror = v.scene_.plain = v.scene_.printing = False; v.refresh(); return im
shot("oben"); shot("rueckseite", True); im = shot("tinte", plain=True); t = "\n".join(w.list_lines()); ok("Liste nennt Inseln und Bohrungen", "Inseln von 4,58 × 4,58 mm in einer Massefläche" in t and "vier Bohrungen 4 mm" in t, t)
o = {**w.print_opts, "plain": True, "lists": True, "bottom": False}; q = w._make_printer(o); q.setOutputFormat(L.QPrinter.PdfFormat); q.setOutputFileName(OUT + "/druck.pdf"); w.paint_print(q, o); ok("Druck", pymupdf.open(OUT + "/druck.pdf").page_count >= 2)
new(); refs = w.place_parts([(next(e for e in L.LIB if e[2] == "smd_resistor_0805"), "1k", None)] * 3); ok("Rechner setzt keine Pins in Bohrungen", len(refs) >= 1 and all(m.pad_at(p) is not None for c in m.components for p in L.comp_pins(c)), refs); m.components = []; w.update_undo_state(); v.refresh(); shot("euro", k=1.2)
new(ground=3); v.refresh(); shot("euro3", k=1.2)
t0 = time.time(); [v.viewport().grab() for _ in range(3)]; print(f"     Neuzeichnen: {(time.time() - t0) / 3 * 1000:.0f} ms")
L.set_lang("en"); new(); ok("Englisch", "131 islands" in m.pad_info() and "four 4 mm holes" in m.pad_info(), m.pad_info())
ok("keine Fehler", not errs, errs); os._exit(0)
