"""Trennstellen zwischen den Pinreihen wandern beim Verschieben, Drehen und Spiegeln mit. Aufruf: python3 t376.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, json, faulthandler
faulthandler.dump_traceback_later(60, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt376"); shutil.rmtree("/tmp/cfgt376", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtCore import Qt, QPointF
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t376"; os.makedirs(OUT, exist_ok=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a))
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
app = QApplication([]); w = L.MainWindow(); w.resize(1350, 850); w.show(); app.processEvents(); m, v = w.model, w.view
def new(kind="strip"):
    o = {"w": 100, "h": 80, "kind": kind, "strip_dir": "h", "pad_n": 2, "pad_gap": .8, "pad_ground": 0, "mount": False}
    m.components, m.wires, m.cuts = [], [], []; m.set_kind(o); m.reset(*L.board_grid(o), 100, 80); w._short_state = None; v.sel = None; v.set_tool("select"); v.commit()
def put(t, x, y, rot=0, val=""): c = v.make_comp(next(e for e in L.LIB if e[2] == t), x, y, rot, value=val); m.next_id += 1; m.components.append(c); v.commit(); app.processEvents(); return c
def menu(cs, at=None, word="verbunden"):
    v.sels = [("c", c["id"]) for c in cs]; v.cur = at or (0, 0); mn = v.context_menu(); return mn, [a for a in mn.actions() if word in a.text()]
bad = lambda: [(c["ref"], a, b) for c, a, b in L.find_pad_clashes(m)]
R, IC, D = "widerstand_0207_0_25_0_6_w_liegend", "opamp_ne5532_dip8", "ttl_7400_dip14"
def turn(t, x, y, axis=0):
    """Bauteil so gedreht setzen, dass sich die Pinreihen in Richtung axis gegenüberliegen."""
    for r in (0, 2):
        c = put(t, x, y, r)
        if L.pin_rows(c, axis): return c
        m.components.remove(c)
C = lambda: sorted(map(tuple, m.cuts)); S = lambda *cs: setattr(v, "sels", [("c", c["id"]) for c in cs])
def fresh(axis=0, x=12, y=9):
    """Neue Platine mit einem IC samt gesetzten Trennstellen. Rückgabe: Bauteil."""
    new(); c = turn(IC, x, y, axis); S(c); v.set_row_cuts(); said.clear(); return c
def drag(dx, dy, c, steps=1):
    """Ausgewähltes Bauteil c mit der Maus ziehen, in steps Zwischenschritten."""
    p = lambda x, y: v.mapFromScene(QPointF(x * L.G, y * L.G)); ps = L.comp_pins(c); x, y = sum(a for a, _b in ps) / len(ps), sum(b for _a, b in ps) / len(ps)
    x, y = round(x), round(y); QTest.mousePress(v.viewport(), Qt.LeftButton, Qt.NoModifier, p(x, y))
    for k in range(1, steps + 1): QTest.mouseMove(v.viewport(), p(x + dx * k / steps, y + dy * k / steps)); app.processEvents()
    QTest.mouseRelease(v.viewport(), Qt.LeftButton, Qt.NoModifier, p(x + dx, y + dy)); app.processEvents()
key = lambda k, n=1: [QTest.keyClick(v, k) for _ in range(n)]; plus = lambda cs, dx, dy: sorted((x + dx, y + dy) for x, y in cs)
wire = lambda a, b, layer="top": m.wires.append({"a": list(a), "b": list(b), "layer": layer, "color": "#d02020"}); said = []; v.message.connect(said.append)
# Ziehen mit der Maus
c = fresh(); old = C(); m.cuts.append([2, 2]); v.commit(); s0 = m.dump(); hist = m.hi; drag(6, 3, c, 5)
ok("Ziehen: Trennstellen gehen mit, fremde bleibt", C() == sorted(plus(old, 6, 3) + [(2, 2)]) and not bad(), C()); ok("Kein Zusatzfeld nötig, ein Rückgängig-Schritt", "own_cuts" not in c and m.hi == hist + 1, (c, m.hi - hist))
s = m.dump(); v.undo(); ok("Rückgängig", m.dump() == s0); v.redo(); ok("Wiederholen", m.dump() == s); m.load_str(s); ok("Speichern und Laden", m.dump() == s)
c = m.components[0]; S(c); hist = m.hi; v.drag = {"orig": v.snapshot_sel(), "cur": (0, 0)}; v.apply_move(4, 4); mid = C(); v.apply_move(0, 0); v.drag = None; v.commit(); ok("Hin und zurück ohne Loslassen: kein Schritt", mid != C() and m.dump() == s and m.hi == hist)
# von Hand gesetzte Trennstelle zählt auch
new(); c = turn(IC, 12, 9); x0, y0 = min(L.comp_pins(c)); m.cuts = [[x0 + 2, y0]]; v.commit(); S(c); key(Qt.Key_Right, 3); ok("Von Hand gesetzt, Pfeiltasten", C() == [(x0 + 5, y0)], C())
# fremde Trennstellen unterwegs und am Ziel
c = fresh(); old = C(); x0, y0 = min(L.comp_pins(c)); f = (x0 + 6, y0 + 1); m.cuts.append(list(f)); v.commit(); S(c); key(Qt.Key_Right, 10); ok("Pfeiltasten über eine fremde Trennstelle hinweg: bleibt liegen", C() == sorted(plus(old, 10, 0) + [f]), C())
c = fresh(); old = C(); m.cuts += [[q[0] + 5, q[1]] for q in old[:2]]; v.commit(); drag(5, 0, c); ok("Loch hat schon eine fremde: eigene daneben", len(C()) == 6 and not bad() and len(c["own_cuts"]) == 4, (C(), c)); s = m.dump(); m.load_str(s); c = m.components[0]; S(c); drag(5, 4, c); ok("Danach bleibt die fremde wieder liegen", set(plus(old[:2], 5, 0)) <= set(C()) and len(C()) == 6 and not bad() and "own_cuts" not in c, (C(), c))
# belegte Löcher
c = fresh(); old = C(); x0, y0 = min(L.comp_pins(c)); wire((x0 + 7, y0 + 1), (x0 + 7, y0 + 12)); wire((x0 + 8, y0 + 1), (x0 + 8, y0 + 12)); wire((old[0][0] + 6, y0), (old[0][0] + 6, y0 - 5)); v.commit(); drag(6, 0, c)
ok("Belegt: eine rückt, eine wartet mit Meldung", len(C()) == 3 and len(c["own_cuts"]) == 4 and "ohne freies Loch" in said[-1] and [b[1:] for b in bad()] == [tuple(sorted(L.pin_rows(c, 0)[1]))], (C(), c, said[-1:], bad()))
drag(-6, 0, c); ok("Zurück: wieder vier, keine Warnung", len(C()) == 4 and not bad() and "own_cuts" not in c, (C(), c))
c = fresh(); old = C(); x0, y0 = min(L.comp_pins(c)); wire((x0 + 7, y0 + 1), (x0 + 7, y0 + 12)); wire((x0 + 8, y0 + 1), (x0 + 8, y0 + 12)); v.commit(); S(c); key(Qt.Key_Right, 12); ok("Pfeiltasten über Drähte hinweg: gerade Reihe wie zuvor", C() == plus(old, 12, 0) and "own_cuts" not in c, (C(), c))
# Drehen und Spiegeln
c = fresh(); old = C(); v.rotate(2); ok("90°: Trennstellen ausgeblendet mit Meldung", C() == [] and len(c["own_cuts"]) == 4 and "ausgeblendet" in said[-1], (C(), c)); s = m.dump(); m.load_str(s); c = m.components[0]; S(c); drag(3, 2, c); v.rotate(2); ok("180°, dazwischen gespeichert und verschoben: wieder da", len(C()) == 4 and not bad() and "own_cuts" not in c, (C(), c))
drag(-3, -2, c); v.rotate(2); v.rotate(2); ok("360°: wie am Anfang", C() == old, (C(), old)); [v.rotate(1) for _ in range(8)]; ok("8 × 45°: wie am Anfang", C() == old and "own_cuts" not in c, (C(), c))
v.mirror_sel(False); ok("Spiegeln links/rechts", len(C()) == 4 and C() != old and not bad(), C()); v.mirror_sel(False); ok("Zweimal gespiegelt: wie am Anfang", C() == old, C()); v.mirror_sel(True); ok("Spiegeln oben/unten", len(C()) == 4 and not bad())
# von Hand entfernt oder gesetzt, solange das Zusatzfeld da ist
def click(p): v.set_tool("cut"); QTest.mouseClick(v.viewport(), Qt.LeftButton, Qt.NoModifier, v.mapFromScene(QPointF(p[0] * L.G, p[1] * L.G))); v.set_tool("select")
c = fresh(); old = C(); m.cuts += [[q[0] + 5, q[1]] for q in old[:2]]; v.commit(); drag(5, 0, c); mine = sorted(p for _q, p in L.own_cuts(m, c)); click(mine[3]); ok("Entfernte gehört nicht mehr dazu", len(c["own_cuts"]) == 3 and len(C()) == 5, c); click(mine[3]); ok("Neu gesetzte gehört dazu", len(c["own_cuts"]) == 4 and len(C()) == 6, c)
# Fassung und IC
new(); c = turn(IC, 12, 9); f = turn("ic_socket_narrow", 20, 9); f.get("params", {}).update(n=8); p, q = min(L.comp_pins(c)), min(L.comp_pins(f)); f["x"] += p[0] - q[0]; f["y"] += p[1] - q[1]; S(c); v.set_row_cuts(); old = C()
S(f); key(Qt.Key_Down, 4); ok("Fassung nimmt IC und Trennstellen mit", C() == plus(old, 0, 4) and not bad() and set(L.comp_pins(f)) == set(L.comp_pins(c)), C()); v.rotate(2); v.rotate(2); ok("Fassung mit IC um 180° gedreht", len(C()) == 4 and not bad(), (C(), c, f))
at = C(); S(c); key(Qt.Key_Right, 8); ok("IC aus der Fassung gezogen: Trennstellen bleiben dort", C() == at and len(bad()) == 4, C())
# zwei ICs, senkrechte Streifen, Kopieren, andere Platinen
c = fresh(); d = turn(D, 24, 16); S(d); v.set_row_cuts(); old = C(); S(c, d); key(Qt.Key_Down, 2); ok("Mehrere Bauteile", C() == plus(old, 0, 2) and len(old) == 11); v.copy_selected(); v.paste((5, 22)); ok("Kopie ohne Trennstellen, Original behält seine", C() == plus(old, 0, 2) and all("own_cuts" not in x for x in m.components))
new(); m.strip_dir = "v"; c = turn(IC, 12, 9, 1); S(c); v.set_row_cuts(); old = C(); drag(7, 2, c); ok("Senkrechte Streifen", C() == plus(old, 7, 2) and len(old) == 4, C())
c = fresh(); old = C(); m.kind = "dot"; S(c); key(Qt.Key_Right, 2); ok("Lochraster: nichts geändert", C() == old); m.kind = "strip"
c = fresh(); c["own_cuts"] = [[1], "x", None, ["a", 2], [1e9, 0]]; S(c); key(Qt.Key_Right); ok("Unlesbares Feld stört nicht", not errs)
# Geschwindigkeit und Bilder
c = fresh(); [m.components.append(L.copy.deepcopy(c) | {"id": 500 + k, "x": 5 + 5 * (k % 6), "y": 15 + 5 * (k // 6)}) for k in range(18)]; v.commit(); S(c); import time; v.drag = {"orig": v.snapshot_sel(), "cur": (0, 0)}; t = time.perf_counter(); n = sum(v.apply_move(k % 5 + 1, 0) for k in range(20)); t = (time.perf_counter() - t) / n * 1000; v.drag = None; print(f"{t:.1f} ms je Schritt"); ok("Ziehen bleibt flüssig", t < 60, t)
c = fresh(0, 10, 6); d = turn(D, 20, 8); S(d); v.set_row_cuts(); v.scale(3, 3); v.centerOn(16 * L.G, 11 * L.G); v.sels = []; v.refresh(); app.processEvents(); v.grab().save(OUT + "/vorher.png"); drag(3, 5, c, 4); v.sels = []; v.refresh(); app.processEvents(); v.grab().save(OUT + "/nachher.png"); w.mirror_act.trigger(); app.processEvents(); v.centerOn(16 * L.G, 11 * L.G); v.grab().save(OUT + "/loetseite.png")
ok("keine Fehler", not errs, errs); os._exit(0)
