"""Innenschaltbild von 7474 und 74123 (Funktionsblöcke). Aufruf: python3 t309.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, faulthandler
faulthandler.dump_traceback_later(120, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt309"); shutil.rmtree("/tmp/cfgt309", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QDialog
from PySide6.QtCore import QTimer
from PySide6.QtGui import QImage, QPainter, QPalette, QColor
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t309"; os.makedirs(OUT, exist_ok=True)
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, "" if c else x, flush=True)
app = QApplication([]); w = L.MainWindow(); w.resize(1400, 900); w.show(); app.processEvents(); m, v = w.model, w.view
BY = {L.DEFS[e[2]].get("id", "").split("_")[1]: e for e in L.LIB if L.category_of(e[2]) == "TTL ICs"}
ok("Elf Typen mit Schaltbild", sum(L.has_circuit(e[2]) for e in BY.values()) == 11 and not L.has_circuit("ic_dip_schmal"))
def hit(a, b):
    (x1, y1), (x2, y2) = a; (x3, y3), (x4, y4) = b; e = 1e-6
    return max(min(x1, x2), min(x3, x4)) <= min(max(x1, x2), max(x3, x4)) + e and max(min(y1, y2), min(y3, y4)) <= min(max(y1, y2), max(y3, y4)) + e
LABEL = {"7474": {"R": "/CLR", "D": "D", "": "CLK", "S": "/PRE", "Q": "Q", "/Q": "/Q"}, "74123": {"A": "A", "B": "B", "CLR": "/CLR", "Q": "Q", "/Q": "/Q", "C": "C", "RC": "RC"}}
LOW = {"7474": {"/CLR", "/PRE"}, "74123": {"/CLR", "A"}}
for no in ("7474", "74123"):
    tid = BY[no][2]; names = [r[1] for r in L.pinout_of(tid)[1]]; H, bs = L.blocks_of(tid); n = len(names); ports = [(k, q) for k, b in enumerate(bs, 1) for q in b["ports"]]
    ok(f"{no}: jeder Signalpin genau einmal", len(bs) == 2 and sorted(q["pin"] for _k, q in ports) == [i for i, x in enumerate(names, 1) if x not in ("VCC", "GND")])
    ok(f"{no}: Beschriftung passt zum Pin", all(names[q["pin"] - 1] == LABEL[no][q["label"]] + str(k) for k, q in ports), [(names[q["pin"] - 1], q["label"], k) for k, q in ports])
    ok(f"{no}: Kreis und Taktpfeil", all(q["not"] == (names[q["pin"] - 1][:-1] in LOW[no]) and q["clock"] == names[q["pin"] - 1].startswith("CLK") for _k, q in ports))
    ws = [q["wire"] for _k, q in ports]; segs = [list(zip(x, x[1:])) for x in ws]
    ok(f"{no}: Leitungen waagerecht oder senkrecht", all(a[0] == b[0] or a[1] == b[1] for s in segs for a, b in s))
    ok(f"{no}: Leitungen berühren sich nicht", not [1 for a in range(len(ws)) for b in range(a) for s in segs[a] for t in segs[b] if hit(s, t)])
    boxes = [(x + .01, y + .01, x + bw - .01, y + bh - .01) for x, y, bw, bh in (b["box"] for b in bs)]
    ok(f"{no}: keine Leitung durch einen Block", not [1 for s in segs for (x1, y1), (x2, y2) in s for a, b, c, d in boxes if max(min(x1, x2), a) < min(max(x1, x2), c) + 1e-9 and max(min(y1, y2), b) < min(max(y1, y2), d) + 1e-9])
    ok(f"{no}: innerhalb des Gehäuses, Blöcke getrennt", all(a > -.55 and c < n / 2 - .45 and b > .2 and d < H - .2 for a, b, c, d in boxes) and (boxes[0][2] < boxes[1][0] or boxes[0][3] < boxes[1][1] or boxes[1][3] < boxes[0][1]))
im = QImage(1300, 420, QImage.Format_RGB32); im.fill(QColor("white")); p = QPainter(im); x = 10
for no, wd, dark in (("7474", 200, 0), ("74123", 200, 0), ("7474", 200, 1), ("74123", 200, 1), ("74123", 400, 0)):
    s = L.GateSketch(BY[no][2], 60)
    if dark:
        pal = QPalette(); pal.setColor(QPalette.Text, QColor("white")); pal.setColor(QPalette.Base, QColor("#1e1e1e")); pal.setColor(QPalette.Window, QColor("#2b2b2b")); s.setPalette(pal)
    s.resize(wd, 10); s.fit_height(); p.drawPixmap(x, 10, s.grab()); x += wd + 15
p.end(); im.save(OUT + "/blocks.png")
m.reset(39, 27, 100, 70); v.refresh()
for no in ("7474", "74123"):
    e = BY[no]; c = v.make_comp(e, 3, 3 + 8 * len(m.components), 0, value=L.type_value(e[2])); m.next_id += 1; m.components.append(c); m.commit(); v.refresh(); v.sels = [("c", c["id"])]; w.update_props(); app.processEvents(); app.processEvents()
    s = [x for x in w.param_w.findChildren(L.GateSketch) if x.isVisible()]; ok(f"{no}: in den Eigenschaften", len(s) == 1 and s[0].height() > 100 and s[0].mapTo(w, s[0].rect().topRight()).x() <= w.width()); w.grab().save(f"{OUT}/props_{no}.png")
got = []
def peek(): d = app.activeModalWidget() or next(x for x in app.topLevelWidgets() if isinstance(x, QDialog) and x.isVisible()); got.append(len(d.findChildren(L.GateSketch))); d.grab().save(OUT + "/fenster.png"); d.reject()
QTimer.singleShot(300, peek); w.show_pinout(BY["7474"][2]); ok("Im Fenster Pinbelegung", got == [1])
D = L.DEFS[BY["7474"][2]]; keep = D["blocks"]
for bad in ([{}], [5], [{"box": [0, 0, 1, 1], "ports": [{"pin": 99, "at": [0, 0]}]}], [{"box": [0, 0, 1, 1], "ports": [{"pin": 1, "at": [.5, .5]}]}]): D["blocks"] = bad; ok("Fehlerhafte Angaben stören nicht", not L.has_circuit(BY["7474"][2]))
D["blocks"] = keep; os._exit(0)
