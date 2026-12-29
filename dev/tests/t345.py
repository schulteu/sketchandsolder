"""Öffnen-Dialoge zeigen nur .lrp-Dateien (deutsch und englisch); ein Projekt mit anderer Endung lädt weiterhin.
Aufruf: python3 t345.py <Testkopie>"""
import sys, os, shutil, time, faulthandler
from pathlib import Path
faulthandler.dump_traceback_later(50, exit=True)
os.environ["QT_QPA_PLATFORM"] = "offscreen"; sys.path.insert(0, sys.argv[1])
os.environ["XDG_CONFIG_HOME"] = "/tmp/cfg345"; shutil.rmtree("/tmp/cfg345", ignore_errors=True)
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QFileDialog, QListView, QMessageBox
OUT = Path("/tmp/t345"); shutil.rmtree(OUT, ignore_errors=True); OUT.mkdir(parents=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n)
app = QApplication([]); w = L.MainWindow(); w.show(); empty = w.model.dump()
src = L.EXAMPLES_DIR / "power_supply_5v.lrp"
prj, old = OUT / "Größe.lrp", OUT / "alt.json"
shutil.copy(src, prj); shutil.copy(src, old); shutil.copy(L.EXAMPLES_DIR / "power_supply_5v_projekt.json", OUT / "Größe_projekt.json")
filters = []
real = QFileDialog.getOpenFileName
def fake(parent, title, folder, flt):
    filters.append(flt); return "", ""
L.QFileDialog.getOpenFileName = staticmethod(fake)
def press_find(self):
    """Meldungsfenster „Projekt nicht gefunden“: Knopf „Projekt suchen …“ drücken."""
    [b for b in self.buttons() if self.buttonRole(b) == QMessageBox.AcceptRole][0].click()
L.QMessageBox.exec = press_find
for lang, want in (("de", "SketchAndSolder-Projekt (*.lrp)"), ("en", "SketchAndSolder project (*.lrp)")):
    L.set_lang(lang); filters.clear()
    w.open_file()
    w.open_recent(str(OUT / "fehlt.lrp"))
    st = L.QSettings(*L.SETTINGS); st.setValue("last_project", str(OUT / "fehlt.lrp")); st.setValue("open_last", True); st.sync()
    w.open_last_project()
    ok(f"{lang}: Oeffnen, Zuletzt geoeffnet und letztes Projekt zeigen nur .lrp {filters}", filters == [want] * 3)
# der Filter blendet die Projektdaten im echten Dialog aus (nicht der Windows-eigene Dialog, sondern der von Qt)
d = QFileDialog(None, "", str(OUT), filters[0]); d.setOption(QFileDialog.DontUseNativeDialog); d.show()
view = d.findChild(QListView, "listView"); end = time.time() + 5; names = []
while time.time() < end and not names:
    app.processEvents(); names = [view.model().index(r, 0, view.rootIndex()).data() for r in range(view.model().rowCount(view.rootIndex()))]
ok(f"Dialog listet nur das Projekt {names}", names == ["Größe.lrp"])
d.close(); L.QFileDialog.getOpenFileName = real
ok("Projekt .lrp laedt", w.load_project(str(prj)) and len(w.model.components) == 13)
w.model.load_str(empty)
ok("aeltere Datei mit Endung .json laedt weiterhin", w.load_project(str(old)) and len(w.model.components) == 13)
print("fertig"); sys.stdout.flush(); os._exit(0)
