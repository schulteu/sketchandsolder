"""Linie vom Bauteil zur weit weggezogenen Beschriftung. Aufruf: python3 t118.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, faulthandler
faulthandler.dump_traceback_later(60, exit=True)
os.environ["QT_QPA_PLATFORM"] = "offscreen"; sys.path.insert(0, sys.argv[1])
os.environ["XDG_CONFIG_HOME"] = "/tmp/cfgt118"; shutil.rmtree("/tmp/cfgt118", ignore_errors=True)
import SketchAndSolder as L
from PySide6.QtCore import Qt, QPointF
from PySide6.QtTest import QTest
from PySide6.QtPrintSupport import QPrinter
from PySide6.QtWidgets import QApplication, QGraphicsLineItem
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t118"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n)
app = QApplication([]); w = L.MainWindow(); w.resize(1300, 850); w.show(); m = w.model; v = w.view; G = L.G
idx = lambda t: next(i for i, e in enumerate(L.LIB) if e[2] == t)
def put(t, x, y, val="", rot=0):
    c = v.make_comp(L.LIB[idx(t)], x, y, rot, value=val or L.type_value(t)); m.next_id += 1; m.components.append(c); return c
line = lambda c: v.name_line(c, L.comp_bbox(c), v.name_layout(c)[3])
drawn = lambda: [i for i in v.static if isinstance(i, QGraphicsLineItem) and i.zValue() == 4.9]
m.reset(L.holes_for(100), L.holes_for(70), 100, 70)
a = put("diode_1n4148_liegend", 5, 12); b = put("bc546_7_8_npn", 16, 12); e = put("elko_radial", 26, 12, "100 µF"); s = put("diode_1n4148_liegend", 30, 20, rot=1); m.commit(); v.sels = []; v.refresh(); v.fit(); v.set_tool("select")
ok("Standardplatz: keine Linie", not drawn() and not any(line(c) for c in m.components))
a["lbl"] = [0, 1.8]; v.refresh(); ok("Nah verschoben: keine Linie", not drawn())
q = v.name_layout(b)[3].center(); P = v.mapFromScene; z = q + QPointF(3 * G, 7 * G)
QTest.mousePress(v.viewport(), Qt.LeftButton, Qt.NoModifier, P(q)); QTest.mouseMove(v.viewport(), P(q + QPointF(40, 60))); QTest.mouseMove(v.viewport(), P(z)); n = len(drawn()); QTest.mouseRelease(v.viewport(), Qt.LeftButton, Qt.NoModifier, P(z))
ok("Linie schon beim Ziehen und danach", n == 2 and len(drawn()) == 2)
for c, d in ((a, (4, -7)), (e, (-3, -6)), (s, (-8, 1))): c["lbl"] = list(d)
m.commit(); v.sels = []; v.refresh()
for c in m.components:
    p, k = line(c); r = v.name_layout(c)[3]; hit = lambda q: v.hit_comp(c, q.x() / G, q.y() / G)
    ok(f"{c['ref']}: endet am Bauteil, beginnt am Text", hit(k) and not hit(k + (p - k) * 0.15) and not r.adjusted(1, 1, -1, -1).contains(p) and r.adjusted(-3, -3, 3, 3).contains(p))
p = P(line(b)[0] * 0.5 + line(b)[1] * 0.5); QTest.mouseClick(v.viewport(), Qt.LeftButton, Qt.NoModifier, p); ok("Linie ist nicht anklickbar", v.sels == [])
w.grab().save(f"{OUT}/oben.png"); v.set_mirror(True); ok("Loetseite mit Linie", len(drawn()) == 8); w.grab().save(f"{OUT}/unten.png"); v.set_mirror(False)
o = dict(L.MainWindow.print_opts, lists=False, plain=True); pr = w._make_printer(o); pr.setOutputFormat(QPrinter.PdfFormat); pr.setOutputFileName(f"{OUT}/d.pdf"); w.paint_print(pr, o)
import pymupdf as fitz
pg = fitz.open(f"{OUT}/d.pdf")[0]; pg.get_pixmap(dpi=200, clip=fitz.Rect(0, 0, 400, 560)).save(f"{OUT}/druck.png"); ok("Druck: gestrichelte Linien", sum(1 for g in pg.get_drawings() if g.get("dashes") not in (None, "", "[] 0")) >= 8)
v.sels = [("c", b["id"])]; v.reset_names(); ok("Zurueck am Standardplatz: Linie weg", len(drawn()) == 6)
sys.stdout.flush(); os._exit(0)
