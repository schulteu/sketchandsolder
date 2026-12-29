"""Kurzschlussprüfung: Namensvergleich, Netze (Draht, Lötbahn, Streifen, Trennstelle, Kreuzung), Knopf, Fenster, Markierung, DE/EN.
Aufruf: python3 t109.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, faulthandler, random, time
faulthandler.dump_traceback_later(60, exit=True)
os.environ["QT_QPA_PLATFORM"] = "offscreen"; sys.path.insert(0, sys.argv[1])
os.environ["XDG_CONFIG_HOME"] = "/tmp/cfg109"; shutil.rmtree("/tmp/cfg109", ignore_errors=True)
import SketchAndSolder as L
from PySide6.QtCore import Qt, QEvent
from PySide6.QtGui import QImage, QColor
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t109"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n)
K = L.conn_key
ok("Gleiche Spannung", {K(t) for t in ("+12 V", "12V", "+12,0 V", "12.0v", " +12  v ")} == {"12v"} and K("3V3") == K("+3,3 V") == "3.3v")
ok("Minus bleibt Minus", K("−12 V") == K("-12V") == "-12v" != K("+12 V"))
ok("Masse", {K(t) for t in ("GND", "Masse", "0 V", "AGND", "GND Eingang", "ground", "HF-Masse", "GND2")} == {"gnd"} and K("PTT gegen GND") != "gnd" and K("10 V") == "10v")
ok("Sprache der Vorschlaege", K("RF input") == K("HF-Eingang") and K("") == "")
S = lambda a, b: L.is_short(K(a), K(b))
ok("Kurzschluss oder nur pruefen", S("+12 V", "GND") and S("VCC", "Masse") and S("+12 V", "+5 V") and S("+12 V geschaltet", "GND") and S("GND", "+")
   and not S("HF-Eingang", "HF-Ausgang") and not S("PTT", "GND") and not S("+12 V", "+12 V geschaltet") and not S("VCC", "+5 V"))
app = QApplication([]); w = L.MainWindow(); w.resize(1300, 850); w.show(); m = w.model; v = w.view
tpl = next(t for t in L.LIB if t[2] == L.CONN_ID)
def board(kind="hole", d="h"):
    m.reset(L.holes_for(80), L.holes_for(60), 80, 60); m.kind, m.strip_dir = kind, d; m.hist = [m.dump()]; m.hi = 0; w.update_props()
def pin(x, y, t, box=None):
    c = v.make_comp(tpl, x, y, 0, value=t); m.next_id += 1; m.components.append(c); L.conn_place_box(m, c, "mittel"); return c
def wire(a, b, layer="bot"): m.wires.append({"a": list(a), "b": list(b), "color": "#e63946", "layer": layer})
def go(): v.commit(); app.processEvents(); return w.shorts
board(kind0 := m.kind); pin(2, 2, "+12 V"); g = pin(10, 2, "GND")
ok("Unverbunden: kein Fund, Knopf weg", go() == [] and not w.short_btn.isVisible())
wire((2, 2), (6, 6), "top"); wire((6, 6), (10, 2)); r = go()
ok("Draht + Loetbahn", len(r) == 1 and r[0]["short"] and r[0]["kinds"] == {"top", "bot"} and r[0]["path"][0] == (2, 2) and r[0]["path"][-1] == (10, 2))
ok("Knopf rot mit Text", w.short_btn.isVisible() and w.short_btn.text() == "Kurzschluss: +12 V – GND" and "#b00020" in w.short_btn.styleSheet())
w.undo(); ok("Rueckgaengig: Knopf weg", not w.short_btn.isVisible()); w.redo(); ok("Wiederholen: Knopf da", w.short_btn.isVisible())
next(c for c in m.components if c["value"] == "GND")["value"] = "+12V"; ok("Gleiche Funktion: kein Fund", go() == [])
board(); pin(2, 5, "+12 V"); pin(9, 9, "GND"); wire((2, 5), (12, 5)); wire((9, 5), (9, 9)); ok("Abzweig mitten auf der Loetbahn", len(go()) == 1)
m.wires[0]["layer"] = "top"; ok("Draht verbindet nur an den Enden", go() == [])
board(); pin(2, 2, "+12 V"); pin(7, 2, "GND"); wire((2, 2), (7, 7)); wire((7, 2), (2, 7)); r = go()
ok("Kreuzung zwischen den Loechern", len(r) == 1 and (4.5, 4.5) in r[0]["path"]); n = L.compute_net(m, (2, 2)); ok("Netz-Werkzeug gleich, nur echte Loecher", n[1] == {0, 1} and len(n[0]) == 12)
m.wires[1]["layer"] = "top"; ok("Isolierter Draht kreuzt: kein Fund", go() == [])
for d in "hv":
    board("strip", d); q = (lambda a, b: (a, b)) if d == "h" else (lambda a, b: (b, a)); pin(*q(2, 5), "+5 V"); pin(*q(9, 5), "GND"); r = go()
    ok(d + ": Kupferstreifen", len(r) == 1 and r[0]["kinds"] == {"strip"} and len(r[0]["path"]) == 8)
    m.cuts.append(list(q(5, 5))); ok(d + ": Trennstelle trennt", go() == [])
    wire(q(4, 5), q(6, 5)); ok(d + ": Loetbahn ueberbrueckt Trennstelle", len(go()) == 1)
board(); pin(3, 3, "NF-Eingang"); c = pin(8, 8, "NF-Ausgang"); c["x"] = c["y"] = 3; r = go()
ok("Selbes Loch, nur pruefen", len(r) == 1 and not r[0]["short"] and not r[0]["kinds"] and "#8a4b00" in w.short_btn.styleSheet())
board(); [pin(2 + 3 * i, 2, t) for i, t in enumerate(("HF-Eingang", "+12 V", "GND", "", "Masse"))]; wire((2, 2), (14, 2)); r = go()
ok("Mehrere: Kurzschluss zuerst, ohne Funktion ignoriert", len(r) == 3 and [s["short"] for s in r] == [True, False, False] and "(und 2 weitere)" in w.short_btn.text())
# Netz gegen einfache Nachrechnung: alte Loesung (Streifen und Drahtpunkte) als Vergleich, ohne diagonale Bahnen
rnd = random.Random(1); same = True
for t in range(60):
    board("strip" if t % 2 else kind0, rnd.choice("hv")); C, R = m.cols, m.rows
    for _ in range(12):
        a = (rnd.randrange(C), rnd.randrange(R)); b = (rnd.randrange(C), a[1]) if rnd.random() < .5 else (a[0], rnd.randrange(R)); wire(a, b, rnd.choice(("top", "bot")))
    m.cuts = [[rnd.randrange(C), rnd.randrange(R)] for _ in range(25)] if m.kind == "strip" else []
    par = {(x, y): (x, y) for x in range(C) for y in range(R)}
    def f(p):
        while par[p] != p: p = par[p]
        return p
    for x in m.wires:
        ps = L.wire_points(x); [par.__setitem__(f(ps[0]), f(p)) for p in ps[1:]]
    if m.kind == "strip":
        ct = {tuple(c) for c in m.cuts}; dx, dy = (1, 0) if m.strip_dir == "h" else (0, 1)
        for p in list(par):
            q = (p[0] + dx, p[1] + dy)
            if q in par and p not in ct and q not in ct: par[f(p)] = f(q)
    st = tuple(m.wires[0]["a"]); pts, ws = L.compute_net(m, st)
    same &= pts == {p for p in par if f(p) == f(st)} and ws == {i for i, x in enumerate(m.wires) if f(tuple(x["a"])) == f(st)}
ok("Netz stimmt mit unabhaengiger Rechnung ueberein (60 Zufallsplatinen)", same)
# Beispiel mit absichtlichem Kurzschluss: Fenster, Markierung, Lötseite, PNG
ex = os.path.join(sys.argv[1], "examples", "power_supply_5v.lrp"); w.load_project(ex, quiet=True); app.processEvents()
ok("Beispiel ohne Kurzschluss", w.shorts == [] and not w.short_btn.isVisible())
w.check_shorts(); d = w._shorts_dlg; app.processEvents(); print("     ", d.head.text())
cs = [c for c in m.components if L.is_conn(c)]; a, b = [L.comp_pins(next(c for c in cs if L.is_short(K(c["value"]), "gnd")))[0], L.comp_pins(next(c for c in cs if K(c["value"]) == "gnd"))[0]]
wire(a, b); before = m.board_state(); go()
ok("Offenes Fenster fuellt sich", d.list.count() == len(w.shorts) >= 1 and v.short_hl == w.shorts[0]["path"] and "pink" in d.head.text())
def pink(img): return sum(QColor(img.pixel(x, y)).name() == L.SHORT_COLOR for x in range(0, img.width(), 3) for y in range(0, img.height(), 3))
v.fit()
for mir in (False, True):
    if w.mirror_act.isChecked() != mir: w.mirror_act.trigger()
    app.processEvents(); g = w.grab(); g.save(f"{OUT}/{'loet' if mir else 'oben'}.png"); ok(("Loetseite" if mir else "Bestueckungsseite") + ": Weg sichtbar", pink(v.grab().toImage()) > 50)
w.mirror_act.trigger(); d.grab().save(f"{OUT}/fenster_de.png")
from PySide6.QtPrintSupport import QPrinter
import inspect; pr = QPrinter(); pr.setOutputFormat(QPrinter.PdfFormat); pr.setOutputFileName(f"{OUT}/d.pdf"); real = v.refresh; seen = []
v.refresh = lambda *a: (seen.append((v.scene_.printing, v.short_hl)), real(*a))[1]
w.paint_print(pr, dict(w.print_opts)); ok("Druck ohne Markierung, danach wieder da", all(h is None for p, h in seen if p) and any(p for p, h in seen) and v.short_hl)
v.refresh = real
d.close(); app.processEvents(); ok("Schliessen entfernt Markierung, Projekt unveraendert", v.short_hl is None and m.board_state() == before)
QTest.mouseClick(w.short_btn, Qt.LeftButton); app.processEvents(); ok("Knopf oeffnet Fenster", d.isVisible() and v.short_hl)
QTest.keyClick(d, Qt.Key_Escape); ok("Esc schliesst", not d.isVisible() and v.short_hl is None)
f = f"{OUT}/k.lrp"; open(f, "w", encoding="utf-8").write(m.dump()); w.load_project(ex, quiet=True); ok("Anderes Projekt: Knopf weg", not w.short_btn.isVisible()); w.load_project(f, quiet=True); ok("Kurzschluss beim Laden gemeldet", w.short_btn.isVisible())
w.switch_language("en"); e = app._main_window; app.processEvents(); e.check_shorts(); app.processEvents(); e._shorts_dlg.grab().save(f"{OUT}/fenster_en.png"); t = e._shorts_dlg
ok("Englisch", e.short_btn.isVisible() and e.short_btn.text().startswith("Short circuit") and "connected via" in t.list.item(0).text() and "highlighted" in t.head.text() and "check covers" in t.note.text())
board_big = e.model; t0 = time.time(); [L.find_shorts(board_big) for _ in range(5)]; print("     Dauer je Pruefung: %.1f ms" % ((time.time() - t0) * 200))
L.QSettings(*L.SETTINGS).setValue("lang", "de"); sys.stdout.flush(); os._exit(0)
