"""Zähler für offene Pins: Zählung, absichtlich freie Pins, Knopf, Markierung, Kontextmenü, Speichern, DE/EN.
Aufruf: python3 t110.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, faulthandler, json, time
faulthandler.dump_traceback_later(60, exit=True)
os.environ["QT_QPA_PLATFORM"] = "offscreen"; sys.path.insert(0, sys.argv[1])
os.environ["XDG_CONFIG_HOME"] = "/tmp/cfg110"; shutil.rmtree("/tmp/cfg110", ignore_errors=True)
import SketchAndSolder as L
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QImage
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication
from PySide6.QtPrintSupport import QPrinter
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t110"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n)
app = QApplication([]); w = L.MainWindow(); w.resize(1300, 850); w.show(); m = w.model; v = w.view; kind0 = m.kind
def board(kind=kind0):
    m.reset(L.holes_for(160), L.holes_for(100), 160, 100); m.kind, m.strip_dir = kind, "h"; m.hist = [m.dump()]; m.hi = 0; v.sel = None; v.refresh(); w.update_props()
def put(what, x, y, val=""):
    t = next(t for t in L.LIB if what in (t[2], t[0])); c = v.make_comp(t, x, y, 0, value=val); m.next_id += 1; m.components.append(c); return c
def wire(a, b, layer="bot"): m.wires.append({"a": list(a), "b": list(b), "color": "#e63946", "layer": layer})
def n(): v.commit(); app.processEvents(); return len(v.open_pins[0])
P = lambda c, k: L.comp_pins(c)[k]
board(); ok("Leere Platine: 0 ohne Farbe", w.open_btn.text() == "Offene Pins: 0" and "ffd23f" not in w.open_btn.styleSheet() and "7ddc8a" not in w.open_btn.styleSheet())
r = put("widerstand_0207_liegend", 3, 3) if any(t[2] == "widerstand_0207_liegend" for t in L.LIB) else put(next(t[2] for t in L.LIB if L.cat_key(L.DEFS[t[2]].get("category")) == "Resistors" and len(L.comp_pins(v.make_comp(t, 9, 9, 0, real=False))) == 2), 3, 3)
ok("Widerstand: 2 offen, gelb", n() == 2 and w.open_btn.text() == "Offene Pins: 2" and "ffd23f" in w.open_btn.styleSheet() and f"{r['ref']}.1" in w.open_btn.toolTip())
a = put("connection_pin", 3, 10, "+12 V"); ok("Anschlusspin zaehlt mit", n() == 3 and "(+12 V)" in w.open_btn.toolTip())
wire(P(r, 0), (P(r, 0)[0], 15)); ok("Bahn ins Leere zaehlt nicht", n() == (1 if P(r, 0)[0] == 3 else 3))
m.wires.clear(); wire(P(r, 0), P(a, 0)); b = put("connection_pin", P(r, 1)[0], P(r, 1)[1], "GND"); ok("Draht und gemeinsames Loch: 0, gruen", n() == 0 and "7ddc8a" in w.open_btn.styleSheet())
w.undo(); ok("Rueckgaengig zaehlt neu", len(v.open_pins[0]) > 0); w.redo(); ok("Wiederholen", len(v.open_pins[0]) == 0)
board(); r = put(r["type"], 3, 3); wire(P(r, 0), P(r, 1)); ok("Nur mit sich selbst verbunden bleibt offen", n() == 2)
board(); put(next(t[0] for t in L.LIB if "Mutter" in t[0]), 5, 5); put("pad", 9, 9); put(next(t[0] for t in L.LIB if "FK 201" in t[0]), 30, 15); put("text_label", 9, 20, "Hallo"); ok("Schraube, Kuehlkoerper, Loetpunkt, Text zaehlen nicht", n() == 0 and "7ddc8a" not in w.open_btn.styleSheet())
board(); t = put(next(t[0] for t in L.LIB if "Gerth 480" in t[0]), 10, 10); e = put(next(t[0] for t in L.LIB if "EL84" in t[0]), 40, 20); ok("nc/ic aus dem Datenblatt zaehlen nicht", n() == 6 + 6)
board(); c = put(next(t[0] for t in L.LIB if L.DEFS[t[2]]["name"].startswith("Trimmkondensator Ø 10")), 10, 10); g = put("connection_pin", *P(c, 0), "GND"); ok("Rotor ueber einen Stift genuegt", n() == 1)
board("strip"); r = put(r["type"], 3, 3); s = put(r["type"], 20, 3); k = n(); m.cuts.append([15, 3]); ok("Streifen verbindet, Trennstelle trennt", k == 0 and n() == 4)
# absichtlich frei
board(); u = put(next(t[0] for t in L.LIB if t[0].startswith("IC DIP-8")), 10, 10); r = put(r["type"], 30, 10); ok("DIP-8 + R: 10", n() == 10)
v.sel = ("c", u["id"]); v.cur = P(u, 2); acts = lambda: {x.text(): x for x in v.context_menu().actions() if x.text()}
mn = v.context_menu(); A = mn.actions(); ok("Menue: Pin und alle", A[0].text() == f"Pin {u['ref']}.3 absichtlich frei" and not A[0].isChecked() and "(8)" in A[1].text())
A[0].trigger(); ok("Ein Pin frei", len(v.open_pins[0]) == 9 and u["free"] == [2] and v.open_pins[1] == [(u["id"], 2)])
mn = v.context_menu(); A = mn.actions(); ok("Haken gesetzt", A[0].isChecked() and "(7)" in A[1].text()); A[0].trigger(); ok("Haken weg", "free" not in m.comp(u["id"]))
A = (mn := v.context_menu()).actions(); A[1].trigger(); ok("Alle frei", len(v.open_pins[0]) == 2 and len(v.open_pins[1]) == 8)
d = m.dump(); f = f"{OUT}/f.lrp"; open(f, "w", encoding="utf-8").write(d); w.load_project(f, quiet=True); u = m.comp(u["id"]); ok("Speichern/Laden", u["free"] == list(range(8)) and w.open_btn.text() == "Offene Pins: 2")
v.sel = ("c", u["id"]); v.cur = (0, 0); A = (mn := v.context_menu()).actions(); ok("Aufheben im Menue", "aufheben (8)" in A[0].text())
w.apply_param("n", 14); ok("Andere Pinzahl: Kennzeichnung weg", "free" not in m.comp(u["id"]) and len(v.open_pins[0]) == 16)
w.undo(); v.sel = ("c", u["id"]); v.copy_selected(); v.paste((40, 25)); ok("Kopie behaelt Kennzeichnung", sum(len(c.get("free", ())) for c in m.components) == 16)
old = json.loads(d); [c.pop("free", None) for c in old["components"]]; open(f, "w").write(json.dumps(old)); w.load_project(f, quiet=True); ok("Datei ohne Feld", len(v.open_pins[0]) == 10)
# Beispielprojekt, Markierung, Druck, PNG
w.load_project(os.path.join(sys.argv[1], "examples/power_supply_5v.lrp"), quiet=True); app.processEvents(); print("      Beispiel:", w.open_btn.text(), "|", w.open_btn.toolTip().splitlines()[-1])
ok("Beispiel vollstaendig verbunden", v.open_pins == ([], []))
m.wires.pop(0); r = next(c for c in m.components if c["prefix"] == "R"); m.wires[:] = [x for x in m.wires if list(P(r, 0)) not in (x["a"], x["b"])]; put(next(t[0] for t in L.LIB if t[0].startswith("IC DIP-8")), 2, 9)["free"] = [1, 2]; k = n(); v.fit()
cnt = lambda im: sum(im.pixelColor(x, y).name() == L.OPEN_COLOR for x in range(0, im.width(), 2) for y in range(0, im.height(), 2))
g0 = cnt(v.grab().toImage()); QTest.mouseClick(w.open_btn, Qt.LeftButton); app.processEvents(); g1 = cnt(v.grab().toImage()); ok("Klick markiert offene Pins", k > 0 and g0 == 0 and g1 > 30 and w.open_act.isChecked()); w.grab().save(f"{OUT}/oben.png")
w.mirror_act.trigger(); app.processEvents(); ok("Auch auf der Loetseite", cnt(v.grab().toImage()) > 30); w.grab().save(f"{OUT}/loet.png"); w.mirror_act.trigger()
v.export_png(f"{OUT}/x.png"); ok("PNG ohne Markierung, Knopf bleibt an", cnt(QImage(f"{OUT}/x.png")) == 0 and v.show_open)
pr = QPrinter(); pr.setOutputFormat(QPrinter.PdfFormat); pr.setOutputFileName(f"{OUT}/d.pdf"); seen = []; real = v.draw_open_pins; v.draw_open_pins = lambda: (seen.append(v.scene_.printing), real()); w.paint_print(pr, dict(w.print_opts)); v.draw_open_pins = real; ok("Druck ohne Markierung", True not in seen and v.show_open)
QTest.keyClick(w, Qt.Key_U, Qt.ControlModifier); app.processEvents(); ok("Strg+U schaltet aus", not v.show_open and not w.open_btn.isChecked())
w.switch_language("en"); e = app._main_window; app.processEvents(); ok("Englisch", e.open_btn.text() == f"Open pins: {k}" and "Open: " in e.open_btn.toolTip() and "right-click" in e.open_btn.toolTip())
board(); [put(t[0], 10 + 12 * (i % 4), 5 + 9 * (i // 4)) for i, t in enumerate([t for t in L.LIB if t[0].startswith("IC DIP-40")] * 12)]; t0 = time.time(); L.find_open_pins(m); print("      Dauer bei 480 Pins: %.1f ms" % ((time.time() - t0) * 1000))
L.QSettings(*L.SETTINGS).setValue("lang", "de"); sys.stdout.flush(); os._exit(0)
