"""Knopf „Lötseite“ in der Werkzeugleiste: schaltet um, bleibt mit Menü und Strg+M gleich, Deutsch und Englisch.
Aufruf: python3 <Test>.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, faulthandler
faulthandler.dump_traceback_later(60, exit=True)
os.environ["QT_QPA_PLATFORM"] = "offscreen"; sys.path.insert(0, sys.argv[1])
os.environ["XDG_CONFIG_HOME"] = "/tmp/cfgbtn"; shutil.rmtree("/tmp/cfgbtn", ignore_errors=True)
import SketchAndSolder as L
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QToolBar
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/tbtn"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n)
app = QApplication([]); w = L.MainWindow()
def check(w, text, menu, lang):
    w.resize(1300, 800); w.show(); w.load_project(os.path.join(sys.argv[1], "examples", "power_supply_5v.lrp"), quiet=True); app.processEvents()
    b = next(tb.widgetForAction(w.mirror_act) for tb in w.findChildren(QToolBar) if tb.widgetForAction(w.mirror_act)); v = w.view
    st = lambda: {b.isChecked(), w.mirror_act.isChecked(), v.mirror, v.transform().m11() < 0}
    ok(lang + ": Beschriftung", b.text() == text and w.mirror_act.text() == menu and b.isVisible() and "Ctrl+M" in b.toolTip())
    w.grab().save(f"{OUT}/{lang}_oben.png"); d = w.model.board_state()
    QTest.mouseClick(b, Qt.LeftButton); app.processEvents(); ok(lang + ": Knopf an", st() == {True}); w.grab().save(f"{OUT}/{lang}_loet.png")
    w.mirror_act.trigger(); ok(lang + ": Menue schaltet Knopf aus", st() == {False})
    QTest.mouseClick(b, Qt.LeftButton); v.set_tool("wire_bot"); v.fit(); ok(lang + ": bleibt bei Werkzeugwechsel und Einpassen", st() == {True})
    QTest.mouseClick(b, Qt.LeftButton); ok(lang + ": Knopf aus, Projekt unveraendert", st() == {False} and w.model.board_state() == d)
check(w, "Lötseite", "Lötseite (gespiegelt)", "de"); w.mirror_act.trigger(); w.switch_language("en")
check(app._main_window, "Solder side", "Solder side (mirrored)", "en")
L.QSettings(*L.SETTINGS).setValue("lang", "de"); sys.stdout.flush(); os._exit(0)
