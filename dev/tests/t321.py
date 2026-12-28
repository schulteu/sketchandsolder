"""SMA-Buchse für die Platinenkante: Insel bis zum Rand, Netz, Kurzschluss, Fräsen, Ätzen, Gerber, Speichern, Auswahlfenster. Aufruf: python3 t321.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, json, zipfile, re, faulthandler
faulthandler.dump_traceback_later(100, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt321"); shutil.rmtree("/tmp/cfgt321", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SolderCraft as L, pymupdf, numpy as np
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QImage, QPainter
from PySide6.QtCore import Qt, QRectF, QTimer
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t321"; os.makedirs(OUT, exist_ok=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a))
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
app = QApplication([]); w = L.MainWindow(); w.resize(1500, 950); w.show(); app.processEvents(); m, v = w.model, w.view; G, K = L.GROUND, L.SMA_EDGE
ok("Bibliothek fehlerfrei", not L.LIB_ERRORS and K in L.DEFS)
def new(ground=4, W=80, H=50, n=2, mount=True, left=K, right=K):
    o = {"w": W, "h": H, "kind": "pad", "strip_dir": "h", "pad_n": n, "pad_gap": .5 if ground else .8, "pad_ground": ground, "mount": mount}; m.components, m.wires = [], []; m.set_kind(o); m.reset(*L.board_grid(o), W, H); w.place_edges({"left": left, "right": right}, {}); m.commit(); v.sel = None; return L.edge_parts(m)
for g in (4, 3, 0):
    for W, H in ((160, 100), (80, 50), (100, 160), (70, 40), (83, 47)):
        e = new(g, W, H); on = {s: [m.pad_at(p) for p in L.comp_pins(c)] for s, c in e.items()}; body = {s: L.comp_bbox(c) for s, c in e.items()}
        edge = (-m.board_mm(0, 0)[0] / 2.54, m.cols - 1 + m.board_mm(0, 0)[0] / 2.54); face = [min(q[0] for s in L.comp_shapes(e["left"]) if s[0] == "poly" for q in s[1]) + (1.905 + 9.525) / 2.54, max(q[0] for s in L.comp_shapes(e["right"]) if s[0] == "poly" for q in s[1]) - (1.905 + 9.525) / 2.54]
        ok(f"Raster {g}, {W} × {H}: Mittelkontakt auf Insel, Beine getrennt davon", set(e) == {"left", "right"} and all(isinstance(q[0], tuple) and q[0] not in q[1:] and (not g or q[1:] == [G, G]) for q in on.values()) and not L.find_pad_clashes(m) and not L.find_mount_clashes(m), (on, e))
        ok("   Links und rechts auf derselben Inselreihe", on["left"][0][1] == on["right"][0][1], on)
        ok("   Körper sitzt an der Kante", all(abs(a - b) < .04 for a, b in zip(face, edge)), (face, edge))
# Insel, Netz, Kurzschluss
e = new(); L1 = L.comp_pins(e["left"])[0]; i, j = m.pad_at(L1); q = m.pad_rect(i, j); ok("Insel reicht bis zur Kante, Gegenseite unverändert", i == 0 and abs(m.board_mm(q.left(), 0)[0]) < 1e-6 and abs(q.height() * 2.54 - 4.58) < 1e-6 and m.island_sides(0, j) == {"left"} and not m.island_sides(1, j), q)
net = L.compute_net(m, L1)[0]; ok("Netz: ganze Insel, keine Masse", L1 in net and all(m.pad_at(p) == (i, j) for p in net) and len(net) == 2 * (m.pad_start()[0] + 2), net); gnd = L.compute_net(m, L.comp_pins(e["left"])[1])[0]; ok("Masse bleibt ein Netz", m.ground_spots() - gnd <= {(x, y) for x in (0, m.cols - 1) for y in (0, m.rows - 1)} and gnd <= m.ground_spots() and L.comp_pins(e["right"])[1] in gnd)
ok("Mitte der Buchse auf der Mitte der Insel", abs(sum(p[1] for p in L.comp_pins(e["left"])[1:]) / 2 - q.center().y()) < 1e-6)
spots = len(m.ground_spots()); s = m.dump(); c = e["left"]; d = 1 if m.has_pad(0, j + 1) else -1; c["y"] += d; ok("Eine Reihe verschoben: gemeldet", bool(L.find_pad_clashes(m))); c["y"] += 3 * d; ok("Ein Raster weiter: Verlängerung wandert mit", m.pad_at(L.comp_pins(c)[0]) == (0, j + d) and not m.island_sides(0, j) and len(m.ground_spots()) == spots, m.pad_at(L.comp_pins(c)[0])); m.components.remove(c); ok("Gelöscht: Insel wieder normal", not m.island_sides(0, j) and len(m.ground_spots()) == spots + 2 * m.pad_start()[0])
m.load_str(s); ok("Speichern und Laden", m.dump() == s and m.pad_at(L1) == (i, j) and set(json.loads(s)) == set(json.loads(s)) - {"island_sides"})
for rot, side in ((0, "bottom"), (4, "top")):
    e = new(left=None, right=None); a, b = m.pad_start(); c = v.make_comp(next(t for t in L.LIB if t[2] == K), a + 4 * 3 + (rot == 4), m.rows - 1 if rot == 0 else 0, rot); m.components.append(c); on = [m.pad_at(p) for p in L.comp_pins(c)]; ok(f"Von Hand an der Kante {side}", isinstance(on[0], tuple) and side in m.island_sides(*on[0]) and on[1:] == [G, G], on)
# Fertigen
new(); W, H = 80, 50; sides = [k for k in m.pads() if m.island_sides(*k)]; ok("Zwei verlängerte Inseln", len(sides) == 2, sides)
ls = L.isolation_lines(m, .5); ok("Fräsbahn läuft über die Kante hinaus", len(ls) == len(m.pads()) and abs(min(p[0] for l in ls for p in l) + 1) < 1e-6 and abs(max(p[0] for l in ls for p in l) - W - 1) < 1e-6 and min(p[1] for l in ls for p in l) > 0)
res = .05; want = np.ones((round(H / res), round(W / res)), bool)
for k in m.pads():
    for grow, val in ((m.pad_gap, False), (0, True)): r = m.pad_rect(*k, grow); x0, y0, x1, y1 = (round(z / res) for z in (*m.board_mm(r.left(), r.top()), *m.board_mm(r.right(), r.bottom()))); want[max(0, y0):y1, max(0, x0):x1] = val
cut = np.ones_like(want)
for l in ls:
    for (ax, ay), (bx, by) in zip(l, l[1:]): x0, x1, y0, y1 = (max(0, round(z / res)) for z in (min(ax, bx) - .25, max(ax, bx) + .25, min(ay, by) - .25, max(ay, by) + .25)); cut[y0:y1, x0:x1] = False
ok("Gefrästes Kupfer wie gezeichnet", (cut[::-1] != want).mean() < .003, (cut[::-1] != want).mean())
for neg in (False, True):
    L.write_etch_pdf(m, OUT + "/etch.pdf", "Test", neg); x = pymupdf.open(OUT + "/etch.pdf")[0].get_pixmap(dpi=508, colorspace="gray"); A = np.frombuffer(x.samples, np.uint8).reshape(x.h, x.stride)[:, :x.w] < 128; oy, ox = (round(z) for z in ((x.h - H / res) / 2, (x.w - W / res) / 2)); B = A[oy:oy + want.shape[0], ox:ox + want.shape[1]]; y = round(H / 2 / res); ok(f"Ätzvorlage negativ={neg}", (B != (want ^ neg)).mean() < .02 and not A[oy + 300:oy + 700, ox - 12:ox - 4].any(), (B != (want ^ neg)).mean())
L.write_board_zip(OUT + "/b.zip", m); z = zipfile.ZipFile(OUT + "/b.zip"); cu = z.read("b-F_Cu.gtl").decode(); ap = {k: tuple(map(float, d.split("X"))) for k, d in re.findall(r"%ADD(\d+)R,([\d.X]+)\*%", cu)}; cur = None; xs = []
for ln in cu.splitlines():
    if re.fullmatch(r"D\d+\*", ln): cur = ln[1:-1]
    elif ln.endswith("D03*") and cur in ap: xs.append((int(re.match(r"X(-?\d+)", ln)[1]) / 1e6 - ap[cur][0] / 2, ap[cur]))
ok("Gerber: Insel endet 0,3 mm vor der Kante", any(abs(x - .3) < 1e-3 and 5 < d[0] < 15 and abs(d[1] - 4.58) < .01 for x, d in xs) and z.read("b-F_Mask.gts"), xs[:4])
# Fenster
def drive(f, new=False):
    def go(): d = w._board_dialog; f(d); app.processEvents(); d.grab().save(OUT + "/dialog.png"); seen.append((d.hint.text(), d.options()["rf"])); d.accept()
    QTimer.singleShot(100, go); w.new_file() if new else w.board_size(); app.processEvents()
seen = []; w.edit_project_data = lambda *a, **k: False; w.confirm_discard = lambda *a: True
def go(d):
    d.cards["pad"].click(); d.ground.setChecked(True); d.mount.setChecked(True); d.own.setChecked(True); d.sw.setValue(80); d.sh.setValue(50)
    for s in d.rf: d.rf[s].setCurrentIndex(d.rf[s].findData(K)); d.on_rf(s)
drive(go, True); ok("Aus dem Fenster gesetzt, Hinweis nennt sie", {c["type"] for c in m.components} == {K} and len(m.components) == 2 and "Nimm dafür" in seen[-1][0], seen); a = m.dump(); drive(lambda d: None); ok("Erneut OK ändert nichts", m.dump() == a)
drive(lambda d: d.sw.setValue(83)); e = L.edge_parts(m); ok("Andere Breite: beide wieder genau an der Kante", all(c["p"]["e"] == round(m.board_mm(0, 0)[0] * 10) for c in e.values()) and len(e) == 2 and not L.find_pad_clashes(m), e)
drive(lambda d: d.cards["dot"].click()); ok("Lochraster: entfällt", not m.components and "SMA-Buchse Platinenkante" in seen[-1][0], seen[-1]); v.undo()
d = L.BoardDialog(w, True); d.cards["dot"].click(); ok("Lochraster ohne Wunsch: kein Hinweis", not d.hint.text(), d.hint.text())
d = L.BoardDialog(w, True); go(d); d.sw.setValue(70); d.sh.setValue(30); ok("Bohrungen lassen keine Insel am Rand: kein Platz", "Kein Platz" in d.hint.text() and d.options()["rf"]["left"] is None, d.hint.text())
drive(go, True); v.refresh(); v.fit(); app.processEvents(); w.grab().save(OUT + "/fenster.png")
def shot(name, mirror=False, plain=False, k=2.4):
    v.mirror, v.scene_.plain, v.scene_.printing = mirror, plain, plain; v.refresh(); app.processEvents(); b = v.ext_rect(); im = QImage(int(b.width() * k), int(b.height() * k), QImage.Format_RGB32); im.fill(Qt.white); p = QPainter(im); p.setRenderHint(QPainter.Antialiasing); v.scene_.render(p, QRectF(im.rect()), b); p.end(); im.save(f"{OUT}/{name}.png"); v.mirror = v.scene_.plain = v.scene_.printing = False; v.refresh()
shot("tinte", plain=True); shot("rueck", True); c = m.components[1]; c["y"] += 4 * (1 if m.has_pad(0, m.pad_at(L.comp_pins(c)[0])[1] + 1) else -1); f = L.FabDialog(w); f.show(); app.processEvents(); f.grab().save(OUT + "/fab.png"); f.reject()
L.set_lang("en"); ok("Englisch", L.T("SMA-Buchse Platinenkante") == "SMA jack edge mount" and "edge mount" in L.T("Nimm dafür die „SMA-Buchse Platinenkante“."))
ok("keine Fehler", not errs, errs); os._exit(0)
