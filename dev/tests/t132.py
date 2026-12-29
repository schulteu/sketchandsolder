"""Liste der offenen Pins: Reihenfolge, Sprung, doppelter Ring, Nachrücken, absichtlich frei, Knopf und Strg+U, DE/EN.
Aufruf: python3 <Test>.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, faulthandler
faulthandler.dump_traceback_later(60, exit=True)
os.environ["QT_QPA_PLATFORM"] = "offscreen"; sys.path.insert(0, sys.argv[1])
os.environ["XDG_CONFIG_HOME"] = "/tmp/cfgopl"; shutil.rmtree("/tmp/cfgopl", ignore_errors=True)
import SketchAndSolder as L
from PySide6.QtCore import Qt, QPointF
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/tdef"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n)
app = QApplication([]); L.install_qt_translator(app); w = L.MainWindow(); w.resize(1350, 850); w.show(); m, v = w.model, w.view
def put(what, x, y, ref=None, val=""):
    t = next(t for t in L.LIB if what == t[2] or t[0].startswith(what)); c = v.make_comp(t, x, y, 0, value=val); c["ref"] = ref or c["ref"]; m.next_id += 1; m.components.append(c); return c
u = put("IC DIP-8", 5, 5, "U10"); u2 = put("IC DIP-8", 50, 30, "U2"); a = put("connection_pin", 30, 30, val="+12 V"); v.commit(); v.fit(); app.processEvents()
click = lambda b: (QTest.mouseClick(b, Qt.LeftButton), app.processEvents())
click(w.open_btn); d = w._open_dlg; rows = lambda: [d.list.item(i).text() for i in range(d.list.count())]
ok("Knopf oeffnet Liste und markiert", d.isVisible() and v.show_open and len(rows()) == 17)
ok("Reihenfolge AP, U2, U10 und Text", rows()[0].startswith("AP1 (+12 V)") and rows()[1].startswith("U2.1 ") and rows()[9].startswith("U10.1 ") and "(Spalte 6, Zeile 9)" in rows()[9])
ok("Anfangs nichts gewaehlt", not d.picked() and not d.free_btn.isEnabled() and not v.open_focus); before = m.board_state()
pos = lambda c, k: v.mapFromScene(QPointF(*(q * L.G for q in L.comp_pins(c)[k]))); vis = lambda c, k: v.viewport().rect().contains(pos(c, k))
def pick(i, mod=Qt.NoModifier): it = d.list.item(i); d.list.scrollToItem(it); QTest.mouseClick(d.list.viewport(), Qt.LeftButton, mod, d.list.visualItemRect(it).center()); app.processEvents()
tr = v.transform(); pick(1); ok("Sichtbarer Pin: Ansicht bleibt, Ring doppelt", v.fitted and v.open_focus == {(u2["id"], 0)}); w.grab().save(f"{OUT}/oben.png"); d.grab().save(f"{OUT}/liste_de.png")
v.scale(5, 5); v.centerOn(0, 0); app.processEvents(); h = vis(u2, 0); pick(1); ok("Springt auch bei schon gewaehlter Zeile", not h and vis(u2, 0) and abs(v.transform().m11() - tr.m11() * 5) < 1e-6)
pick(9); ok("Springt zu U10", vis(u, 0) and not vis(u2, 0)); w.mirror_act.trigger(); pick(1); ok("Springt auf der Loetseite", vis(u2, 0) and not vis(u, 0)); w.mirror_act.trigger()
ok("Projekt unveraendert", m.board_state() == before)
c0 = v.mapToScene(v.viewport().rect().center()); p = L.comp_pins(u2)[0]; q = L.comp_pins(a)[0]; m.wires.append({"a": list(p), "b": list(q), "color": "#e63946", "layer": "top"}); v.commit(); app.processEvents(); c1 = v.mapToScene(v.viewport().rect().center())
ok("Verbunden: Zeilen weg, naechster rueckt nach, kein Sprung", len(rows()) == 15 and len(d.picked()) == 1 and v.open_focus == set(d.picked()) and (c0 - c1).manhattanLength() < 2)
pick(0); pick(3, Qt.ShiftModifier); s = set(d.picked()); click(d.free_btn); ok("Vier absichtlich frei", len(s) == 4 and set(v.open_pins[1]) == s and len(rows()) == 11)
d.activateWindow(); QTest.keyClick(d, Qt.Key_Z, Qt.ControlModifier); app.processEvents(); ok("Strg+Z im Fenster", len(rows()) == 15)
m.components.remove(next(c for c in m.components if c["ref"] == "U10")); v.commit(); ok("Bauteil geloescht", len(rows()) == 7)
d.close(); app.processEvents(); ok("Schliessen: Markierung bleibt, Ring weg", v.show_open and w.open_btn.isChecked() and not v.open_focus)
click(w.open_btn); ok("Knopf aus", not v.show_open and not d.isVisible()); click(w.open_btn); ok("Knopf wieder an", d.isVisible() and len(rows()) == 7)
QTest.keyClick(d, Qt.Key_U, Qt.ControlModifier); app.processEvents(); ok("Strg+U im Fenster schliesst beides", not d.isVisible() and not v.show_open and not w.open_act.isChecked())
click(w.open_btn); w.load_project(os.path.join(sys.argv[1], "examples/power_supply_5v.lrp"), quiet=True); app.processEvents(); ok("Alles verbunden: Hinweis", not rows() and d.head.text() == "Keine offenen Pins.")
w.switch_language("en"); e = app._main_window; e.view.commit(); e.model.wires.clear(); e.view.commit(); app.processEvents(); e.open_act.trigger(); t = e._open_dlg; ok("Englisch", t.windowTitle() == "Open pins" and "column" in t.list.item(0).text() and t.free_btn.text() == "Intentionally open" and "jump" in t.head.text())
L.QSettings(*L.SETTINGS).setValue("lang", "de"); sys.stdout.flush(); os._exit(0)
