"""Quarzfassung HC-6/U: Bibliothek, Einstecken, Mitgehen, offene Pins, Stückliste, Ansichten. Aufruf: python3 t153.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, faulthandler
faulthandler.dump_traceback_later(60, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt153"); shutil.rmtree("/tmp/cfgt153", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QImage, QPainter
from PySide6.QtCore import Qt, QRectF
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t153"; os.makedirs(OUT, exist_ok=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a))
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
app = QApplication([]); w = L.MainWindow(); w.resize(1400, 850); w.show(); app.processEvents(); m, v = w.model, w.view
S, Q = "socket_hc6u", "crystal_hc6u_v"; e = lambda t: next(x for x in L.LIB if x[2] == t)
ok("In Quarze, eigene Untergruppe", L.category_of(S) == "Crystals" and L.LIB_GROUP[L.LIB.index(e(S))] in ("Quarzfassungen", "Crystal sockets") and not L.LIB_ERRORS)
ok("Kein Quarzzeichen auf der Fassung", not any(s[0] == "sym" for s in L.geometry({"type": S, "p": {}})[1]))
for q in ("quarzfassung", "fassung hc-6", "sockel quarz", "crystal socket"): ok(f"Suche {q}", any(L.search_match(L.search_terms(q), L.search_index(i)) for i, x in enumerate(L.LIB) if x[2] == S))
def put(t, x, y, rot=0, val=""): c = v.make_comp(e(t), x, y, rot, value=val); m.next_id += 1; m.components.append(c); return c["id"]
def fresh(): m.reset(39, 27, 100, 70); s = put(S, 15, 12); q = put(Q, 15, 12, 0, "11,1 MHz"); m.commit(); v.sels = [("c", s)]; v.refresh(); return s, q
C = m.comp; seated = lambda s, q: L.seated_ics(m, m.comp(s)) == [m.comp(q)]; pins = lambda i: L.comp_pins(m.comp(i))
s, q = fresh(); ok("Bezeichner XQ1 und Q1", (m.comp(s)["ref"], m.comp(q)["ref"]) == ("XQ1", "Q1")); ok("Quarz steckt", seated(s, q))
r = [L.find_open_pins(m)[0]]; ok("Offene Pins nur am Quarz", {p[0] for p in r[0]} == {q} and len(r[0]) == 2, r)
ok("Beschriftung nur vom Quarz", not v.name_lines(m.comp(s)) and v.name_lines(m.comp(q)) == ["Q1", "11,1 MHz"])
w.update_props(); ok("Eigenschaften nennen den Quarz", "Q1" in w.info.text() or any("Q1" in x.text() for x in w.findChildren(L.QLabel)))
for name, f in (("90° drehen", lambda: v.rotate(2)), ("45° drehen", lambda: v.rotate(1)), ("spiegeln", lambda: v.mirror_sel())):
    s, q = fresh(); a = pins(s); f(); ok(f"{name}: Quarz geht mit", seated(s, q) and set(pins(s)) == set(pins(q))); v.undo(); ok(f"{name}: ein Rückgängig-Schritt", pins(s) == a and seated(s, q))
s, q = fresh(); ok("Verschieben nimmt den Quarz mit", ("c", q) in v.move_items()); v.sels = [("c", q)]; ok("Quarz allein lässt sich herausziehen", ("c", s) not in v.move_items())
m.reset(39, 27, 100, 70); s = put(S, 15, 12); i = put("cap", 15, 12, 0, "1 nF"); m.commit(); c = m.comp(i); c["p"]["span"] = 5; ok("Kondensator auf der Fassung gilt nicht als eingesteckt", len(L.comp_pins(c)) == 2 and set(pins(i)) == set(pins(s)) and not L.seated_ics(m, m.comp(s)))
m.reset(39, 27, 100, 70); s = put(S, 15, 12); q = put("crystal_hc49u_v", 15, 12); m.commit(); ok("Kleiner Quarz passt nicht", not L.seated_ics(m, m.comp(s))); ok("Leere Fassung zählt als offen", any(p[0] == s for p in L.find_open_pins(m)[0]))
s, q = fresh(); put(S, 25, 12); put(S, 15, 20, 1); put(Q, 15, 20, 1, "7 MHz"); m.commit(); d = m.dump(); f = OUT + "/t.lrp"; open(f, "w", encoding="utf-8").write(d); w.load_project(f, quiet=True); m = w.model; ok("Speichern und Laden", [c["type"] for c in m.components] == [S, Q, S, S, Q] and L.seated_ics(m, m.components[0]) == [m.components[1]])
v.sels = []; v.refresh(); v.fit()
def shot(name, mirror=False, plain=False):
    v.mirror, v.scene_.plain = mirror, plain; v.refresh(); app.processEvents(); im = QImage(900, 560, QImage.Format_RGB32); im.fill(Qt.white); p = QPainter(im); p.setRenderHint(QPainter.Antialiasing)
    v.scene_.render(p, QRectF(im.rect()), QRectF(12 * L.G, 8 * L.G, 22.5 * L.G, 14 * L.G * 1.0)); p.end(); im.save(f"{OUT}/{name}.png")
shot("oben"); shot("tinte", False, True); shot("loetseite", True); shot("tinte_loet", True, True)
ok("keine Fehler", not errs); os._exit(0)
