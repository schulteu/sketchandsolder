import sys, os, json, shutil
os.environ["QT_QPA_PLATFORM"]="offscreen"; sys.path.insert(0, sys.argv[1])
import faulthandler; faulthandler.dump_traceback_later(120, exit=True)
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QFileDialog, QMessageBox
from PySide6.QtPrintSupport import QPrinter
from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QMouseEvent
app = QApplication([])
# --- Ablesen mit der Maus
d = L.BandfilterDialog(); d.show(); app.processEvents()
pl = d.plot; pl.grab()
x = pl._geo[0] + pl._geo[2] * 0.45
ev = QMouseEvent(QMouseEvent.MouseMove, QPointF(x, 60), QPointF(x, 60), Qt.NoButton, Qt.NoButton, Qt.NoModifier)
app.sendEvent(pl, ev); app.processEvents()
print("Ablesen BF:", L.fmt_f(pl.readout(x)[0]), [(t, round(v, 2)) for t, _c, v in pl.readout(x)[1]])
pl.grab().save("/tmp/hover_bf.png")
t = L.DTCDialog(); t.show(); app.processEvents(); t.plot.grab()
x2 = t.plot._geo[0] + t.plot._geo[2] * 0.62; t.plot.hover_x = x2
print("Ablesen DTC:", L.fmt_f(t.plot.readout(x2)[0]), [(a, round(v, 2)) for a, _c, v in t.plot.readout(x2)[1]])
t.plot.grab().save("/tmp/hover_dtc.png")
# --- Projektdaten
shutil.rmtree("/tmp/pj", ignore_errors=True); os.makedirs("/tmp/pj")
w = L.MainWindow(); w.show()
m = w.model
w.model.meta = {"name": "QRP-Empfänger 40 m", "author": "Uwe", "started": "2026-12-20",
                "description": "Direktmischer für 7,0–7,2 MHz mit NE612, DTC-Bandpass am Eingang und LM386-NF-Verstärker.\nVersorgung 12 V.",
                "history": [{"rev": "1", "date": "2026-12-20", "author": "Uwe", "text": "Projekt angelegt"},
                            {"rev": "2", "date": "2026-12-22", "author": "Uwe", "text": "DTC-Bandpass ergänzt"},
                            {"rev": "3", "date": "2026-12-23", "author": "Uwe", "text": "NF-Teil auf LM386 umgestellt, Elko C12 auf 220 µF vergrößert"}]}
QFileDialog.getSaveFileName = staticmethod(lambda *a, **k: ("/tmp/pj/QRP40.lrp", ""))
w.save_as()
print("Pfad:", w.path, "| Ordner:", sorted(os.listdir("/tmp/pj/QRP40")))
js = json.load(open("/tmp/pj/QRP40/QRP40_projekt.json", encoding="utf-8"))
print("JSON:", js["name"], js["author"], js["started"], len(js["history"]), js["file"], js["board"])
QMessageBox.question = staticmethod(lambda *a, **k: QMessageBox.Yes)
QFileDialog.getSaveFileName = staticmethod(lambda *a, **k: ("/tmp/pj/QRP40/QRP40.lrp", ""))
w.save_as()   # zweites Mal: Datei liegt schon im gleichnamigen Ordner -> kein neuer Unterordner
print("2. Speichern unter:", w.path)
# Neu laden
w2 = L.MainWindow()
QFileDialog.getOpenFileName = staticmethod(lambda *a, **k: ("/tmp/pj/QRP40/QRP40.lrp", ""))
w2.open_file(); print("geladen:", w2.model.meta["name"], len(w2.model.meta["history"]), w2.windowTitle()[:60])
# Projektdaten-JSON hat Vorrang
js["author"] = "Uwe S."; json.dump(js, open("/tmp/pj/QRP40/QRP40_projekt.json", "w", encoding="utf-8"))
w2.open_file(); print("JSON-Vorrang:", w2.model.meta["author"])
# Alte Datei ohne meta
old = json.loads(w.model.dump()); old.pop("meta"); open("/tmp/pj/alt.lrp", "w").write(json.dumps(old))
QFileDialog.getOpenFileName = staticmethod(lambda *a, **k: ("/tmp/pj/alt.lrp", ""))
w3 = L.MainWindow(); w3.open_file(); print("alt:", w3.model.meta)
# Dialog
dlg = L.ProjectDialog(w.model.meta); dlg.add_entry(); dlg.hist.item(3, 3).setText("Test"); mm = dlg.meta()
print("Dialog:", mm["history"][-1], mm["started"])
dlg.show(); app.processEvents(); dlg.grab().save("/tmp/projdlg.png")
# Druck PDF
for plain in (True, False):
    o = {"top": True, "bottom": True, "lists": True, "plain": plain, "scale": "1:1", "titleblock": True}
    pr = w._make_printer(); pr.setOutputFormat(QPrinter.PdfFormat); pr.setOutputFileName(f"/tmp/pj/druck_{int(plain)}.pdf")
    w.paint_print(pr, o)
o["titleblock"] = False; pr = w._make_printer(); pr.setOutputFormat(QPrinter.PdfFormat); pr.setOutputFileName("/tmp/pj/druck_ohne.pdf"); w.paint_print(pr, o)
L.set_lang("en"); we = L.MainWindow(); we.model.meta = w.model.meta; we.path = w.path
pr = we._make_printer(); pr.setOutputFormat(QPrinter.PdfFormat); pr.setOutputFileName("/tmp/pj/druck_en.pdf"); we.paint_print(pr, dict(o, titleblock=True))
print("ok")
os._exit(0)
