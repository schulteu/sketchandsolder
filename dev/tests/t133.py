"""Bauteilliste beim Start zugeklappt, Kategorie „Zuletzt verwendet“. Aufruf: python3 t133.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, faulthandler
faulthandler.dump_traceback_later(90, exit=True)
os.environ["QT_QPA_PLATFORM"] = "offscreen"; sys.path.insert(0, sys.argv[1])
os.environ["XDG_CONFIG_HOME"] = "/tmp/cfgt133"; shutil.rmtree("/tmp/cfgt133", ignore_errors=True)
import SketchAndSolder as L
from PySide6.QtCore import Qt, QPointF, QSettings
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t133"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n)
app = QApplication([]); K = Qt.UserRole + 1
def win():
    w = L.MainWindow(); w.resize(1200, 850); w.show(); app.processEvents(); return w
def tops(w): return [w.lib.topLevelItem(k) for k in range(w.lib.topLevelItemCount())]
def rec(w):
    t = w.lib.topLevelItem(0)
    return [t.child(k).data(0, Qt.UserRole) for k in range(t.childCount())] if t.data(0, K) == L.RECENT_PARTS_KEY else None
def closed(w): return not any(t.isExpanded() or any(t.child(k).isExpanded() for k in range(t.childCount())) for t in tops(w))
idx = lambda t: next(i for i, e in enumerate(L.LIB) if e[2] == t)
def place(w, i, x, y):
    w.view.set_template(i); QTest.mouseClick(w.view.viewport(), Qt.LeftButton, Qt.NoModifier, w.view.mapFromScene(QPointF(x * L.G, y * L.G)))
w = win(); v = w.view
ok("Start: alles zugeklappt", closed(w)); ok("Ohne Eintraege keine Kategorie", rec(w) is None); w.grab().save(f"{OUT}/start.png")
r = w.lib.visualItemRect(tops(w)[2]); P = r.center()
QTest.mouseClick(w.lib.viewport(), Qt.LeftButton, Qt.NoModifier, P); ok("Klick klappt auf", tops(w)[2].isExpanded())
QTest.mouseClick(w.lib.viewport(), Qt.LeftButton, Qt.NoModifier, P); ok("Klick klappt zu", closed(w))
QTest.mouseClick(w.lib.viewport(), Qt.LeftButton, Qt.NoModifier, P); QTest.mouseDClick(w.lib.viewport(), Qt.LeftButton, Qt.NoModifier, P); print("     nach Doppelklick offen:", tops(w)[2].isExpanded())
if not tops(w)[2].isExpanded(): w.on_lib_click(tops(w)[2])
keep = tops(w)[2].data(0, K)
a, b = idx("bc546_7_8_npn"), idx("diode_1n4148_liegend")
place(w, a, 10, 10); place(w, b, 20, 10); ok("Neuestes zuerst", rec(w) == [b, a]); place(w, a, 10, 20); ok("Erneut gesetzt rueckt nach vorn", rec(w) == [a, b])
ok("Neue Kategorie zu, offene bleibt offen", not tops(w)[0].isExpanded() and [t.data(0, K) for t in tops(w) if t.isExpanded()] == [keep])
w.on_lib_click(tops(w)[0]); leaf = tops(w)[0].child(1); w.lib.setCurrentItem(leaf); w.on_lib_click(leaf); ok("Klick waehlt das Bauteil", v.template == L.LIB[b])
QTest.mouseClick(v.viewport(), Qt.LeftButton, Qt.NoModifier, v.mapFromScene(QPointF(20 * L.G, 20 * L.G)))
ok("Offen, Markierung wandert mit", rec(w) == [b, a] and tops(w)[0].isExpanded() and [i.data(0, Qt.UserRole) for i in w.lib.selectedItems()] == [b])
n = len(w.model.components); w.view.set_template(a); QTest.mouseClick(v.viewport(), Qt.LeftButton, Qt.NoModifier, v.mapFromScene(QPointF(0, 0))); ok("Nicht gesetzt = nicht gemerkt", len(w.model.components) > n or rec(w) == [b, a])
ok("Anschlusspin und Text zaehlen nicht", not L.remember_parts([L.LIB[idx(L.CONN_ID)], L.LIB[idx(L.LABEL_ID)]]))
w.lib_filter.setText("npn"); ok("Suche: ohne Zuletzt verwendet, Treffer offen", rec(w) is None and all(t.isExpanded() for t in tops(w)) and w.lib_hits.text().startswith("20"))
place(w, a, 30, 20); ok("Setzen waehrend der Suche", rec(w) is None); w.lib_filter.clear(); ok("Nach der Suche wie vorher", rec(w)[0] == a and {t.data(0, K) for t in tops(w) if t.isExpanded()} == {keep, L.RECENT_PARTS_KEY})
w.grab().save(f"{OUT}/offen.png")
base = [i for i, e in enumerate(L.LIB) if e[2] not in (L.CONN_ID, L.LABEL_ID)]
w.place_parts([(L.LIB[i], "", None) for i in base[:4]]); ok("Rechner: Alle auf Platine legen", set(rec(w)[:4]) == set(base[:4]))
w.parts_used([L.LIB[i] for i in base[20:33]]); ok("Hoechstens zehn", rec(w) == base[32:22:-1])
QSettings(*L.SETTINGS).sync(); w.hide(); L.set_lang("en"); w2 = win()
ok("Neustart englisch: gemerkt und zugeklappt", rec(w2) == base[32:22:-1] and closed(w2)); print("    ", tops(w2)[0].text(0), "|", tops(w2)[0].child(0).text(0))
S = QSettings(*L.SETTINGS); S.setValue("recent_parts", '[["gibtsnicht","x"],["bc546_7_8_npn","alter Name"],5]'); w2.fill_lib(); ok("Fehlende weg, umbenannte gefunden", rec(w2) == [a])
for bad in ("kaputt", "5", "{}"): S.setValue("recent_parts", bad); w2.fill_lib(); ok("Defekte Einstellung " + bad, rec(w2) is None)
sys.stdout.flush(); os._exit(0)
