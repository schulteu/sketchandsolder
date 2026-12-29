"""Prüfung der Bibliotheken beim Start: Fälligkeit, Hinweis nur bei Befund, abschaltbar, DE/EN. Aufruf: python3 t281.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, faulthandler
from datetime import date, timedelta
faulthandler.dump_traceback_later(110, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt281"); shutil.rmtree("/tmp/cfgt281", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QDialog, QMessageBox
from PySide6.QtTest import QTest
from PySide6.QtCore import QTimer, QSettings, Qt
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a)); OUT = sys.argv[3] if len(sys.argv) > 3 else None
app = QApplication([]); L.init_library(); st = lambda: QSettings(*L.SETTINGS); T = L.T; day = date.today(); RUNS = []; DATA = {}
def fake(self):                                             # Antworten ohne Netz: danach läuft die echte Auswertung
    RUNS.append(1); self.errors = {} if DATA else {"x": "offline"}
    self.data = {k: v for n, ver, _u in self.rows for k, v in ((n, DATA.get(n) or (ver, "")), (n + "==", DATA.get(n + "==", [])))} if DATA else {}
    QTimer.singleShot(20, self.show_result)
L.LibrariesDialog.start_check = fake
st().clear(); ok("ohne Zustimmung nie fällig", not L.lib_check_due(day)); st().setValue("libs_auto", True); ok("fällig: noch nie geprüft", L.lib_check_due(day))
for n, want in ((0, False), (6, False), (7, True), (30, True), (-3, True)):
    st().setValue("libs_last", (day - timedelta(days=n)).isoformat()); ok(f"fällig nach {n} Tagen: {want}", L.lib_check_due(day) == want)
st().setValue("libs_last", "quatsch"); ok("fällig bei kaputtem Datum", L.lib_check_due(day))
st().setValue("libs_auto", False); ok("abgeschaltet", not L.lib_check_due(day))
UPD = {"PySide6-Essentials": ("98.1", "")}; VUL = {**UPD, "PySide6-Essentials==": [(["CVE-1"], "x", "98.1", "")]}; NONE = {"shiboken6==": []}
L.platform.python_version = lambda: "3.14.3"
for lang in ("de", "en"):
    L.set_lang(lang); st().clear(); st().setValue("libs_auto", True); w = L.MainWindow(); w.show()
    def go(data, clear=("libs_last",)):
        global DATA
        DATA = data; RUNS.clear(); [st().remove(k) for k in clear]; w.auto_check_libraries(); QTest.qWait(80); return getattr(w, "_lib_notice", None)
    ok(f"{lang}: nichts Neues, kein Hinweis", go(NONE) is None and RUNS and w._lib_check is None and st().value("libs_last") == day.isoformat())
    ok(f"{lang}: am selben Tag keine zweite Abfrage", go(NONE, ()) is None and not RUNS)
    ok(f"{lang}: offline still, nächster Start versucht es erneut", go({}) is None and RUNS and L.lib_check_due(day))
    b = go(UPD); ok(f"{lang}: Update-Hinweis sperrt nicht", b and b.isVisible() and not b.isModal() and b.icon() == QMessageBox.Information and "98.1" in b.informativeText() and b.text() == T("Für die Bibliotheken von SketchAndSolder gibt es Updates."), b and b.informativeText())
    if OUT: b.grab().save(f"{OUT}/start_{lang}_update.png")
    seen = []
    def look(): z = app.activeModalWidget(); seen.append((type(z).__name__, z.tab.item(1, 2).text(), z.auto.isChecked())); (z.grab().save(f"{OUT}/start_{lang}_details.png") if OUT else None); z.auto.setChecked(False); z.reject()
    QTimer.singleShot(150, look); next(x for x in b.buttons() if x.text() == T("Einzelheiten anzeigen …")).click(); QTest.qWait(300)
    ok(f"{lang}: Einzelheiten, Häkchen schaltet ab", seen == [("LibrariesDialog", "98.1", True)] and not L.lib_check_due(day + timedelta(days=30)) and w._lib_check is None and w._lib_notice is None, seen)
    ok(f"{lang}: abgeschaltet, keine Abfrage", go(UPD) is None and not RUNS); st().setValue("libs_auto", True)
    ok(f"{lang}: dasselbe Update nur einmal gemeldet", go(UPD) is None and RUNS); b = go({"PySide6-Essentials": ("98.2", "")}); ok(f"{lang}: neueres Update wieder gemeldet", b is not None); b.close(); QTest.qWait(20)
    for i in (1, 2): b = go(VUL); ok(f"{lang}: Lücke jedes Mal gemeldet ({i})", b and b.icon() == QMessageBox.Warning); b.close(); QTest.qWait(20)
    ok(f"{lang}: aufgeräumt", w._lib_notice is None and w._lib_check is None)
    d = QDialog(w); d.setModal(True); d.show(); QTest.qWait(30); r = go(VUL); ok(f"{lang}: wartet auf offenen Dialog", r is None); d.close(); QTest.qWait(3300); ok(f"{lang}: danach gemeldet", getattr(w, "_lib_notice", None) is not None)
    DATA = VUL; w.show_error_log if 0 else None; QTimer.singleShot(150, lambda: app.activeModalWidget().reject()); w.show_libraries(); ok(f"{lang}: Menü schließt den Hinweis", w._lib_notice is None)
    st().remove("libs_last"); w.auto_check_libraries(); w._language_switch = True; w.close(); w.deleteLater(); QTest.qWait(100)
ok("keine Fehler", not errs); sys.stdout.flush(); os._exit(0)
