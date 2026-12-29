"""Anschlusspins mit Textbox: Setzen, Box ziehen, Doppelklick, Drehen, Kopieren, Rückgängig, Speichern/Laden,
Druck, PNG, Stückliste, Lötseite. Aufruf: python3 t89.py <Testkopie> new [Ausgabeordner]"""
import sys, os
os.environ["QT_QPA_PLATFORM"] = "offscreen"; sys.path.insert(0, sys.argv[1])
os.environ["XDG_CONFIG_HOME"] = "/tmp/cfg89"
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QInputDialog, QPushButton
from PySide6.QtCore import Qt, QPoint, QPointF
from PySide6.QtTest import QTest
from PySide6.QtPrintSupport import QPrinter
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t89"; os.makedirs(OUT, exist_ok=True)
app = QApplication([]); w = L.MainWindow(); w.show(); v, m = w.view, w.model
m.reset(L.holes_for(100), L.holes_for(70), 100, 70); v.commit(); app.processEvents(); v.fit(); app.processEvents()
answers = []
QInputDialog.getItem = staticmethod(lambda *a, **k: answers.pop(0))
vp = v.viewport()
def pos(x, y): return v.mapFromScene(QPointF(x * L.G, y * L.G))
def click(x, y): QTest.mouseMove(vp, pos(x, y)); QTest.mouseClick(vp, Qt.LeftButton, Qt.NoModifier, pos(x, y)); app.processEvents()
def drag(a, b):
    QTest.mousePress(vp, Qt.LeftButton, Qt.NoModifier, pos(*a)); QTest.mouseMove(vp, pos((a[0]+b[0])/2, (a[1]+b[1])/2)); QTest.mouseMove(vp, pos(*b))
    QTest.mouseRelease(vp, Qt.LeftButton, Qt.NoModifier, pos(*b)); app.processEvents()
def ok(name, cond): print(("ok   " if cond else "FAIL ") + name)
LB = [t for t in L.LIB if not t[2].startswith("eska")]            # feste Auswahl, unabhängig von später ergänzten Haltern
w.place_parts([(LB[i], "1k", None) for i in range(0, 90, 15)])
n0 = len(m.components)
QTest.keyClick(w, Qt.Key_A); app.processEvents()
ok("Taste A waehlt Werkzeug", v.tool == "place" and w.tool_acts["conn"].isChecked())
for x, y, t in ((1, 4, "+12 V"), (1, 5, "GND"), (36, 5, "HF-Ausgang 50 Ohm mit Koppelkondensator"), (15, 25, "NF-Eingang"), (20, 1, "Test")):
    answers.append((t, True)); click(x, y)
cs = [c for c in m.components if L.is_conn(c)]
ok("5 Pins, Nummern", [c["ref"] for c in cs] == ["AP1", "AP2", "AP3", "AP4", "AP5"])
bx = [L.conn_box(c, "mittel") for c in cs]
ok("Boxen ueberlappen nicht", not any(a.intersects(b) for i, a in enumerate(bx) for b in bx[i+1:]))
ok("alles sichtbar", v.mapToScene(vp.rect()).boundingRect().contains(v.ext_rect()))
answers.append(("", False)); click(10, 10); ok("Abbrechen setzt nichts", len(m.components) == n0 + 5)
answers.append(("+13,8 V", True)); click(1, 4); ok("Klick auf vorhandenen Pin aendert Text", cs[0]["value"] == "+13,8 V" and len(m.components) == n0 + 5)
app.processEvents(); w.grab().save(f"{OUT}/oben.png")
v.set_tool("select")
c = cs[4]; a = L.conn_center(c); pin = (c["x"], c["y"]); drag(a, (a[0] + 5, a[1] - 1))
b = L.conn_center(c); ok(f"Box gezogen {a} {b}", abs(b[0]-a[0]-5) < .3 and abs(b[1]-a[1]+1) < .3 and (c["x"], c["y"]) == pin)
QTest.mousePress(vp, Qt.LeftButton, Qt.NoModifier, pos(*b)); QTest.mouseMove(vp, pos(b[0]+4, b[1])); QTest.keyClick(v, Qt.Key_Escape)
QTest.mouseRelease(vp, Qt.LeftButton, Qt.NoModifier, pos(b[0]+4, b[1])); ok("Esc bricht Ziehen ab", L.conn_center(c) == b)
drag(pin, (pin[0] + 2, pin[1] + 1)); e = L.conn_center(c)
ok("Pin verschoben, Box folgt", (c["x"], c["y"]) == (pin[0]+2, pin[1]+1) and abs(e[0]-b[0]-2) < .01)
w.undo(); w.undo(); c = m.comp(c["id"]); ok("2x Rueckgaengig", (c["x"], c["y"]) == pin and L.conn_center(c) == a); w.redo(); w.redo()
c = m.comp(c["id"])
answers.append(("Reset", True)); q = pos(*L.conn_center(c)); QTest.mouseDClick(vp, Qt.LeftButton, Qt.NoModifier, q)
ok("Doppelklick aendert Text", c["value"] == "Reset")
click(*L.conn_center(c)); ok("Klick auf Box waehlt Pin, Feld Funktion", v.sel == ("c", c["id"]) and w.val_label.text() == L.T("Funktion") and w.val_edit.text() == "Reset")
w.val_edit.setText("Reset 2"); w.apply_props(); ok("Text ueber Eigenschaften", c["value"] == "Reset 2")
for mir in (0, 1):
    for r in range(8):
        k = dict(c, rot=r, mir=bool(mir)); L.conn_set_center(k, 7.5, -3.25); z = L.conn_center(k)
        if abs(z[0]-7.5) > .01 or abs(z[1]+3.25) > .01: ok(f"Umrechnung rot={r} mir={mir}", False)
z0 = L.conn_center(c); [v.rotate(2) for _ in range(4)]; z1 = L.conn_center(c); ok("4x90 Grad = Ausgangslage", max(abs(z0[0]-z1[0]), abs(z0[1]-z1[1])) < .01)
v.select_all(); ok("Kopieren", v.copy_selected()); 
v.select(("c", cs[0]["id"])); v.copy_selected(); v.paste((10, 10)); ok("Einfuegen", m.components[-1]["ref"] == "AP6" and m.components[-1]["value"] == "+13,8 V")
click(*[1, 4]); v.compute = L.compute_net(m, (1, 4)); v.set_tool("net"); click(1, 4); ok("Netz nennt Funktion", "AP1 (+13,8 V)" in w.statusBar().currentMessage() or print(w.statusBar().currentMessage())); v.set_tool("select")
h, rows = w.bom_table(); r = [x for x in rows if x[2] == L.T("Anschlusspin")]; ok(f"Stueckliste eine Zeile {r}", len(r) == 1 and r[0][1] == "6")
print("\n".join(x for x in w.list_lines() if x.startswith("AP")))
w.path = f"{OUT}/pins.lrp"; L.MainWindow.ask_change_note = lambda s: True; before = m.board_state(); w.save_file()
ok("Speichern/Laden gleich", w.load_project(w.path, True) in (True, None) and w.model.board_state() == before); m = w.model
v.set_mirror(True); v.fit(); ok("Loetseite nach Einpassen gespiegelt", v.transform().m11() < 0 and v.mapToScene(vp.rect()).boundingRect().contains(v.ext_rect())); app.processEvents(); w.grab().save(f"{OUT}/loet.png"); v.export_png(f"{OUT}/export_loet.png"); v.set_mirror(False); v.fit(); v.export_png(f"{OUT}/export_oben.png")
for plain in (1, 0):
    for scale in ("1:1", "fit"):
        pr = w._make_printer(); pr.setOutputFormat(QPrinter.PdfFormat); pr.setOutputFileName(f"{OUT}/druck_{plain}_{scale[0]}.pdf")
        w.paint_print(pr, {"top": True, "bottom": True, "lists": True, "plain": bool(plain), "scale": scale, "titleblock": True})
w.switch_language("en"); w2 = app._main_window; w2.view.select(("c", [c for c in w2.model.components if L.is_conn(c)][0]["id"])); app.processEvents(); w2.grab().save(f"{OUT}/en.png")
ok("Englisch", w2.tool_acts["conn"].text() == "Connection pin" and w2.val_label.text() == "Function")
L.QSettings(*L.SETTINGS).setValue("lang", "de"); sys.stdout.flush(); os._exit(0)
