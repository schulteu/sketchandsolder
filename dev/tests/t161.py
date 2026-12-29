"""Pad-Platine fertigen: G-Code nachfahren (Simulation), Umriss mit Stegen, Ätz-PDF nachmessen, Dialog. Aufruf: python3 t161.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, re, math, faulthandler
faulthandler.dump_traceback_later(100, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt161"); shutil.rmtree("/tmp/cfgt161", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
import numpy as np, pymupdf
from collections import Counter
from pathlib import Path
from PySide6.QtWidgets import QApplication, QFileDialog, QMessageBox
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t161"; os.makedirs(OUT, exist_ok=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a))
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
app = QApplication([]); w = L.MainWindow(); w.show(); m = w.model
def new(W, H, n=2, gap=.8): o = {"w": W, "h": H, "kind": "pad", "strip_dir": "h", "pad_n": n, "pad_gap": gap}; m.set_kind(o); m.reset(*L.board_grid(o), W, H)
O = dict(tool="cyl", dia=.8, tip=.2, angle=30, depth=.15, feed=150, plunge=40, rpm=10000, outline=True, thick=1.6, out_dia=2.0, out_step=.4)
def run(text):
    """Eigener kleiner GRBL-Leser: Liste (Befehl, von, nach). Prüft dabei Form und Sicherheit."""
    pos, spin, segs, bad = [0, 0, 5.0], 0, [], []
    for ln in text.splitlines():
        if len(ln) > 78 or not ln.isascii(): bad.append(ln)
        if ln.startswith("("): bad += [ln] if not re.fullmatch(r"\([^()]*\)", ln) else []; continue
        ws = re.findall(r"([A-Z])(-?\d+(?:\.\d+)?)", ln)
        if "".join(a + b for a, b in ws) != ln.replace(" ", ""): bad.append(ln)
        d = dict(ws); c = ln.split()[0]
        if c == "M3": spin = float(d["S"])
        if c in ("G0", "G1"):
            to = [float(d.get(k, pos[i])) for i, k in enumerate("XYZ")]
            if c == "G0" and to[:2] != pos[:2] and min(pos[2], to[2]) < 1: bad.append("Eilgang im Material: " + ln)
            if c == "G1" and (not spin or "F" not in d): bad.append(ln)
            segs.append((c, pos, to)); pos = to
    return segs, bad, text.splitlines()[-1] == "M30" and pos[2] >= 1
def cut(segs, dia, W, H, res=.05):
    """Platine von oben als Bild: True = Kupfer steht noch."""
    ny, nx = round(H / res), round(W / res); Y, X = np.mgrid[0:ny, 0:nx]; X = (X + .5) * res; Y = (Y + .5) * res; keep = np.ones((ny, nx), bool)
    for c, a, b in segs:
        if c == "G1" and max(a[2], b[2]) < 0:
            x0, x1 = sorted((a[0], b[0])); y0, y1 = sorted((a[1], b[1])); d = np.hypot(np.maximum(0, np.maximum(x0 - X, X - x1)), np.maximum(0, np.maximum(y0 - Y, Y - y1))); keep &= d > dia / 2 - 1e-6
    return keep
def islands(k):
    lab = np.zeros(k.shape, int); n = 0; out = []
    for s in zip(*np.nonzero(k)):
        if lab[s]: continue
        n += 1; lab[s] = n; st = [s]; c = 0; ys = [s[0], s[0]]; xs = [s[1], s[1]]
        while st:
            y, x = st.pop(); c += 1; ys = [min(ys[0], y), max(ys[1], y)]; xs = [min(xs[0], x), max(xs[1], x)]
            for q in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= q[0] < k.shape[0] and 0 <= q[1] < k.shape[1] and k[q] and not lab[q]: lab[q] = n; st.append(q)
        out.append((c, ys[1] - ys[0] + 1, xs[1] - xs[0] + 1))
    return out
new(160, 100); mv = L.isolation_moves(m, O); segs, bad, end = run(L.gcode(mv, 10000, ["Test"])); lines = L.isolation_lines(m, .8); ln, mi = L.moves_stats(mv)
ok("Europakarte: 32 + 20 Schnitte", len(lines) == 52, len(lines)); ok("G-Code gültig, kein Eilgang im Material", not bad and end, bad[:3]); print(f"     {ln / 1000:.2f} m, {mi:.0f} min")
ok("Alles auf der Platine", all(.4 <= q[0] <= 159.6 and .4 <= q[1] <= 99.6 for a in lines for q in a))
# nachgefräste Inseln: Anzahl und Größe, verschiedene Fräser und Größen
for n, gap, o in ((2, .8, {}), (2, .8, {"dia": .5}), (2, .8, {"dia": .2}), (1, .5, {"tool": "v"}), (3, 1.2, {"dia": 1.0})):
    new(31.5, 24, n, gap); q = {**O, **o}; wd = L.mill_width(q); segs, bad, end = run(L.gcode(L.isolation_moves(m, q), 1, [])); isl = islands(cut(segs, wd, 31.5, 24)); size = n * 2.54 - gap; pads = [i for i in isl if abs(i[1] * .05 - size) < .11 and abs(i[2] * .05 - size) < .11]
    ok(f"Raster {n}, Spalt {gap}, Schnitt {wd:.2f}: {m.cols // n * (m.rows // n)} Inseln von {size:.2f} mm + Rahmen", len(pads) == m.cols // n * (m.rows // n) and len(isl) == len(pads) + 1 and not bad and end, (len(pads), Counter(isl).most_common(4), bad[:2]))
try: L.isolation_lines(m, 1.3); ok("Zu breiter Fräser abgelehnt", False)
except ValueError: ok("Zu breiter Fräser abgelehnt", True)
# Umriss: Platine unversehrt, vier Stege, sonst durch
new(31.5, 24); segs, bad, end = run(L.gcode(L.outline_moves(m, O), 1, [])); ok("Umriss gültig", not bad and end, bad[:3])
inside = [s for s in segs if s[0] == "G1" and any(-.999 < q[0] < 32.499 and -.999 < q[1] < 24.999 for q in s[1:])]; ok("Fräser bleibt außerhalb der Platine", not inside, inside[:2])
deep = [s for s in segs if s[0] == "G1" and max(s[1][2], s[2][2]) < -1.6]; tabs = [s for s in segs if s[0] == "G1" and s[1][2] == s[2][2] == -1.0 and abs(math.dist(s[1], s[2]) - 5) < 1e-6]; ok("Tiefste Runde 1,8 mm, vier Stege", min(s[2][2] for s in segs) == -1.8 and len(tabs) >= 4 and len({(s[1][0], s[1][1]) for s in tabs}) == 4, (len(tabs), tabs[:2]))
top = [s for s in segs if s[0] == "G1" and s[1][2] > s[2][2] and s[2][2] < -1.6 and s[1][2] >= 0]; ok("Zustellung höchstens 0,4 mm je Runde", all(a[1][2] - a[2][2] <= .81 for a in segs if a[0] == "G1" and a[1][2] <= 0) and not top)
# PDF nachmessen
def measure(f, dpi=600):
    pg = pymupdf.open(f)[0]; px = pg.get_pixmap(dpi=dpi, colorspace="gray"); a = np.frombuffer(px.samples, np.uint8).reshape(px.h, px.stride)[:, :px.w] < 128; return a, 25.4 / dpi, pg
new(160, 100); f = OUT + "/etch.pdf"; L.write_etch_pdf(m, f, "Test"); a, r, pg = measure(f); ok("PDF: A4 hoch", abs(pg.rect.width / 72 * 25.4 - 210) < .3 and abs(pg.rect.height / 72 * 25.4 - 297) < .3, pg.rect)
row = a[int((98.5 + 100 / 2) / r)]; e = np.flatnonzero(np.diff(row.astype(int))) * r; wd = np.diff(e)[::2]; gp = np.diff(e)[1::2]; ok("PDF: 31 Pads je Reihe, 4,28 mm, Spalt 0,8 mm", len(wd) == 31 and abs(wd - 4.28).max() < .09 and abs(gp - .8).max() < .09 and abs((e[-1] - e[0]) - (31 * 5.08 - .8)) < .1, (len(wd), wd[:3], gp[:3]))
ok("PDF symmetrisch, Spiegeln unnötig", abs((e[0] + e[-1]) / 2 - 105) < .1, (e[0] + e[-1]) / 2)
bar = a[int((98.5 + 108) / r) - 3:int((98.5 + 108) / r) + 4].any(0); i = np.flatnonzero(bar); ok("Prüfstrecke 50 mm", abs((i[-1] - i[0]) * r - 50) < .2, (i[-1] - i[0]) * r)
L.write_etch_pdf(m, OUT + "/neg.pdf", "Test", True); b, _, _ = measure(OUT + "/neg.pdf"); y0, y1, x0, x1 = (int(v / r) for v in (99.5, 197.5, 26, 184)); ok("Negativ ist die Umkehrung", (a[y0:y1, x0:x1] != b[y0:y1, x0:x1]).mean() > .99)
new(260, 160); L.write_etch_pdf(m, OUT + "/quer.pdf"); _, _, pg = measure(OUT + "/quer.pdf", 72); ok("A4 quer", abs(pg.rect.width / 72 * 25.4 - 297) < .5, pg.rect)
new(300, 250); L.write_etch_pdf(m, OUT + "/big.pdf"); _, _, pg = measure(OUT + "/big.pdf", 72); ok("Große Platine: größeres Blatt", abs(pg.rect.width / 72 * 25.4 - 328) < .5, pg.rect)
# Dialog
new(160, 100); before = m.dump(); d = L.FabDialog(w); d.show(); app.processEvents(); ok("Dialog: Vorschlag", "52 Schnitte" in d.result.text() and d.mill_btn.isEnabled(), d.result.text()); d.grab().save(OUT + "/mill.png")
d.dia.setValue(1.0); ok("Zu dicker Fräser gesperrt", not d.mill_btn.isEnabled() and "0,80" in d.result.text(), d.result.text()); d.reset_btn.click(); ok("Zurücksetzen", d.mill_btn.isEnabled() and d.dia.value() == .8)
d.tool.setCurrentIndex(1); ok("V-Stichel: Felder und mehrere Bahnen", not d.dia.isVisible() and d.tip.isVisible() and int(re.search(r"(\d+) Schnitte", d.result.text())[1]) > 52, d.result.text()); d.tool.setCurrentIndex(0); d.outline.setChecked(True); app.processEvents(); d.grab().save(OUT + "/mill2.png")
said = []; QMessageBox.information = staticmethod(lambda *a: said.append(a[2])); ask = []; QMessageBox.question = staticmethod(lambda *a: ask.append(a[2]) or QMessageBox.No)
QFileDialog.getSaveFileName = staticmethod(lambda *a: (OUT + "/x_isolation", "")); [Path(OUT, n).unlink(missing_ok=True) for n in ("x_isolation.nc", "x_outline.nc")]; d.mill_btn.click(); ok("Zwei Dateien gespeichert", all(Path(OUT, n).stat().st_size > 300 for n in ("x_isolation.nc", "x_outline.nc")) and said); Path(OUT, "x_isolation.nc").unlink(); d.mill_btn.click(); ok("Vorhandene Umrissdatei nur nach Rückfrage", len(ask) == 1 and not Path(OUT, "x_isolation.nc").exists())
QFileDialog.getSaveFileName = staticmethod(lambda *a: (OUT + "/y.pdf", "")); d.tabs.setCurrentIndex(1); app.processEvents(); d.grab().save(OUT + "/etchtab.png"); d.etch_btn.click(); ok("PDF gespeichert", Path(OUT, "y.pdf").exists()); d.feed.setValue(222); d.reject(); d = L.FabDialog(w); ok("Eingaben gemerkt", d.feed.value() == 222 and d.outline.isChecked()); ok("Projekt unverändert", m.dump() == before)
m.kind = "dot"; said.clear(); w.open_fab(); ok("Lochraster: nur Hinweis", len(said) == 1); m.kind = "pad"
src = open(sys.argv[1] + "/SketchAndSolder.py", encoding="utf-8").read(); part = src[src.index("MILL_SAFE_Z ="):src.index("MANUAL = ")]; import ast
tree = ast.parse(part); miss = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "T" and isinstance(n.args[0], ast.Constant) and n.args[0].value not in L.EN]; ok("Alles übersetzt", not miss, miss)
L.set_lang("en"); d = L.FabDialog(w); ok("Englisch", "52 cuts" in d.result.text() or "cuts" in d.result.text(), d.result.text())
ok("keine Fehler", not errs); os._exit(0)
