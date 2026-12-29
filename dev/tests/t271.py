"""Lange Zeilen auf den Listenseiten: Umbruch statt Abschneiden, nichts geht verloren, Blattzahl stimmt.
Aufruf: python3 t271.py <Testkopie> new [Ausgabeordner]"""
import sys, os, re, shutil, faulthandler
faulthandler.dump_traceback_later(60, exit=True)
os.environ["QT_QPA_PLATFORM"] = "offscreen"; sys.path.insert(0, sys.argv[1])
os.environ["XDG_CONFIG_HOME"] = "/tmp/cfg271"; shutil.rmtree("/tmp/cfg271", ignore_errors=True)
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
from PySide6.QtPrintSupport import QPrinter
import pymupdf
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t271"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n)
wr = lambda t, n=40: L.wrap_list_line(t, n, len); flat = lambda x: re.sub(r"\s+", "", "".join(x))
ok("Kurze Zeile bleibt", wr("R1   Widerstand") == ["R1   Widerstand"] and wr("") == [""] and wr("x" * 40) == ["x" * 40])
ok("Trennlinie gekuerzt", wr("-" * 78) == ["-" * 40])
a = wr("Projekt:        " + "Wort " * 30); ok("Einrueckung unter die zweite Spalte", all(x.startswith(" " * 16 + "Wort") for x in a[1:]))
cases = ["Wort " * 40, "x" * 200, "Projekt:   " + "y" * 150, "   eingerueckt " + "abc def " * 20, "a" * 39 + " b" * 40, " " * 60 + "spaet " * 9,
         "R1    Widerstand 0207 liegend 330   Pin 1: Sp 22 / Z  7   Pin 2: Sp 22 / Z 11   Drehung 90", "a\tb " * 30, "x" * 40 + "   ", "ab  " * 40]
good = True
for t in cases:
    for n in (12, 40, 41):
        x = wr(t, n)
        if not (flat(x) == flat([t]) and all(len(y) <= n for y in x) and all(y.strip() for y in x)): good = False; print("Fall", repr(t[:20]), n, x)
ok("Kein Zeichen verloren, nichts zu breit", good)
ok("Spalten bleiben ganz", wr(cases[6], 60)[1].strip().startswith("Pin 2:"))
app = QApplication([]); w = L.MainWindow(); w.show()
w.load_project(os.path.join(sys.argv[1], "examples/power_supply_5v.lrp")); m = w.model
desc = " ".join(f"Wort{i}" for i in range(400)) + "\n\nZweiter Absatz: " + "OhneLeerzeichen" * 20 + "ENDE"
m.meta["name"] = "Langer Projektname " * 9 + "NAMENSENDE"; m.meta["description"] = desc
for land in (False, True):
    pr = QPrinter(QPrinter.HighResolution); pr.setPageSize(L.QPageSize(L.QPageSize.A4)); pr.setOutputFormat(QPrinter.PdfFormat)
    pr.setPageOrientation(L.QPageLayout.Landscape if land else L.QPageLayout.Portrait); f = f"{OUT}/listen_{int(land)}"; pr.setOutputFileName(f + ".pdf")
    w.paint_print(pr, dict(L.MainWindow.print_opts, top=False, bottom=False)); d = pymupdf.open(f + ".pdf")
    words = [t for pg in d for t in pg.get_text("words")]; allt = flat([pg.get_text() for pg in d])
    ok(f"quer={land}: alles im Blatt", all(t[2] <= d[0].rect.width - 5 for t in words))
    ok(f"quer={land}: vollstaendig", all(f"Wort{i}" in allt for i in range(400)) and "ENDE" in allt and "NAMENSENDE" in allt)
    ok(f"quer={land}: Blattzahl", f"{len(d)}/{len(d)}" in flat([d[-1].get_text()]))
    d[0].get_pixmap(dpi=90).save(f + ".png")
sys.stdout.flush(); os._exit(0)
