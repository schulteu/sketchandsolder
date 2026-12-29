import sys, os
os.environ["QT_QPA_PLATFORM"]="offscreen"; sys.path.insert(0, sys.argv[1])
import faulthandler; faulthandler.dump_traceback_later(90, exit=True)
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
from PySide6.QtPrintSupport import QPrinter
app = QApplication([]); print("errors:", L.LIB_ERRORS)
w = L.MainWindow(); w.show(); v = w.view; m = w.model
m.reset(46, 16, 120, 43)
E = {t[0]: t for t in L.LIB}
sel = [("Diode DO-41 liegend", 2, 3), ("Diode DO-41 stehend", 12, 3), ("LED 5 mm rot", 16, 3), ("LED 3 mm gelb", 20, 3),
       ("7805 (+5 V, 1 A)", 25, 4), ("Spannungsregler LM317 TO-220 (einstellbar)", 31, 4), ("78L05 (+5 V, 100 mA)", 37, 4),
       ("Brückengleichrichter KBL (flach, 4 A)", 2, 11), ("Diode DO-35 liegend", 14, 11)]
el = [t for t in L.LIB if t[0].startswith("Elko")]; print([t[0] for t in el][:3])
sel.append((el[1][0], 25, 11)); sel.append((el[2][0], 29, 11))
for n, x, y in sel:
    c = v.make_comp(E[n], x, y, 0); m.components.append(c); m.next_id += 1
    if not m.pins_inside(c): print("OUT", n)
v.commit()
for nm, o in (("top", {"top": True, "bottom": False, "lists": False, "plain": False, "scale": "fit"}),
              ("ink", {"top": True, "bottom": False, "lists": False, "plain": True, "scale": "fit"}),
              ("bot", {"top": False, "bottom": True, "lists": False, "plain": False, "scale": "fit"})):
    pr = w._make_printer(); pr.setOutputFormat(QPrinter.PdfFormat); pr.setOutputFileName(f"/tmp/pl2_{nm}.pdf"); w.paint_print(pr, o)
os._exit(0)
