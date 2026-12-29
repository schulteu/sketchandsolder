"""IC-Fassungen DIP-8 bis DIP-40: Bibliothek, IC auf denselben Löchern, offene Pins, Kurzschluss, Stückliste. Aufruf: python3 t144.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, faulthandler
faulthandler.dump_traceback_later(90, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt144"); shutil.rmtree("/tmp/cfgt144", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QImage, QPainter
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t144"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n, flush=True)
app = QApplication([]); w = L.MainWindow(); w.resize(1400, 850); w.show(); app.processEvents(); m, v = w.model, w.view
so = [(i, e) for i, e in enumerate(L.LIB) if L.DEFS[e[2]].get("socket") and e[2].startswith("ic_socket_")]; size = lambda e: (e[3]["n"], e[2].rsplit("_", 1)[1])
ok("Elf Fassungen", [size(e) for _, e in so] == [(n, "narrow") for n in (8, 14, 16, 18, 20, 24, 28)] + [(n, "wide") for n in (24, 28, 32, 40)] and not L.LIB_ERRORS and all(L.category_of(e[2]) == "IC sockets" for _, e in so))
for q, n in (("fassung", 11), ("ic socket", 11), ("sockel dip-40", 1), ("dip-28 fassung", 2)): ok(f"Suche {q}", sum(L.search_match(L.search_terms(q), L.search_index(i)) for i, _ in so) == n)
def put(e, x, y, rot=0, value=None):
    c = v.make_comp(e, x, y, rot, value=L.type_value(e[2]) if value is None else value); m.next_id += 1; m.components.append(c); m.commit(); v.refresh(); return c
def sock(n, kind, *a): return put(next(e for _, e in so if size(e) == (n, kind)), *a)
def part(tid, *a, **k): return put(next(e for e in L.LIB if e[2] == tid), *a, **k)
def gen(n, wide): return ("IC", "IC", "ic_dip_breit" if wide else "ic_dip_schmal", {"n": n})
m.reset(60, 45, 155, 117)
ok("Pins decken sich mit den IC-Gehäusen", all(L.geometry({"type": e[2], "p": e[3]})[0] == L.geometry({"type": gen(1, size(e)[1] == "wide")[2], "p": e[3]})[0] for _, e in so))
def opens(): return L.find_open_pins(m)[0]
s = sock(8, "narrow", 5, 5); ok("Leere Fassung: 8 offene Pins, Name sichtbar", len(opens()) == 8 and v.name_lines(s) == ["XIC1"])
ic = part("opamp_ne5532_dip8", 5, 5); ok("IC in Fassung: nur die 8 Pins des ICs offen", sorted(opens()) == [(ic["id"], k) for k in range(8)])
ok("Nur die Beschriftung des ICs", v.name_lines(s) == [] and v.name_lines(ic) == ["IC1", "NE5532"])
ok("Klick auf IC und Rand", v.hit(6.5, 6.5) == ("c", ic["id"]) and v.hit(6, 5) == ("c", ic["id"]) and v.hit(5.5, 4.6) == ("c", s["id"]))
m.components.reverse(); v.refresh(); ok("Fassung nachträglich gesetzt: gleiches Verhalten", v.hit(6.5, 6.5) == ("c", ic["id"]) and len(opens()) == 8)
z = [i for i in v.static if hasattr(i, "polygon")]; m.components.reverse(); v.refresh()
p = L.comp_pins(ic); m.wires.append({"a": list(p[0]), "b": list(p[7]), "layer": "bot", "color": "#e8923a"}); m.commit(); ok("Brücke am selben IC zählt nicht als Verbindung", len(opens()) == 8); m.wires.clear()
r = part("widerstand" if "widerstand" in L.DEFS else next(e[2] for e in L.LIB if L.category_of(e[2]) == "Resistors"), 20, 20, value="1k"); q = L.comp_pins(r)
m.wires.append({"a": list(p[0]), "b": list(q[0]), "layer": "bot", "color": "#e8923a"}); m.commit(); o = opens(); ok("Verbindung zum Widerstand zählt", (ic["id"], 0) not in o and (r["id"], 0) not in o and len(o) == 7 + len(q) - 1)
def conn(x, y, t): return part(L.CONN_ID, x, y, value=t)
conn(*p[3], "GND"); conn(*p[7], "+12V"); ok("Kein Kurzschluss durch die Fassung", L.find_shorts(m) == [] and not any(k in (3, 7) for i, k in opens() if i == ic["id"]))
m.wires.append({"a": list(p[3]), "b": list(p[7]), "layer": "bot", "color": "#e8923a"}); ok("Echter Kurzschluss wird gefunden", len(L.find_shorts(m)) == 1 and L.find_shorts(m)[0]["short"]); m.wires.pop()
v.sels = [("c", s["id"])]; w.update_props(); a = w.info.text(); v.sels = [("c", ic["id"])]; w.update_props(); ok("Eigenschaften nennen Fassung und IC", "Eingesteckt: IC1 NE5532" in a and "Steckt in Fassung XIC1" in w.info.text())
b = w.bom_text(); ok("Stückliste enthält beides", "IC-Fassung DIP-8" in b and "NE5532" in b)
f = OUT + "/t.lrp"; open(f, "w", encoding="utf-8").write(m.dump()); n = len(m.components); ok("Speichern/Laden", w.load_project(f, quiet=True) is not False and len(w.model.components) == n and len(L.seated_ics(w.model, w.model.comp(s["id"]))) == 1)
m, v = w.model, w.view
def on_top(rot):
    m.reset(60, 45, 155, 117); a = sock(14, "narrow", 25, 20, rot); b = put(gen(14, False), 25, 20, rot, value="X"); return L.seated_ics(m, a) == [b] and len(opens()) == 14
ok("Gedreht 90/180/270°", all(on_top(x) for x in (2, 4, 6)))
m.reset(60, 45, 155, 117); a = sock(24, "wide", 5, 5); b = put(gen(24, False), 5, 5, value="X"); ok("Schmales IC in breiter Fassung zählt nicht als eingesteckt", not L.seated_ics(m, a))
m.reset(60, 45, 155, 117); a = sock(14, "narrow", 5, 5); b = part("opamp_tl072_dip8", 5, 5); ok("Kleineres IC in größerer Fassung", L.seated_ics(m, a) == [b] and len(opens()) == 8)
b["x"] += 1; ok("IC daneben: nicht vollständig in der Reihe gilt nach Lage", len(L.seated_ics(m, a)) == 1); b["y"] += 1; ok("IC eine Zeile versetzt: nicht eingesteckt", not L.seated_ics(m, a))
m.reset(48, 34, 125, 90); cx = [(8, "narrow", 3, 4), (14, "narrow", 12, 4), (16, "narrow", 23, 4), (18, "narrow", 35, 4), (20, "narrow", 3, 11), (24, "narrow", 17, 11), (28, "narrow", 32, 11), (24, "wide", 3, 18), (28, "wide", 18, 18), (32, "wide", 33, 18), (40, "wide", 3, 27)]
for i, c in enumerate(cx):
    sock(*c)
    if i % 2 == 0: put(gen(c[0], c[1] == "wide"), c[2], c[3], value="74HC" if i else "TL072")
v.sels = []; v.scale(1, 1); w.update_props(); v.fit(); app.processEvents(); w.grab().save(OUT + "/fenster.png")
def shot(name, mirror, plain):
    v.mirror = mirror; v.scene_.plain = plain; v.refresh(); app.processEvents(); im = QImage(1500, 1062, QImage.Format_RGB32); im.fill(Qt.white); p = QPainter(im); p.setRenderHint(QPainter.Antialiasing)
    v.scene_.render(p, QRectF(im.rect()), QRectF(0, 0, 48 * L.G, 34 * L.G)); p.end(); im.save(f"{OUT}/{name}.png")
shot("oben", False, False); shot("loet", True, False); shot("tinte", False, True); v.mirror = v.scene_.plain = False
L.set_lang("en"); ok("Englisch", L.T("IC-Fassung DIP-24 breit") == "IC socket DIP-24 wide"); os._exit(0)
