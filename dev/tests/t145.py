"""Fassung verschieben: eingestecktes IC wandert mit (Maus, Pfeiltasten, Rand, Rückgängig, Gruppen). Aufruf: python3 t145.py <Testkopie> new"""
import sys, os, shutil, faulthandler
faulthandler.dump_traceback_later(90, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt145"); shutil.rmtree("/tmp/cfgt145", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QPointF, Qt
from PySide6.QtTest import QTest
def ok(n, c): print(("ok   " if c else "FAIL ") + n, flush=True)
app = QApplication([]); w = L.MainWindow(); w.resize(1400, 850); w.show(); app.processEvents(); m, v = w.model, w.view
def put(tid, x, y, p=None, value="X"):
    c = v.make_comp((tid, "XIC" if "socket" in tid else "IC", tid, p or {}), x, y, 0, value=value); m.next_id += 1; m.components.append(c); return c
def pt(x, y): return v.mapFromScene(QPointF(x * L.G, y * L.G))
def drag(a, b, esc=False):
    vp = v.viewport(); QTest.mousePress(vp, Qt.LeftButton, Qt.NoModifier, pt(*a))
    for k in (1, 2, 3, 4): QTest.mouseMove(vp, pt(a[0] + (b[0] - a[0]) * k / 4, a[1] + (b[1] - a[1]) * k / 4)); app.processEvents()
    QTest.mouseRelease(vp, Qt.LeftButton, Qt.NoModifier, pt(*b)); app.processEvents()
def pos(c): c = m.comp(c["id"]); return c["x"], c["y"]
def fresh():
    m.reset(39, 27, 100, 70); s = put("ic_socket_narrow", 5, 5, {"n": 8}, ""); i = put("opamp_ne5532_dip8", 5, 5); o = put("opamp_tl072_dip8", 20, 5); m.commit(); v.sels = []; v.refresh(); v.fit(); app.processEvents(); return s, i, o
s, i, o = fresh(); drag((5.4, 4.6), (9.4, 8.6)); ok("Maus: Fassung am Rand gezogen, IC wandert mit", pos(s) == (9, 9) and pos(i) == (9, 9) and pos(o) == (20, 5) and L.seated_ics(m, m.comp(s["id"])) == [m.comp(i["id"])])
ok("Auswahl bleibt nur die Fassung", v.sels == [("c", s["id"])])
v.undo(); ok("Ein Rückgängig-Schritt für beide", pos(s) == (5, 5) and pos(i) == (5, 5)); v.redo(); ok("Wiederholen", pos(s) == pos(i) == (9, 9))
s, i, o = fresh(); drag((6.5, 6.5), (6.5, 14.5)); ok("IC allein herausziehen, Fassung bleibt", pos(s) == (5, 5) and pos(i) == (5, 13))
s, i, o = fresh(); v.sels = [("c", s["id"])]; QTest.keyClick(v, Qt.Key_Right); QTest.keyClick(v, Qt.Key_Down); ok("Pfeiltasten", pos(s) == pos(i) == (6, 6))
s, i, o = fresh(); v.sels = [("c", s["id"]), ("c", i["id"])]; QTest.keyClick(v, Qt.Key_Right); ok("Beide markiert: nur einmal verschoben", pos(s) == pos(i) == (6, 5))
s, i, o = fresh(); drag((5.4, 4.6), (20.4, 4.6)); ok("Über fremdem IC losgelassen", pos(s) == pos(i) == (20, 5)); m.components.remove(m.comp(i["id"])); m.commit(); v.refresh()
s, i, o = fresh(); m.components.remove(i); m.commit(); v.refresh(); drag((5.4, 4.6), (20.4, 4.6)); drag((5.4, 4.6), (5.4, 4.6)); ok("Leere Fassung unter ein IC gezogen, IC bleibt liegen", pos(s) == (20, 5) and pos(o) == (20, 5)); drag((20.4, 4.6), (22.4, 10.6)); ok("Danach wandert es mit", pos(s) == pos(o) == (22, 11))
s, i, o = fresh(); v.sels = [("c", s["id"])]; [QTest.keyClick(v, Qt.Key_Left) for _ in range(9)]; ok("Am Rand bleiben beide zusammen", pos(s) == pos(i) and pos(s)[0] == 0)
s, i, o = fresh(); i["g"] = o["g"] = 1; m.next_gid = 2; m.commit(); v.sels = [("c", s["id"])]; QTest.keyClick(v, Qt.Key_Down); ok("Gruppe des ICs wandert geschlossen mit", pos(s) == pos(i) == (5, 6) and pos(o) == (20, 6))
s, i, o = fresh(); m.wires.append({"a": [5, 8], "b": [5, 12], "layer": "bot", "color": "#e8923a"}); m.commit(); drag((5.4, 4.6), (8.4, 4.6)); ok("Drähte bleiben wie bei jedem Bauteil liegen", pos(i) == (8, 5) and m.wires[0]["a"] == [5, 8]); os._exit(0)
