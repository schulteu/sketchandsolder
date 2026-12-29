"""Beschriftung der Bauteile mit der Maus verschieben (beide Seiten, Rückgängig, Speichern, Druck).
Aufruf: python3 t111.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, json, time, faulthandler
faulthandler.dump_traceback_later(90, exit=True)
os.environ["QT_QPA_PLATFORM"] = "offscreen"; sys.path.insert(0, sys.argv[1])
os.environ["XDG_CONFIG_HOME"] = "/tmp/cfg111"; shutil.rmtree("/tmp/cfg111", ignore_errors=True)
import SketchAndSolder as L
from PySide6.QtCore import Qt, QPointF
from PySide6.QtTest import QTest
from PySide6.QtPrintSupport import QPrinter
from PySide6.QtWidgets import QApplication, QGraphicsSimpleTextItem
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t111"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n)
app = QApplication([]); w = L.MainWindow(); w.resize(1300, 850); w.show(); m = w.model; v = w.view; G = L.G
idx = lambda t: next(i for i, e in enumerate(L.LIB) if e[2] == t)
def fresh():
    m.reset(L.holes_for(100), L.holes_for(70), 100, 70); v.sels = []; v.refresh(); v.fit(); app.processEvents()
def put(t, x, y, val="", rot=0):
    c = v.make_comp(L.LIB[idx(t)], x, y, rot, value=val or L.type_value(t)); m.next_id += 1; m.components.append(c); m.commit(); v.refresh(); return c["id"]
P = lambda x, y: v.mapFromScene(QPointF(x * G, y * G))
def drag(a, b, mod=Qt.NoModifier, end=True):
    QTest.mousePress(v.viewport(), Qt.LeftButton, mod, P(*a)); mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    for q in (mid, b): QTest.mouseMove(v.viewport(), P(*q))
    if end: QTest.mouseRelease(v.viewport(), Qt.LeftButton, mod, P(*b))
    app.processEvents()
def ctr(i): r = v.name_layout(m.comp(i))[3]; return r.center().x() / G, r.center().y() / G
near = lambda a, b, d=0.3: abs(a[0] - b[0]) < d and abs(a[1] - b[1]) < d
drawn = lambda t: next(i.sceneBoundingRect() for i in v.static if isinstance(i, QGraphicsSimpleTextItem) and i.text() == t)
fresh(); a = put("diode_1n4148_liegend", 8, 8); b = put("bc546_7_8_npn", 20, 12); v.set_tool("select")
r0 = v.name_layout(m.comp(a))[3]; ok("Zeichnung = Greifflaeche", r0.adjusted(-2, -2, 2, 2).contains(drawn("D1")) and r0.adjusted(-2, -2, 2, 2).contains(drawn("1N4148")))
n = len(m.hist); p0 = ctr(a); pos = (m.comp(a)["x"], m.comp(a)["y"])
QTest.mouseClick(v.viewport(), Qt.LeftButton, Qt.NoModifier, P(*p0)); app.processEvents()
ok("Klick waehlt Bauteil, verschiebt nichts", v.sels == [("c", a)] and "lbl" not in m.comp(a) and len(m.hist) == n)
z = (p0[0] + 4, p0[1] + 5); drag(p0, z); ok("Ziehen verschiebt nur die Beschriftung", near(ctr(a), z) and (m.comp(a)["x"], m.comp(a)["y"]) == pos and len(m.hist) == n + 1)
ok("Neue Stelle gezeichnet", abs(drawn("D1").left() / G - (ctr(a)[0] - r0.width() / 2 / G)) < 0.1 and drawn("D1").top() < drawn("1N4148").top())
v.undo(); ok("Rueckgaengig", "lbl" not in m.comp(a) and near(ctr(a), p0, 0.01)); v.redo(); ok("Wiederholen", near(ctr(a), z))
s = m.dump(); m.load_file(s); v.refresh(); ok("Speichern und Laden", near(ctr(a), z)); d = json.loads(s); [c.pop("lbl", None) for c in d["components"]]; m.load_file(json.dumps(d)); ok("Alte Datei ohne lbl", near(ctr(a), p0, 0.01)); m.load_file(s); v.refresh()
q = ctr(a); drag((8, 8), (11, 10)); ok("Bauteil verschieben nimmt sie mit", (m.comp(a)["x"], m.comp(a)["y"]) == (11, 10) and near(ctr(a), (q[0] + 3, q[1] + 2), 0.01))
v.sels = [("c", a)]; q = ctr(a); drag(q, (q[0] + 2, q[1]), end=False); QTest.keyClick(v, Qt.Key_Escape); QTest.mouseRelease(v.viewport(), Qt.LeftButton, Qt.NoModifier, P(*q)); ok("Esc bricht ab", near(ctr(a), q, 0.01))
q = ctr(a); drag(q, (-9, -9)); r = v.name_layout(m.comp(a))[3]; ok("Bleibt auf der Platine", v.scene_.board_rect().contains(r)); v.undo()
q = ctr(a); w.act_mirror.trigger() if hasattr(w, "act_mirror") else v.set_mirror(True); app.processEvents(); ok("Loetseite: gleiche Stelle", v.mirror and near(ctr(a), q, 0.01) and near((drawn("D1").center().x() / G, drawn("D1").center().y() / G), q))
drag(q, (q[0] - 3, q[1] + 1)); ok("Ziehen auf der Loetseite", near(ctr(a), (q[0] - 3, q[1] + 1))); v.grab().save(f"{OUT}/loetseite.png")
w.act_mirror.trigger() if hasattr(w, "act_mirror") else v.set_mirror(False); app.processEvents(); ok("Gilt fuer beide Seiten", not v.mirror and near(ctr(a), (q[0] - 3, q[1] + 1)))
o0 = v.name_offset(m.comp(a)); v.sels = [("c", a)]; v.mirror_sel(False); o1 = v.name_offset(m.comp(a)); ok("Spiegeln nimmt sie mit", abs(o0[0] + o1[0]) < 0.01 and abs(o0[1] - o1[1]) < 0.01)
for _ in range(8): v.rotate(1)
ok("8 x 45 Grad", near(v.name_offset(m.comp(a)), o1, 0.01))
v.copy_selected(quiet=True); v.paste((3, 20)); c = m.comp(v.sels[0][1]); ok("Kopie behaelt die Lage", c["id"] != a and c["lbl"] == m.comp(a)["lbl"])
v.sels = [("c", a)]; act = {x.text(): x for x in v.context_menu().actions()}[L.T("Beschriftung an Standardplatz")]; ok("Menue aktiv", act.isEnabled()); act.trigger(); ok("Zurueck an Standardplatz", "lbl" not in m.comp(a))
ok("Menue danach grau", not {x.text(): x for x in v.context_menu().actions()}[L.T("Beschriftung an Standardplatz")].isEnabled())
# Vorrang: Beschriftung vor Bauteil und Draht, Griff eines markierten Drahts vor Beschriftung
fresh(); a = put("diode_1n4148_liegend", 8, 8); q = ctr(a); hx, hy = round(q[0]), round(q[1]); m.wires.append({"a": [hx, hy], "b": [hx, 20], "color": "#e63946", "layer": "top"}); m.commit(); v.sels = []; v.refresh()
if v.name_layout(m.comp(a))[3].contains(QPointF(hx * G, hy * G)):
    drag((hx, hy), (hx + 3, hy)); ok("Beschriftung vor Draht", "lbl" in m.comp(a) and m.wires[0]["a"] == [hx, hy]); v.undo()
    v.sels = [("w", 0)]; v.refresh(); drag((hx, hy), (hx + 3, hy)); ok("Griff des markierten Drahts vor Beschriftung", "lbl" not in m.comp(a) and m.wires[0]["a"] == [hx + 3, hy])
else: ok("Testaufbau Draht unter Beschriftung", False)
q = ctr(a); drag(q, (q[0] + 3, q[1]), mod=Qt.ShiftModifier); ok("Umschalt zieht keine Beschriftung", "lbl" not in m.comp(a))
# dichte Reihe, Ansicht und Druck
fresh(); ids = [put("cap", x, 12, "100 nF", 2) for x in range(6, 24, 3)]; put("diode_1n4148_liegend", 6, 6)
for i in ids[1::2]: q = ctr(i); drag(q, (q[0], q[1] + 5.5))
ok("Reihe: jede zweite Beschriftung unten", all("lbl" in m.comp(i) for i in ids[1::2])); w.grab().save(f"{OUT}/fenster.png")
v.sels = []; o = dict(L.MainWindow.print_opts, lists=False, plain=True); pr = w._make_printer(o); pr.setOutputFormat(QPrinter.PdfFormat); pr.setOutputFileName(f"{OUT}/d.pdf"); w.paint_print(pr, o)
import pymupdf as fitz
pg = fitz.open(f"{OUT}/d.pdf")[0]; pg.get_pixmap(dpi=130).save(f"{OUT}/druck.png"); ws = {}; [ws.setdefault(x[4], x) for x in pg.get_text("words")]
ok("Druck: verschobene Beschriftung", ws["C2"][1] - ws["C1"][1] > 20 and abs(ws["C3"][1] - ws["C1"][1]) < 1)
fresh(); [put("bc546_7_8_npn", 2 + 3 * (k % 11), 3 + 4 * (k // 11)) for k in range(60)]; t = time.perf_counter(); [v.name_at(20.3, 25.2) for _ in range(10)]; ms = (time.perf_counter() - t) * 100; print(f"     Suche bei 60 Bauteilen: {ms:.1f} ms"); ok("Schnell genug", ms < 25)
sys.stdout.flush(); os._exit(0)
