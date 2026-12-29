"""Innenschaltbild der Gatter-ICs. Aufruf: python3 t308.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, faulthandler
faulthandler.dump_traceback_later(120, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt308"); shutil.rmtree("/tmp/cfgt308", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QDialog
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QImage, QPainter, QPalette, QColor
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t308"; os.makedirs(OUT, exist_ok=True)
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, "" if c else x, flush=True)
app = QApplication([]); w = L.MainWindow(); w.resize(1400, 900); w.show(); app.processEvents(); m, v = w.model, w.view
NOS = "7400 7402 7404 7408 7410 7414 7420 7432 7486".split(); BY = {L.DEFS[e[2]].get("id", "").split("_")[1]: e for e in L.LIB if L.category_of(e[2]) == "TTL ICs"}
ok("Genau neun Typen mit Schaltbild", sorted(k for k, e in BY.items() if L.gates_of(e[2])[1]) == sorted(NOS))
segs = lambda line: list(zip(line, line[1:]))
def hit(a, b):                                                              # berühren sich zwei achsparallele Strecken?
    (x1, y1), (x2, y2) = a; (x3, y3), (x4, y4) = b; e = 1e-6
    return max(min(x1, x2), min(x3, x4)) <= min(max(x1, x2), max(x3, x4)) + e and max(min(y1, y2), min(y3, y4)) <= min(max(y1, y2), max(y3, y4)) + e
for no in NOS:
    tid = BY[no][2]; names, gs = L.gates_of(tid); used = [q for _k, i, o in gs for q in [*i, o]]; lay = L.gate_layout(len(names), gs)
    ok(f"{no}: jeder Signalpin genau einmal", sorted(used) == [i for i, n in enumerate(names, 1) if n not in ("VCC", "GND", "NC")])
    ok(f"{no}: Gatter passen zur Belegung", all(names[o - 1] == f"{k}Y" and all(names[q - 1][0] == str(k) for q in i) for k, (_k, i, o) in enumerate(gs, 1)))
    end = lambda q: ((q - 1, 0.0) if q <= 7 else (14 - q, L.GateSketch.H)); wires = [x for g in lay for x in g["wires"]]
    ok(f"{no}: Leitungen enden an ihren Pins", all([x[0] for x in g["wires"][:-1]] + [g["wires"][-1][-1]] == [end(q) for q in [*i, o]] for g, (_k, i, o) in zip(lay, gs)))
    ok(f"{no}: Leitungen berühren sich nicht", not [1 for a in range(len(wires)) for b in range(a) for s in segs(wires[a]) for t in segs(wires[b]) if hit(s, t)])
    boxes = [(x + .01, y + .01, x + bw - .01, y + bh - .01) for g in lay for x, y, bw, bh in [g["box"]]]
    ok(f"{no}: keine Leitung durch ein Symbol", not [1 for x in wires for (x1, y1), (x2, y2) in segs(x) for a, b, c, d in boxes if max(min(x1, x2), a) < min(max(x1, x2), c) + 1e-9 and max(min(y1, y2), b) < min(max(y1, y2), d) + 1e-9])
    ok(f"{no}: innerhalb des Gehäuses", all(-0.55 < x < 6.55 for g in wires for x, _y in g) and all(a > -0.55 and c < 6.55 and b > 0.2 and d < L.GateSketch.H - .2 for a, b, c, d in boxes))
def sheet(name, dark=False, wd=220):
    im = QImage(3 * (wd + 20), 3 * 260, QImage.Format_RGB32); im.fill(QColor("#2b2b2b") if dark else QColor("white")); p = QPainter(im)
    for k, no in enumerate(NOS):
        s = L.GateSketch(BY[no][2], 60)
        if dark:
            pal = QPalette(); pal.setColor(QPalette.Text, QColor("white")); pal.setColor(QPalette.Base, QColor("#1e1e1e")); pal.setColor(QPalette.Window, QColor("#2b2b2b")); s.setPalette(pal)
        s.resize(wd, 10); s.fit_height(); p.drawPixmap(k % 3 * (wd + 20) + 10, k // 3 * 260 + 5, s.grab())
    p.end(); im.save(f"{OUT}/{name}.png")
sheet("din"); sheet("din_dunkel", True)
def put(tid, x, y):
    c = v.make_comp(BY[tid], x, y, 0, value=L.type_value(BY[tid][2])); m.next_id += 1; m.components.append(c); m.commit(); v.refresh(); return c
def sk(win): return win.findChildren(L.GateSketch)
m.reset(39, 27, 100, 70); v.refresh(); a, b = put("7400", 3, 3), put("7490", 14, 3)
v.sels = [("c", a["id"])]; w.update_props(); app.processEvents(); app.processEvents(); s = sk(w.param_w)
ok("In den Eigenschaften, volle Breite sichtbar", len(s) == 1 and s[0].isVisible() and s[0].height() > 100 and s[0].mapTo(w, s[0].rect().topRight()).x() <= w.width()); w.grab().save(OUT + "/props.png")
v.sels = [("c", b["id"])]; w.update_props(); app.processEvents(); app.processEvents(); ok("7490 ohne Schaltbild", not [x for x in sk(w.param_w) if x.isVisible()])
got = []
def peek(): d = app.activeModalWidget() or next(x for x in app.topLevelWidgets() if isinstance(x, QDialog) and x.isVisible()); got.append(len(sk(d))); d.grab().save(OUT + "/fenster.png"); d.reject()
QTimer.singleShot(300, peek); w.show_pinout(BY["7410"][2]); ok("Im Fenster Pinbelegung", got == [1])
D = L.DEFS[BY["7400"][2]]; keep = D["gates"]; D["gates"] = [{"kind": "x"}, {"kind": "nand", "in": [1, 99], "out": 3}, 5]; ok("Fehlerhafte Einträge stören nicht", L.gates_of(BY["7400"][2])[1] == []); D["gates"] = keep
L.set_lang("en"); sheet("us"); ok("Englisch", L.T("Innenschaltung") == "Internal circuit"); os._exit(0)
