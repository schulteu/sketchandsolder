"""Programmsymbol auf Listenseiten und gedruckter Stückliste: auf jedem Blatt, ohne Überlappung mit dem Text.
Aufruf: python3 t270.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, faulthandler
faulthandler.dump_traceback_later(60, exit=True)
os.environ["QT_QPA_PLATFORM"] = "offscreen"; sys.path.insert(0, sys.argv[1])
os.environ["XDG_CONFIG_HOME"] = "/tmp/cfg270"; shutil.rmtree("/tmp/cfg270", ignore_errors=True)
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
from PySide6.QtPrintSupport import QPrinter
import pymupdf
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t270"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n)
app = QApplication([]); w = L.MainWindow(); w.show(); m = w.model
w.load_project(os.path.join(sys.argv[1], "examples/power_supply_5v.lrp")); m = w.model
def save(name, paint, pr):
    pr.setOutputFormat(QPrinter.PdfFormat); pr.setOutputFileName(f"{OUT}/{name}.pdf"); paint(pr)
    d = pymupdf.open(f"{OUT}/{name}.pdf")
    for i, pg in enumerate(d):
        pg.get_pixmap(dpi=90).save(f"{OUT}/{name}_{i + 1}.png")
    return d
def corner(pg, name="SketchAndSolder"):
    """Rechteck des Programmnamens rechts oben oder None."""
    q = [r for r in pg.search_for(name) if r.x1 > pg.rect.width - 40 and r.y1 < 60]
    return q[0] if len(q) == 1 else None
def clear(pg):
    """Kein anderer Text reicht in das Feld des Symbols."""
    c = corner(pg); box = pymupdf.Rect(c.x0, 0, pg.rect.width, c.y1)
    return all("SketchAndSolder" == t[4] or not pymupdf.Rect(t[:4]).intersects(box) for t in pg.get_text("words"))
opt = dict(L.MainWindow.print_opts, top=False, bottom=False)
extra = [dict(c, id=1000 + i, ref=f"R{100 + i}") for i in range(90) for c in m.components if c["ref"] == "R1"]
m.components.extend(extra); m.meta["name"] = "Sehr langer Projektname " * 8
for win, tag in ((w, "de"), (None, "en")):
    if win is None:
        comps, meta = m.components, m.meta; w.switch_language("en"); win = app._main_window; win.model.components, win.model.meta = comps, meta
    win.path = "/tmp/" + "langer_name_" * 14 + ".lrp"
    for plain in (True, False):
        d = save(f"listen_{tag}_{int(plain)}", lambda pr: win.paint_print(pr, dict(opt, plain=plain)), win._make_printer(opt))
        ok(f"Listen {tag} plain={plain}: {len(d)} Blaetter", len(d) > 1 and all(corner(pg) and clear(pg) for pg in d))
    for mode, land in (("grouped", False), ("single", True)):
        pr = QPrinter(QPrinter.HighResolution); pr.setPageSize(L.QPageSize(L.QPageSize.A4))
        pr.setPageOrientation(L.QPageLayout.Landscape if land else L.QPageLayout.Portrait)
        d = save(f"stueckliste_{tag}_{mode}", lambda q: win.paint_bom(q, mode), pr)
        ok(f"Stueckliste {tag} {mode}: {len(d)} Blaetter", (mode == "grouped" or len(d) > 1) and all(corner(pg) and clear(pg) for pg in d))
d = save("ohne_schriftfeld", lambda pr: win.paint_print(pr, dict(opt, titleblock=False)), win._make_printer(opt))
ok("Ohne Schriftfeld kein Symbol", all(corner(pg) is None for pg in d))
q, L.QSvgRenderer = L.QSvgRenderer, None
d = save("ohne_svg", lambda pr: win.paint_print(pr, opt), win._make_printer(opt)); L.QSvgRenderer = q
ok("Ohne QtSvg druckt es weiter", len(d) > 1 and corner(d[0]) is None)
L.QSettings(*L.SETTINGS).setValue("lang", "de"); sys.stdout.flush(); os._exit(0)
