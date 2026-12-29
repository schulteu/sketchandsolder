"""Anschlussdrähte auf Loch- und Streifenraster mit der Maus ziehen: nur beim markierten Bauteil, Trennstellen, Ecken, Netze, Speichern. Aufruf: python3 t370.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, math, faulthandler
faulthandler.dump_traceback_later(90, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt370"); shutil.rmtree("/tmp/cfgt370", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QImage, QPainter
from PySide6.QtCore import Qt, QPointF, QRectF
from PySide6.QtTest import QTest
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t370"; os.makedirs(OUT, exist_ok=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a))
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
app = QApplication([]); w = L.MainWindow(); w.resize(1500, 950); w.show(); app.processEvents(); m, v = w.model, w.view
msg = []; v.message.connect(msg.append)
def new(kind="strip", mount=False, W=70, H=50):
    o = {"w": W, "h": H, "kind": kind, "strip_dir": "h", "pad_n": 2, "pad_gap": .8, "pad_ground": 0, "mount": mount}
    m.components, m.wires, m.cuts = [], [], []; m.set_kind(o); m.reset(*L.board_grid(o), W, H); w._short_state = None; v.sel = None; v.set_tool("select"); v.commit(); v.fit(); app.processEvents()
def put(t, x, y, rot=0, val="", **p): c = v.make_comp(next(e for e in L.LIB if e[2] == t), x, y, rot, value=val); c["p"].update(p); m.next_id += 1; m.components.append(c); v.commit(); return c
def at(p): return v.mapFromScene(QPointF(p[0] * L.G, p[1] * L.G))
def pull(a, b, mods=Qt.NoModifier, up=True):
    QTest.mousePress(v.viewport(), Qt.LeftButton, mods, at(a)); QTest.mouseMove(v.viewport(), at(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2))); QTest.mouseMove(v.viewport(), at(b))
    if up: QTest.mouseRelease(v.viewport(), Qt.LeftButton, mods, at(b))
    app.processEvents()
def click(p): QTest.mouseClick(v.viewport(), Qt.LeftButton, Qt.NoModifier, at(p)); app.processEvents()
def shot(name):
    r = v.scene_.board_rect(); im = QImage(int(r.width() * 2), int(r.height() * 2), QImage.Format_RGB32); im.fill(Qt.white); p = QPainter(im); p.setRenderHint(QPainter.Antialiasing); v.scene_.render(p, QRectF(im.rect()), r); p.end(); im.save(f"{OUT}/{name}.png")
R, T, REG = "widerstand_0207_0_25_0_6_w_liegend", "bc546_7_8_npn", "spannungsregler_to_220_7805"
for kind in ("strip", "dot"):
    for t in (T, R, REG, "elko_radial", "diode_do_41_liegend"):
        new(kind); c = put(t, 11, 9); p = L.comp_pins(c); k = len(p) - 1; q = (p[k][0] + 1, p[k][1] + 4); xy = (c["x"], c["y"])
        pull(p[k], (p[k][0] + 1, p[k][1])); ok(f"{kind} {t}: unmarkiert wandert das ganze Teil", "legs" not in c and c["x"] == xy[0] + 1); v.undo(); c = m.components[0]
        v.sel = None; click(p[k]); ok(f"{kind} {t}: Klick markiert", v.sels == [("c", c["id"])])
        pull(p[k], q); ok(f"{kind} {t}: Draht gezogen, Körper bleibt", L.comp_pins(c) == p[:k] + [q] and (c["x"], c["y"]) == xy and f"Loch ({q[0] + 1}, {q[1] + 1})" in msg[-1], (L.comp_pins(c), msg[-1:]))
        s = m.dump(); m.load_str(s); ok(f"{kind} {t}: Speichern und Laden", m.dump() == s and L.comp_pins(m.components[0])[k] == q); v.undo(); ok(f"{kind} {t}: Rückgängig in einem Schritt", L.comp_pins(m.components[0]) == p)
# Transistor quer auf einem Streifen: jedes Beinchen auf einen eigenen Streifen ziehen
new(); c = next(c for r in (0, 2) for c in [put(T, 11, 9, r)] if len({y for _x, y in L.comp_pins(c)}) == 1 or m.components.clear()); p = L.comp_pins(c)
ok("Vorher alle Pins auf einem Streifen verbunden", all(q in L.compute_net(m, p[0])[0] for q in p))
click(p[0]); pull(p[0], (p[0][0], p[0][1] - 2)); pull(p[2], (p[2][0], p[2][1] + 2)); q = L.comp_pins(c)
ok("Danach drei getrennte Netze", not any(b in L.compute_net(m, a)[0] for i, a in enumerate(q) for j, b in enumerate(q) if i != j), q)
before = m.dump(); click(q[1]); ok("Klick auf Pin des markierten Teils ändert nichts", m.dump() == before)
pull(q[1], (q[1][0] + 3, q[1][1]), up=False); QTest.keyClick(v, Qt.Key_Escape); ok("Esc bricht ab", m.dump() == before); QTest.mouseRelease(v.viewport(), Qt.LeftButton, Qt.NoModifier, at(q[1]))
pull(q[1], (q[1][0] + 1, q[1][1]), Qt.AltModifier); ok("Alt: ganzes Bauteil", L.comp_pins(c) == [(x + 1, y) for x, y in q], L.comp_pins(c))
v.sels = [("c", c["id"])]; v.refresh(); grip = L.lead_grip({**c, "legs": None}); ok("Kleinere Griffe bei Pins nebeneinander", grip == .3 and L.lead_grip(put(R, 3, 3)) == .4)
# Trennstellen, kupferfreie Ecken, belegtes Loch des eigenen Bauteils
new(); c = put(R, 6, 6); a, b = L.comp_pins(c); g = (b[0] + 2, b[1] + 2); m.cuts = [list(g)]; v.commit(); click(b); pull(b, g); ok("Nicht auf eine Trennstelle", L.comp_pins(c)[1] != g and math.dist(L.comp_pins(c)[1], g) < 1.5, L.comp_pins(c)); pull(L.comp_pins(c)[1], a); ok("Nicht auf den anderen Anschluss", L.comp_pins(c)[1] != a)
new("dot"); m.cuts = [list(g)]; c = put(R, 6, 6); click(b); pull(b, g); ok("Lochraster: alte Trennstellen stören nicht", L.comp_pins(c)[1] == g); m.cuts = []
for kind in ("strip", "dot"):
    new(kind, True); c = put(R, 5, 5); p = L.comp_pins(c); click(p[0]); pull(p[0], (0, 0)); ok(f"{kind}: nicht in die kupferfreie Ecke", L.comp_pins(c)[0] != p[0] and L.comp_pins(c)[0] not in m.lost_points() and not L.find_mount_clashes(m), L.comp_pins(c))
# Lötseite, Mehrfachauswahl, starre Teile
new(); c = put(R, 6, 6); a, b = L.comp_pins(c); w.mirror_act.trigger(); app.processEvents(); click(b); pull(b, (b[0] + 1, b[1] + 3)); ok("Auch in der Ansicht Lötseite", L.comp_pins(c) == [a, (b[0] + 1, b[1] + 3)], L.comp_pins(c)); w.mirror_act.trigger(); app.processEvents()
v.reset_leads(); ok("Zurücksetzen", L.comp_pins(c) == [a, b]); d = put(R, 6, 12); v.sels = [("c", c["id"]), ("c", d["id"])]; pull(a, (a[0] + 2, a[1])); ok("Mehrfachauswahl wandert zusammen", "legs" not in c and c["x"] == 8 and d["x"] == 8)
new(); c = put("opamp_ne5532_dip8", 8, 8); p = L.comp_pins(c)[0]; click(p); pull(p, (p[0] + 2, p[1])); ok("IC bleibt starr", "legs" not in c and c["x"] == 10)
# Bilder
new(); t = put(T, 6, 8, val="BC547"); r = put(R, 13, 4, val="4k7"); u = put(REG, 18, 13); p, q, g = L.comp_pins(t), L.comp_pins(r), L.comp_pins(u); L.pull_lead(t, 0, (p[0][0] - 1, p[0][1] - 3)); L.pull_lead(t, 2, (p[2][0] + 1, p[2][1] + 3)); L.pull_lead(r, 1, (q[1][0] + 1, q[1][1] + 3)); v.sels = [("c", t["id"])]; v.commit(); shot("streifen"); v.sels = [("c", u["id"])]; v.refresh(); shot("regler"); v.scene_.plain = True; v.sels = []; v.refresh(); shot("tinte"); v.scene_.plain = False; v.refresh()
v.sels = [("c", t["id"])]; w.mirror_act.trigger(); app.processEvents(); shot("loetseite"); w.mirror_act.trigger(); app.processEvents()
pull(L.comp_pins(t)[1], (p[1][0] + 5, p[1][1] + 1.2), up=False); shot("ziehen"); QTest.keyClick(v, Qt.Key_Escape)
ok("Englisch", "{pin} liegt jetzt in Loch ({x}, {y})" in L.EN); ok("keine Fehler", not errs, errs)
os._exit(0)
