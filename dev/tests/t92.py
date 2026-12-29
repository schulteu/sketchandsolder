"""Gemeinsames Aussehen der Textbeschriftungen: Fläche an/aus, Schriftfarben, Speichern der Einstellung, Druck, Englisch.
Aufruf: python3 t92.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, faulthandler
faulthandler.dump_traceback_later(60, exit=True)
os.environ["QT_QPA_PLATFORM"] = "offscreen"; sys.path.insert(0, sys.argv[1])
os.environ["XDG_CONFIG_HOME"] = "/tmp/cfg92"; shutil.rmtree("/tmp/cfg92", ignore_errors=True)
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QImage, QPainter, QColor
from PySide6.QtPrintSupport import QPrinter
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t92"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n)
app = QApplication([]); w = L.MainWindow(); w.show(); v, m = w.view, w.model
m.reset(L.holes_for(80), L.holes_for(50), 80, 50)
LB = [t for t in L.LIB if not t[2].startswith("eska")]            # feste Auswahl, unabhängig von später ergänzten Haltern
w.place_parts([(LB[i], "1k", None) for i in (0, 30, 45)])
tpl = next(t for t in L.LIB if t[2] == L.LABEL_ID)
for x, y, t, pt, rot in ((8, 15, "DL9UWE", 14, 0), (22, 3, "Netzteil", 8, 0), (27, 12, "HF", 10, 2), (19, 16, "klein", 5, 0), (15, 6, "Zeile 1\nZeile 2", 8, 0)):
    v.label_pt = pt; c = v.make_comp(tpl, x, y, rot, value=t); m.next_id += 1; m.components.append(c)
v.commit(); st0 = m.board_state()
ok("Standard Flaeche + Dunkelblau", L.LABEL_STYLE == {"fill": True, "color": "Dunkelblau"} and w.label_fill_act.isChecked())
def pixels(plain):
    """Farben im Bild eines Textes auf Platinengruen."""
    img = QImage(300, 80, QImage.Format_RGB32); img.fill(QColor("#2d6a4f")); p = QPainter(img)
    c = dict(m.components[-5], x=7, y=2, off=[0, 0]); L.paint_label(p, c, plain=plain); p.end()
    return {img.pixelColor(x, y).name() for x in range(300) for y in range(80)}
imgs = []
for fill in (True, False):
    if w.label_fill_act.isChecked() != fill: w.label_fill_act.trigger()
    for k in L.LABEL_COLORS:
        w.label_color_acts[k].trigger(); app.processEvents()
        t, b, light = L.LABEL_COLORS[k]; s = pixels(False); q = pixels(True)
        ok(f"{k} Flaeche={fill}", {t, b} <= s and L.label_colors(True)[0] in q and "#ffffff" in q and not (light and t != "#ffffff" and t in q))
        f = f"{OUT}/{int(fill)}_{k}.png"; v.export_png(f, 1.0); imgs.append(f)
ok("Projekt unveraendert", m.board_state() == st0)
v.set_mirror(True); v.export_png(f"{OUT}/loet.png", 1.0); imgs.append(f"{OUT}/loet.png"); v.set_mirror(False)
pr = w._make_printer(); pr.setOutputFormat(QPrinter.PdfFormat); pr.setOutputFileName(f"{OUT}/druck.pdf")
w.paint_print(pr, {"top": True, "bottom": True, "lists": False, "plain": True, "scale": "1:1", "titleblock": True})
a = [QImage(f) for f in imgs]; W, H = a[0].width(), a[0].height()
sheet = QImage(W * 4, H * 3, QImage.Format_RGB32); sheet.fill(QColor("white")); p = QPainter(sheet)
for i, im in enumerate(a): p.drawImage(i % 4 * W, i // 4 * H, im)
p.end(); sheet.save(f"{OUT}/sheet.png")
L.LABEL_STYLE.update(fill=True, color="Rot"); w.switch_language("en"); w2 = app._main_window
ok("Einstellung bleibt, Englisch", L.LABEL_STYLE == {"fill": False, "color": "Gelb"} and not w2.label_fill_act.isChecked() and w2.label_color_acts["Gelb"].isChecked()
   and w2.label_color_acts["Dunkelblau"].text() == "Dark blue" and w2.label_fill_act.text() == "Background behind the text")
L.QSettings(*L.SETTINGS).setValue("lang", "de"); sys.stdout.flush(); os._exit(0)
