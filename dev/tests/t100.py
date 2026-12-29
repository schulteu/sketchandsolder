"""Bauteilnamen auf der Lötseite: nur der Name, nicht gespiegelt, voll deckend; Bildschirm, Streifenraster und Druck.
Aufruf: python3 t100.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, faulthandler
faulthandler.dump_traceback_later(60, exit=True)
os.environ["QT_QPA_PLATFORM"] = "offscreen"; sys.path.insert(0, sys.argv[1])
os.environ["XDG_CONFIG_HOME"] = "/tmp/cfg100"; shutil.rmtree("/tmp/cfg100", ignore_errors=True)
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QGraphicsSimpleTextItem as TI
from PySide6.QtPrintSupport import QPrinter
import pymupdf
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t100"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n)
app = QApplication([]); w = L.MainWindow(); w.show(); v = w.view
w.load_project(os.path.join(sys.argv[1], "examples/power_supply_5v.lrp")); m = w.model; st = m.board_state()
refs = sorted(c["ref"] for c in m.components if not L.is_conn(c) and not L.is_label(c) and c["ref"])
def names():
    its = [t for t in v.static if isinstance(t, TI) and any(t.text() == r or t.text().startswith(r + " ") for r in refs)]
    return its
top = names(); tpos = {t.text().split()[0]: t.sceneBoundingRect() for t in top}
vals = {c["value"] for c in m.components if c["ref"] in refs and c["value"]}      # seit 24.12.: Wert als eigene Zeile darunter (t108)
ok("Bestueckungsseite: Name und Wert als eigene Zeilen", sorted(t.text() for t in top) == refs and vals <= {t.text() for t in v.static if isinstance(t, TI)})
v.export_png(f"{OUT}/top.png", 2.0)
v.set_mirror(True); bot = [t for t in names() if t.pen().style() == L.Qt.NoPen]
ok("Loetseite: jeder Name einmal, ohne Wert", sorted(t.text() for t in bot) == refs)
ok("Loetseite: zurueckgespiegelt, deckend", all(t.sceneTransform().m11() < 0 and t.opacity() == 1 for t in bot))
ok("Loetseite: direkt am Bauteil, hoechstens eine Zeile tiefer als oben", all(-0.1 < t.sceneBoundingRect().bottom() - tpos[t.text()].bottom() < 13 for t in bot))
v.export_png(f"{OUT}/loet.png", 2.0)
kind = m.kind; m.kind = "strip"; v.refresh(); v.export_png(f"{OUT}/loet_streifen.png", 2.0); m.kind = kind; v.refresh()
v.set_mirror(False); ok("Zurueck: wie vorher", sorted(t.text() for t in names()) == sorted(t.text() for t in top))
for plain in (True, False):
    o = dict(w.print_opts, lists=False, plain=plain, scale="fit"); pr = w._make_printer(o); pr.setOutputFormat(QPrinter.PdfFormat)
    f = f"{OUT}/druck_{int(plain)}"; pr.setOutputFileName(f + ".pdf"); w.paint_print(pr, o)
    d = pymupdf.open(f + ".pdf"); t = d[0].get_text(); d[0].get_pixmap(dpi=110).save(f + ".png")
    ok(f"Druck plain={plain}", len(d) == 1 and all(t.count(r) >= 2 for r in refs))
ok("Projekt unveraendert", m.board_state() == st)
sys.stdout.flush(); os._exit(0)
