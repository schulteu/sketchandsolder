"""Menüpunkt „Beschriftungen anordnen“. Aufruf: python3 t115.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, json, time, itertools, faulthandler
faulthandler.dump_traceback_later(90, exit=True)
os.environ["QT_QPA_PLATFORM"] = "offscreen"; sys.path.insert(0, sys.argv[1])
os.environ["XDG_CONFIG_HOME"] = "/tmp/cfg115"; shutil.rmtree("/tmp/cfg114", ignore_errors=True)
import SketchAndSolder as L
from PySide6.QtCore import Qt, QPointF
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication
from PySide6.QtPrintSupport import QPrinter
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t115"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n)
app = QApplication([]); w = L.MainWindow(); w.resize(1300, 850); w.show(); m = w.model; v = w.view; G = L.G
idx = lambda t: next(i for i, e in enumerate(L.LIB) if e[2] == t)
def fresh(): m.reset(L.holes_for(100), L.holes_for(70), 100, 70); v.sels = []; v.refresh(); v.fit()
def put(t, x, y, val="", rot=0):
    c = v.make_comp(L.LIB[idx(t)], x, y, rot, value=val or L.type_value(t)); m.next_id += 1; m.components.append(c); m.commit(); return c["id"]
def clashes():
    """Paare sich überdeckender Beschriftungen und Beschriftungen auf Pins, je Seite."""
    n = []
    for side in (False, True):
        v.mirror = side; rs = [(c["id"], v.name_layout(c)[3]) for c in m.components if v.name_layout(c)]
        n += [(a, b) for (a, p), (b, q) in itertools.combinations(rs, 2) if p.intersects(q)]
        n += [(a, "pin") for a, p in rs for c in m.components for x, y in L.comp_pins(c) if p.intersects(L.QRectF(x * G - 5, y * G - 5, 10, 10))]
    v.mirror = False; return n
msg = []; v.message.connect(msg.append)
def dense():
    fresh()
    for x in range(4, 30, 2): put("cap", x, 6, "100 nF", 2)
    for y in range(12, 24, 2): put("diode_1n4148_liegend", 4, y)
    for x in range(14, 30, 4): put("bc546_7_8_npn", x, 13)
    for y in (18, 20, 22): put("diode_1n400x_liegend", 16, y)
    m.wires.append({"a": [12, 10], "b": [30, 10], "color": "#e63946", "layer": "top"}); m.commit(); v.refresh()
fresh(); a = put("diode_1n4148_liegend", 8, 8); b = put("cap", 20, 8, "100 nF"); s = m.dump(); ok("Freie Beschriftungen bleiben", v.arrange_names() == (0, []) and m.dump() == s and "nichts zu tun" in msg[-1])
dense(); s = m.dump(); h = len(m.hist); n0 = clashes(); w.grab().save(f"{OUT}/vorher.png"); t = time.perf_counter(); w.act_arrange.trigger(); t = time.perf_counter() - t
n1 = clashes(); print(f"      vorher {len(n0)}, nachher {len(n1)}, {t:.2f} s, {msg[-1]}"); app.processEvents(); v.sels = []; v.refresh(); w.grab().save(f"{OUT}/nachher.png")
ok("Dichte Platine: vorher Ueberdeckungen, nachher keine", len(n0) > 5 and not n1); ok("Schnell genug", t < 3); ok("Ein Schritt in der Liste", len(m.hist) == h + 1)
br = v.scene_.board_rect(); ok("Alle auf der Platine", all(br.contains(v.name_layout(c)[3]) for c in m.components))
near = lambda c: (lambda q, b: max(b[0] - q.right() / G, q.left() / G - b[2], b[1] - q.bottom() / G, q.top() / G - b[3]))(v.name_layout(c)[3], L.comp_bbox(c)); ok("Nah am eigenen Bauteil", max(near(c) for c in m.components) < 2.6)
s2 = m.dump(); v.arrange_names(); ok("Zweites Anordnen aendert nichts", m.dump() == s2); v.undo(); ok("Rueckgaengig", m.dump() == s); v.redo(); ok("Wiederholen", m.dump() == s2)
m.load_file(s2); v.refresh(); ok("Speichern und Laden", m.dump() == s2)
# von Hand gelegte bleiben, auch wenn vorher automatisch gelegt
c = next(c for c in m.components if c.get("lbl_auto")); q = v.name_layout(c)[3].center(); P = v.mapFromScene; v.set_tool("select")
QTest.mousePress(v.viewport(), Qt.LeftButton, Qt.NoModifier, P(q)); QTest.mouseMove(v.viewport(), P(q + QPointF(0, 30))); QTest.mouseMove(v.viewport(), P(q + QPointF(0, 60))); QTest.mouseRelease(v.viewport(), Qt.LeftButton, Qt.NoModifier, P(q + QPointF(0, 60)))
c = m.comp(c["id"]); hand = list(c["lbl"]); ok("Von Hand gezogen zaehlt als Handlage", "lbl_auto" not in c); v.arrange_names(); ok("Handlage bleibt", m.comp(c["id"])["lbl"] == hand)
v.sels = [("c", k["id"]) for k in m.components]; v.reset_names(); ok("Standardplatz raeumt alles ab", not any("lbl" in k or "lbl_auto" in k for k in m.components))
# Textbox, freier Text und kein Platz
fresh(); a = put("diode_1n4148_liegend", 8, 8); q = v.name_layout(m.comp(a))[3].center(); t = v.make_comp(next(e for e in L.LIB if e[2] == L.LABEL_ID), round(q.x() / G), round(q.y() / G), 0, value="NETZTEIL"); m.next_id += 1; m.components.append(t); v.arrange_names()
ok("Weicht freiem Text aus", not L.label_poly(t).boundingRect().intersects(L.QRectF(*(lambda r: (r.x() / G, r.y() / G, r.width() / G, r.height() / G))(v.name_layout(m.comp(a))[3]))) and "lbl" in m.comp(a))
m.reset(4, 3, 12, 9); v.sels = []; a = put("cap", 0, 0, "ein sehr langer Wert"); b = put("cap", 0, 1, "noch ein langer Wert"); v.arrange_names(); print("      " + msg[-1]); ok("Kein Platz: markiert und gemeldet", len(v.sels) == 2 and "keinen freien Platz" in msg[-1])
fresh(); ok("Leere Platine", v.arrange_names() == (0, []))
ex = os.path.join(sys.argv[1], "examples/power_supply_5v.lrp"); w.load_project(ex); n0 = clashes(); v.arrange_names(); print("      Beispiel:", len(n0), "->", len(clashes()), msg[-1]); ok("Beispiel nicht schlechter", len(clashes()) <= len(n0)); w.grab().save(f"{OUT}/beispiel.png")
m.reset(L.holes_for(160), L.holes_for(100), 160, 100); [put("bc546_7_8_npn", 2 + 4 * (k % 14), 3 + 3 * (k // 14)) for k in range(150)]; t = time.perf_counter(); r = v.arrange_names(); t = time.perf_counter() - t; print(f"      150 Transistoren: {t:.2f} s, {r[0]} verschoben, {len(r[1])} ohne Platz"); ok("Grosse Platine unter 6 s", t < 6); v.fit(); v.sels = []; v.refresh(); w.grab().save(f"{OUT}/gross.png")
ok("Englisch", all(k in L.EN for k in ("Beschriftungen anordnen", "{n} Beschriftungen neu angeordnet")))
sys.stdout.flush(); os._exit(0)
