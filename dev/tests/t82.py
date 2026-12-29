import sys, os
os.environ["QT_QPA_PLATFORM"]="offscreen"; sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QDialog, QPushButton
from PySide6.QtCore import QTimer
from PySide6.QtPrintSupport import QPrinter
app = QApplication([])
for _n in ("information","warning"):
    setattr(L.QMessageBox,_n,staticmethod(lambda *a,**k: print("MELDUNG:",a[2])))
print("Fehler:", L.LIB_ERRORS)
mc = [e for e in L.LIB if e[2].startswith("mcu_")]; print([e[0] for e in mc])
for e in mc:
    n, rows = L.pinout_of(e[2]); print(e[2], len(rows), len(L.DEFS[e[2]]["pins"]), L.datasheets_of(e[2]))
w = L.MainWindow(); w.resize(1400, 900); w.show()
w.place_parts([(t, "", None) for t in mc])
for c in w.model.components: print(c["ref"], L.comp_pins(c)[:1], L.comp_bbox(c), L.comp_pin_names(c)[:4])
v = w.view; v.resetTransform(); v.scale(1.25, 1.25)
xs = [p[0] for c in w.model.components for p in L.comp_pins(c)]; ys = [p[1] for c in w.model.components for p in L.comp_pins(c)]
v.centerOn((min(xs)+max(xs))/2*L.G, (min(ys)+max(ys))/2*L.G+40); v.refresh(); app.processEvents(); v.viewport().grab().save("/tmp/mcu_top.png")

v.set_mirror(True); app.processEvents(); v.centerOn((min(xs)+max(xs))/2*L.G, (min(ys)+max(ys))/2*L.G+40); app.processEvents(); v.viewport().grab().save("/tmp/mcu_bot.png")
# Eigenschaften: Knopf
v.sel = ("c", w.model.components[0]["id"]) if "id" in w.model.components[0] else v.sel
def grab_dlg():
    for d in app.topLevelWidgets():
        if isinstance(d, QDialog) and d.isVisible():
            d.grab().save(f"/tmp/pinout_{L.LANG}.png"); d.reject()
QTimer.singleShot(300, grab_dlg); w.show_pinout(mc[0][2], mc[0][0])
for plain in (True, False):
    o = {"top": True, "bottom": True, "lists": True, "plain": plain, "scale": "1:1", "titleblock": True}
    pr = w._make_printer(); pr.setOutputFormat(QPrinter.PdfFormat); pr.setOutputFileName(f"/tmp/mcu_{int(plain)}.pdf"); w.paint_print(pr, o)
print("Druck ok")
L.set_lang("en"); w2 = L.MainWindow()
QTimer.singleShot(300, grab_dlg); w2.show_pinout(mc[1][2], mc[1][0])
print(L.pinout_of(mc[2][2])[1][:3])
os._exit(0)
