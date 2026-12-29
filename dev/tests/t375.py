"""Rechtsklick „Trennstellen zwischen den Pinreihen setzen“ auf Streifenraster. Aufruf: python3 t375.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, json, faulthandler
faulthandler.dump_traceback_later(60, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt375"); shutil.rmtree("/tmp/cfgt375", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtCore import QTimer
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QMessageBox
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t375"; os.makedirs(OUT, exist_ok=True)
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
new(); c = turn(IC, 12, 9); ps = L.comp_pins(c); mn, a = menu([c], word="Pinreihen"); ok("Ein Eintrag mit Anzahl", [x.text() for x in a] == ["Trennstellen zwischen den Pinreihen setzen (4)"] and a[0].isEnabled(), [x.text() for x in a]); mn.grab().save(OUT + "/menue.png")
v.grab().save(OUT + "/vorher.png"); a[0].trigger(); app.processEvents()
ok("Vier Trennstellen in einer Linie zwischen den Reihen", len(m.cuts) == 4 and len({x for x, _y in m.cuts}) == 1 and min(ps)[0] < m.cuts[0][0] < max(ps)[0] and {y for _x, y in m.cuts} == {y for _x, y in ps}, m.cuts); ok("Warnung weg", not bad() and w.pad_btn.isHidden())
mn, a = menu([c], word="Pinreihen"); ok("Danach: sind gesetzt, nicht wählbar", len(a) == 1 and not a[0].isEnabled() and "sind gesetzt" in a[0].text()); s = m.dump(); v.undo(); ok("Rückgängig in einem Schritt", m.cuts == [] and len(bad()) == 4); v.redo(); ok("Wiederholen", m.dump() == s); m.load_str(s); ok("Speichern und Laden", m.dump() == s and len(m.cuts) == 4)
# schon vorhandene Trennstelle, belegte Löcher, absichtlich verbunden
new(); c = turn(IC, 12, 9); x0 = min(L.comp_pins(c))[0]; ys = sorted({y for _x, y in L.comp_pins(c)}); m.cuts = [[x0 + 2, ys[0]]]; wire = lambda a, b, layer: m.wires.append({"a": list(a), "b": list(b), "layer": layer, "color": "#d02020"})
wire((x0 + 1, ys[1]), (x0 + 1, ys[1] + 9), "bot"); v.commit(); new_cuts, stuck = L.row_cuts(m, [c])
ok("Lötbahn unter dem IC umgangen, vorhandene bleibt", sorted(new_cuts) == [(x0 + 2, y) for y in ys[1:]] and not stuck, (new_cuts, stuck))
m.wires.clear(); m.cuts = []; wire((x0 + 1, ys[1]), (x0 + 1, ys[1] - 6), "top"); v.commit(); new_cuts, stuck = L.row_cuts(m, [c]); ok("Drahtende: gerade Linie daneben", sorted(new_cuts) == [(x0 + 2, y) for y in ys] or len({q[0] for q in new_cuts}) == 1 and (x0 + 1, ys[1]) not in new_cuts, new_cuts)
wire((x0 + 2, ys[1]), (x0 + 2, ys[1] - 6), "top"); v.commit(); said = []; v.message.connect(said.append); v.sels = [("c", c["id"])]; v.set_row_cuts(); ok("Kein Loch frei: Rest gesetzt und gemeldet", len(m.cuts) == 3 and "noch verbunden" in said[-1] and len(bad()) == 1, (m.cuts, said)); mn, a = menu([c], word="Pinreihen"); ok("Eintrag: kein Loch frei", "kein Loch frei" in a[0].text() and not a[0].isEnabled())
new(); c = turn(IC, 12, 9); k = L.pin_rows(c, 0)[1]; v.set_tied([(c["id"], *k)], True); v.sels = [("c", c["id"])]; v.set_row_cuts(); ok("Absichtlich verbundenes Paar bleibt verbunden", len(m.cuts) == 3 and L.comp_pins(c)[k[0]][1] not in {y for _x, y in m.cuts}, m.cuts)
# Fassung mit IC, zwei ICs auf einmal, senkrechte Streifen, falsche Drehung
new(); c = turn(IC, 12, 9); sock = "ic_socket_narrow"; f = turn(sock, 20, 9); f.get("params", {}).update(n=8); p, q = min(L.comp_pins(c)), min(L.comp_pins(f)); f["x"] += p[0] - q[0]; f["y"] += p[1] - q[1]; d = turn(IC, 24, 20); v.commit()
ok("Fassung liegt unter dem IC", set(L.comp_pins(f)) == set(L.comp_pins(c)), sock); v.sels = [("c", x["id"]) for x in (c, f, d)]; v.set_row_cuts(); ok("IC in Fassung und zweites IC: keine doppelt", len(m.cuts) == 8 == len({tuple(x) for x in m.cuts}) and not bad(), m.cuts)
new(); c = turn(IC, 12, 9, 1); mn, a = menu([c], word="Pinreihen"); ok("Reihen längs zu den Streifen: Hinweis auf Drehen", len(a) == 1 and not a[0].isEnabled() and "90°" in a[0].text())
m.strip_dir = "v"; v.commit(); v.set_row_cuts(); ok("Senkrechte Streifen", len(m.cuts) == 4 and len({y for _x, y in m.cuts}) == 1 and not bad(), m.cuts)
new(); c = put(R, 10, 10); ok("Widerstand: kein Eintrag", not menu([c], word="Pinreihen")[1])
for kind in ("dot", "pad"): new(kind); c = turn(IC, 12, 9); ok(f"{kind}: kein Eintrag", not menu([c], word="Pinreihen")[1])
# ganze Bibliothek: Wo es den Eintrag gibt, trennt er alle Pinreihen
names, wrong = [], []
for e in L.LIB:
    m.components, m.wires, m.cuts, m.kind, m.strip_dir = [], [], [], "strip", "h"
    for r in (0, 2):
        c = v.make_comp(e, 18, 14, r)
        if L.pin_rows(c, 0):
            m.components = [c]; cuts, stuck = L.row_cuts(m, [c]); m.cuts = [list(q) for q in cuts]; names.append(e[2])
            piece = L.copper_at(m)
            if stuck or any(piece(L.comp_pins(c)[a]) is not None and piece(L.comp_pins(c)[a]) == piece(L.comp_pins(c)[b]) for a, b in L.pin_rows(c, 0)): wrong.append(e[2])
            break
print("mit zwei Pinreihen:", len(names), sorted(set(names))); ok("Bibliothek: alle Pinreihen getrennt, nur die zweireihige Stiftleiste hat kein Loch dazwischen", len(names) > 40 and set(wrong) <= {"header"}, wrong)
# Bilder: Übersicht und Englisch
new(); c = turn(IC, 10, 6); d = turn(D, 20, 8); v.sels = [("c", x["id"]) for x in (c, d)]; v.set_row_cuts(); v.sels = []; v.refresh(); v.scale(3, 3); v.centerOn(16 * L.G, 11 * L.G); v.grab().save(OUT + "/oben.png"); w.mirror_act.trigger(); app.processEvents(); v.centerOn(16 * L.G, 11 * L.G); v.grab().save(OUT + "/loetseite.png"); w.mirror_act.trigger()
m.cuts = []; v.commit(); w.switch_language("en"); w = app._main_window; m, v = w.model, w.view; app.processEvents(); a = menu([m.components[0]], word="pin rows")[1]; ok("Englisch", [x.text() for x in a] == ["Place track cuts between the pin rows (4)"], [x.text() for x in a])
ok("keine Fehler", not errs, errs); os._exit(0)
