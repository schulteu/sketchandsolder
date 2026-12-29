"""Bleche: Blechwand und Massefläche (Netze, Lötstellen, Ecken ziehen, Drehen, Spiegeln, Kopieren, Datei, Listen, Druckfarben, DE/EN).
Aufruf: python3 t180.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, json, math, faulthandler
faulthandler.dump_traceback_later(120, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt180"); shutil.rmtree("/tmp/cfgt180", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QComboBox
from PySide6.QtTest import QTest
from PySide6.QtCore import Qt, QPointF
fails = []
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True); c or fails.append(n)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a))
OUT = sys.argv[3] if len(sys.argv) > 3 else None
app = QApplication([]); L.set_lang("de"); L.init_library(); w = L.MainWindow(); w.resize(1500, 900); w.show(); m, v = w.model, w.view; app.processEvents()
def board(kind="dot"):
    m.reset(L.holes_for(80), L.holes_for(60), 80, 60); m.kind, m.strip_dir = kind, "h"; m.hist = [m.dump()]; m.hi = 0; v.sel = None; v.set_tool("select"); v.commit(); w.update_props(); v.fit(); app.processEvents()
def at(x, y): return v.mapFromScene(QPointF(x * L.G, y * L.G))
def click(x, y, b=Qt.LeftButton): QTest.mouseMove(v.viewport(), at(x, y)); QTest.mouseClick(v.viewport(), b, Qt.NoModifier, at(x, y))
def drag(a, b): QTest.mousePress(v.viewport(), Qt.LeftButton, Qt.NoModifier, at(*a)); QTest.mouseMove(v.viewport(), at(*b)); QTest.mouseRelease(v.viewport(), Qt.LeftButton, Qt.NoModifier, at(*b))
conn = next(t for t in L.LIB if t[2] == L.CONN_ID)
def pin(x, y, t): c = v.make_comp(conn, x, y, 0, value=t); m.next_id += 1; m.components.append(c); return c
def wall(a, b): m.wires.append(L.new_sheet("wall", a, b, "cu"))
def plane(a, b, sold=(), layer="top"): p = L.new_sheet("plane", a, b, "cu", layer); L.set_joints(p, sold); m.wires.append(p); return p
def shorts(): v.commit(); app.processEvents(); return w.shorts
def net(p): return L.compute_net(m, p)
# --- Werkzeuge mit der Maus
board(); w.tool_acts["wall"].trigger(); ok("Auswahlfeld zeigt Blech", [w.color_box.itemText(i) for i in range(w.color_box.count())] == ["Kupfer", "Weißblech"])
for p in ((4, 4), (20, 4), (20, 14), (4, 14), (4, 4)): click(*p)
ok("Gehäuse: vier Wände, Zug beendet", len(m.wires) == 4 and all(q["sheet"] == "wall" for q in m.wires) and v.wire_start is None and v.tool == "wall")
w.color_box.setCurrentIndex(1); w.tool_acts["plane"].trigger(); click(18, 12); click(6, 6)
ok("Fläche in Weißblech, oben", len(m.wires) == 5 and L.is_plane(m.wires[4]) and m.wires[4]["mat"] == "tin" and m.wires[4]["layer"] == "top" and v.wire_start is None)
w.tool_acts["wire"].trigger(); ok("Drahtfarbe wieder da, Rot", w.color_box.currentText() == "Rot" and v.wire_color == L.WIRE_COLORS["Rot"] and v.sheet_mat == "tin")
v.set_tool("select"); click(12, 9); ok("Fläche wählbar", v.sels == [("w", 4)] and "32,5 × 17,3 mm, 0" in w.info.text(), w.info.text())
v.cur = (8, 8); a = next(a for a in v.context_menu().actions() if "Massefläche verlötet" in a.text()); ok("Kontextmenü mit Loch", a.isCheckable() and not a.isChecked() and "(9, 9)" in a.text()); a.trigger()
ok("Verlötet", L.sheet_joints(m.wires[4]) == {(8, 8)} and "1 Lötstellen" in w.info.text()); w.undo(); ok("Rückgängig", not L.sheet_joints(m.wires[4])); w.redo()
click(12, 9); before = m.dump(); v.context_menu(); i = v.sels[0][1]
drag((6, 6), (7, 7)); q = m.wires[4]; ok("Ecke gezogen, Lötstelle bleibt liegen", sorted((q["a"], q["b"])) == [[7, 7], [18, 12]] and L.sheet_joints(q) == {(8, 8)}, q)
drag((18, 7), (16, 6)); q = m.wires[4]; ok("Andere Ecke", L.sheet_rect(q) == L.QRectF(6.6, 5.6, 9.8, 6.8) and L.sheet_joints(q) == {(8, 8)}, q)
st = m.dump(); QTest.mousePress(v.viewport(), Qt.LeftButton, Qt.NoModifier, at(7, 6)); QTest.mouseMove(v.viewport(), at(12, 11)); QTest.keyClick(v, Qt.Key_Escape); QTest.mouseRelease(v.viewport(), Qt.LeftButton, Qt.NoModifier, at(12, 11)); ok("Esc stellt alles her", m.dump() == st)
click(7, 6); ok("Klick auf Ecke ändert nichts", m.dump() == st)
drag((7, 6), (12, 11)); ok("Verkleinert: Lötstelle außerhalb entfällt", m.wires[4]["sold"] == [], m.wires[4]); w.undo()
v.sels = [("w", 4)]; drag((10, 9), (11, 10)); ok("Ganze Fläche verschoben samt Lötstelle", L.sheet_joints(m.wires[4]) == {(9, 9)}, m.wires[4])
v.selectionChanged.emit(); app.processEvents(); cb = [c for c in w.findChildren(QComboBox) if c.findData("bot") >= 0 and c.findData("top") >= 0]; ok("Seite in den Eigenschaften", len(cb) == 1); cb[0].setCurrentIndex(1); ok("Auf Lötseite gelegt", m.wires[4]["layer"] == "bot")
QTest.keyClick(w, Qt.Key_G); app.processEvents(); a = (v.tool, w.sheet_btn.isChecked()); QTest.keyClick(w, Qt.Key_M); app.processEvents(); b = (v.tool, w.sheet_btn.isChecked()); QTest.keyClick(w, Qt.Key_S); app.processEvents()
ok("Tasten G und M, Knopf Bleche", (a, b, v.tool, w.sheet_btn.isChecked()) == (("wall", True), ("plane", True), "select", False), (a, b, v.tool))
# --- Drehen, Spiegeln, Kopieren
rel = lambda: {(x - min(L.sheet_holes(m.wires[0]))[0], y - min(L.sheet_holes(m.wires[0]))[1]) for x, y in L.sheet_joints(m.wires[0])}
board(); plane((8, 8), (12, 10), [(8, 8), (11, 10)]); v.commit(); st = m.dump(); v.sels = [("w", 0)]; v.rotate(1); ok("45° abgelehnt", m.dump() == st)
v.rotate(2); ok("90°: Lötstellen gehen mit", rel() == {(2, 0), (0, 3)}, rel()); v.rotate(2); v.rotate(2); v.rotate(2); ok("360° = Ausgangslage", m.wires[0]["a"] == [8, 8] and rel() == {(0, 0), (3, 2)}, m.wires[0])
v.mirror_sel(False); ok("Gespiegelt links/rechts", rel() == {(4, 0), (1, 2)}, rel()); v.mirror_sel(True); ok("Gespiegelt oben/unten", rel() == {(4, 2), (1, 0)}, rel())
v.copy_selected(); v.paste((15, 15)); ok("Kopie mit Lötstellen", len(m.wires) == 2 and L.sheet_joints(m.wires[1]) == {(19, 17), (16, 15)}, m.wires[1:])
# --- Netze
board(); pin(5, 5, "+12 V"); pin(15, 5, "GND"); wall((5, 5), (15, 5)); r = shorts(); ok("Wand verbindet Enden", len(r) == 1 and r[0]["kinds"] == {"sheet"} and r[0]["path"][0] == (5, 5) and r[0]["path"][-1] == (15, 5))
m.wires = []; wall((3, 5), (18, 5)); ok("Pins auf dem Weg", len(shorts()) == 1); m.wires = []; wall((5, 5), (5, 12)); wall((2, 9), (15, 9)); wall((15, 9), (15, 5)); ok("T-Stoß und Ecke", len(shorts()) == 1)
m.wires[1]["a"] = [6, 9]; ok("Kein Stoß: getrennt", not shorts())
board("strip"); pin(5, 5, "+12 V"); wall((3, 3), (3, 9)); ok("Wand berührt Streifen nur an den Enden", not net((3, 3))[0] & {(9, 5)} and (9, 3) in net((3, 9))[0] and net((3, 3))[1] == {0})
board(); pin(5, 5, "+12 V"); pin(8, 5, "GND"); p = plane((3, 3), (12, 9)); ok("Fläche ohne Lötstelle verbindet nicht", not shorts()); L.set_joints(p, [(5, 5), (8, 5)]); r = shorts(); ok("Beide verlötet: Kurzschluss", len(r) == 1 and r[0]["kinds"] == {"sheet"})
L.set_joints(p, [(8, 5)]); pin(10, 3, "Masse"); wall((10, 3), (10, 14)); pin(10, 14, "GND"); ok("Wand steht auf Fläche: nicht mit Pin darunter", (8, 5) in net((10, 14))[0] and (10, 3) not in net((10, 14))[0])
p["layer"] = "bot"; ok("Andere Seite: Wand am Loch, nicht an der Fläche", (8, 5) not in net((10, 14))[0] and (10, 3) in net((10, 14))[0])
plane((12, 9), (20, 12), [(20, 12)], "bot"); ok("Flächen derselben Seite berühren sich", (20, 12) in net((8, 5))[0]); m.wires[-1]["layer"] = "top"; ok("Verschiedene Seiten nicht", (20, 12) not in net((8, 5))[0])
board("pad"); n = m.pad_n; pin(0, 0, "+12 V"); pin(4 * n, 0, "GND"); plane((0, 0), (3 * n, 0)); ok("Pad: noch getrennt", not shorts()); m.wires[0]["b"] = [4 * n, 0]; ok("Pad: Fläche verbindet alle Pads", len(shorts()) == 1); m.wires = []; wall((0, 0), (4 * n, 0)); ok("Pad: Wand auf Kupfer", len(shorts()) == 1)
v.net_hl = net((0, 0)); v.refresh()
# --- Datei, alte Projekte, Listen, Knicken
board(); wall((2, 2), (12, 2)); plane((4, 4), (9, 8), [(5, 5)], "bot"); m.wires.append({"a": [1, 1], "b": [1, 5], "color": "#e63946", "layer": "top"}); v.commit(); s = m.dump(); m2 = L.Model(); m2.load_file(s); ok("Speichern und Laden", m2.wires == m.wires)
t = "\n".join(w.list_lines()); ok("Listen", all(x in t for x in ("Drahtbrücken oben: 1", "Lötbahnen unten:   0", "Blechwände:        1", "Masseflächen:      1", "BLECHWÄNDE UND MASSEFLÄCHEN", "verlötet an: 6/6", "14,7 × 12,2 mm, Lötseite")), t)
v.sel = None; v.refresh(); drag((7, 2), (7, 5)); ok("Wand knicken bleibt Blech", sum(q.get("sheet") == "wall" for q in m.wires) == 2 and (7, 5) in {tuple(q["b"]) for q in m.wires}); drag((7, 5), (7, 2)); ok("Wieder gerade: eine Wand", sum(q.get("sheet") == "wall" for q in m.wires) == 1)
v.set_mirror(True); v.sheet_mat = "cu"; w.tool_acts["plane"].trigger(); click(14, 14); click(18, 18); ok("Lötseite sichtbar: Fläche kommt auf die Lötseite", m.wires[-1]["layer"] == "bot" and L.is_plane(m.wires[-1])); v.set_mirror(False)
v.set_tool("delete"); click(16, 16); ok("Löschen", sum(map(L.is_plane, m.wires)) == 1); v.arrange_names(); w.place_parts([(conn, "X", None)])
# --- Englisch
L.set_lang("en"); e = L.MainWindow(m); e.show(); app.processEvents(); ok("EN: Knöpfe", {"Metal wall", "Ground sheet"} <= {a.text() for a in e.tool_acts.values()}); t = "\n".join(e.list_lines()); ok("EN: Listen", "METAL WALLS AND GROUND SHEETS" in t and "Blech" not in t and "Massefl" not in t and "seite" not in t, t)
ok("keine Fehler", not errs); print(len(fails), "Fehler"); os._exit(0)
