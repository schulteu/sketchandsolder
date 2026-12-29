import sys, os
os.environ["QT_QPA_PLATFORM"]="offscreen"; sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QDialog, QMessageBox
app = QApplication([]); app.setApplicationName(L.APP_NAME)
for lang in ("de", "en"):
    L.set_lang(lang); w = L.MainWindow(); w.show(); app.processEvents()
    print(lang, "Titel:", w.windowTitle())
    print(lang, "Menüs:", [a.text() for a in w.menuBar().actions()])
    shots = []
    def ex(self, lang=lang):
        self.show(); self.adjustSize(); app.processEvents()
        n = len(shots); shots.append(1)
        self.grab().save(f"/tmp/about_{lang}_{n}.png")
        if n == 0:
            b = [x for x in self.findChildren(L.QPushButton) if "…" in x.text()][0]; b.click()
        return 0
    QDialog.exec = ex
    w.show_about()
    print(lang, "Bilder:", len(shots))
os._exit(0)
