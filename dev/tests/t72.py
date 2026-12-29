# Test englische Ablage: python3 t72.py <dir> <modus: new|old|mixed>
import sys, os, json, shutil
os.environ["QT_QPA_PLATFORM"]="offscreen"; sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QMessageBox
from PySide6.QtCore import QSettings
app = QApplication([])
mode = sys.argv[2]
print("Modus", mode, "LIB", len(L.LIB), "Fehler", L.LIB_ERRORS)
cats = {L.category_of(t) for _n, _p, t, _x, _i in L.LIB}
print("unbekannte Kategorien:", sorted(c for c in cats if c not in L.CATEGORIES and c != L.OTHER_CAT))
miss = [r for refs in L.LIB_DS.values() for r in refs if not L.datasheet_url(r)[1]]
print("Datenblätter:", sum(len(v) for v in L.LIB_DS.values()), "fehlen:", miss[:5])
ids = [t for _n, _p, t, _x, _i in L.LIB]
print("doppelte Listeneinträge:", len(L.LIB) - len(set((n, t) for n, _p, t, _x, _i in L.LIB)))
print("eigene Typen:", [t for t in L.DEFS if L.is_own_type(t)], "eigene Zuordnungen:", L.load_user_ds()["assigned"])
print("Dateien library:", sorted(os.listdir(L.LIB_DIR))[:4], "...")
sc = L.legacy_scan(); print("scan:", len(sc["lib"]), "alte JSONs,", len(sc["pdfs"]), "PDFs im Hauptordner")
L.set_lang("de"); w = L.MainWindow(); w.show(); app.processEvents()
tops = [w.lib.topLevelItem(i).text(0) for i in range(w.lib.topLevelItemCount())]; print("DE:", tops[:6])
# Aufräumen per Dialog (Knopf „Aufräumen“ automatisch)
QSettings(*L.SETTINGS).remove("legacy_cleanup")
orig_exec = QMessageBox.exec
def fake_exec(self):
    print("  Frage:", self.text()[:60], "|", self.informativeText()[:90].replace("\n", " "))
    for b in self.buttons():
        if b.text() == L.T("Aufräumen"):
            self._clicked = b
    return 0
QMessageBox.exec = fake_exec
QMessageBox.clickedButton = lambda self: getattr(self, "_clicked", None)
QMessageBox.information = staticmethod(lambda *a, **k: print("  Info:", a[2].replace("\n", " | ")))
w.check_legacy()
print("nach Aufräumen: LIB", len(L.LIB), "Fehler", L.LIB_ERRORS)
sc = L.legacy_scan(); print("scan:", len(sc["lib"]), len(sc["pdfs"]), "übrig:", [p.name for p in sc["pdfs"]])
miss = [r for refs in L.LIB_DS.values() for r in refs if not L.datasheet_url(r)[1]]
print("Datenblätter fehlen:", miss[:5], "eigene Zuordnungen:", L.load_user_ds()["assigned"])
print("eigene Typen:", [(t, L.DEFS[t].get("datasheet"), L.DEFS[t].get("category")) for t in L.DEFS if L.is_own_type(t)])
w.check_legacy(True)
L.set_lang("en"); w2 = L.MainWindow(); app.processEvents()
print("EN:", [w2.lib.topLevelItem(i).text(0) for i in range(w2.lib.topLevelItemCount())][:6])
os._exit(0)
