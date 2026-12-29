import sys, os
os.environ["QT_QPA_PLATFORM"]="offscreen"; sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
from PySide6.QtPrintSupport import QPrinter
app = QApplication([])
print("Fehler:", L.LIB_ERRORS)
smd = [(i, e) for i, e in enumerate(L.LIB) if L.DEFS[e[2]].get("smd")]
print("SMD:", len(smd), [e[0] for i, e in smd][:3], "Gruppe:", L.LIB_GROUP.get(smd[0][0]), "Kat:", L.category_of(smd[0][1][2]))
w = L.MainWindow(); w.resize(1300, 850); w.show()
pick = [L.LIB[smd[-1][0]], L.LIB[smd[4][0]], [e for e in L.LIB if e[2] == "spannungsregler_to_220_7805"][0]]
w.place_parts([(t, "", None) for t in pick])
for c in w.model.components: print(c["ref"], c["type"], L.comp_pins(c))
w.view.set_mirror(False); app.processEvents(); w.fit() if hasattr(w, "fit") else None
v = w.view; v.resetTransform(); v.scale(2.2, 2.2); v.centerOn(v.scene_.itemsBoundingRect().center()) if False else None
import math
xs = [p[0] for c in w.model.components for p in L.comp_pins(c)]; ys = [p[1] for c in w.model.components for p in L.comp_pins(c)]
v.centerOn((min(xs)+max(xs))/2*L.G, (min(ys)+max(ys))/2*L.G - 40)
app.processEvents(); v.viewport().grab().save("/tmp/smd_top.png")
v.set_mirror(True) if hasattr(v, "set_mirror") else None
app.processEvents(); v.centerOn(v.mapToScene(v.viewport().rect().center())); app.processEvents(); v.viewport().grab().save("/tmp/smd_bot.png")
for plain in (True, False):
    o = {"top": True, "bottom": True, "lists": True, "plain": plain, "scale": "1:1", "titleblock": True}
    pr = w._make_printer(); pr.setOutputFormat(QPrinter.PdfFormat); pr.setOutputFileName(f"/tmp/smd_{int(plain)}.pdf"); w.paint_print(pr, o)
print("Druck ok")
os._exit(0)
