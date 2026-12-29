import sys, os
os.environ["QT_QPA_PLATFORM"]="offscreen"; sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
from PySide6.QtPrintSupport import QPrinter
app = QApplication([])
print("Fehler:", L.LIB_ERRORS)
bo = [e for e in L.LIB if L.category_of(e[2]) == "Pads"]; print([e[0] for e in bo])
w = L.MainWindow(); w.resize(1300, 850); w.show()
tops = [w.lib.topLevelItem(i).text(0) for i in range(w.lib.topLevelItemCount())]; print(tops[-3:])
w.place_parts([(t, v, None) for t, v in zip(bo, ("NE5532", "LM324", "74HC595"))])
for c in w.model.components: print(c["ref"], c["value"], L.comp_pins(c)[:2], L.comp_bbox(c))
c = w.model.components[0]; c["p"] = dict(c.get("p", {}), d=5) if "p" in c else None
v = w.view; v.resetTransform(); v.scale(1.6, 1.6)
xs = [p[0] for c in w.model.components for p in L.comp_pins(c)]; ys = [p[1] for c in w.model.components for p in L.comp_pins(c)]
v.centerOn((min(xs)+max(xs))/2*L.G, (min(ys)+max(ys))/2*L.G); v.refresh(); app.processEvents(); v.viewport().grab().save("/tmp/bo_top.png")
for plain in (True, False):
    o = {"top": True, "bottom": True, "lists": True, "plain": plain, "scale": "1:1", "titleblock": True}
    pr = w._make_printer(); pr.setOutputFormat(QPrinter.PdfFormat); pr.setOutputFileName(f"/tmp/bo_{int(plain)}.pdf"); w.paint_print(pr, o)
print("Druck ok", list(w.model.components[0].keys()))
L.set_lang("en"); w2 = L.MainWindow(); print([w2.lib.topLevelItem(i).text(0) for i in range(w2.lib.topLevelItemCount())][-2:])
os._exit(0)
