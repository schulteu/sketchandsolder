"""SMA-Stecker (stehend/liegend): Lochbild, Suche, Setzen, Drehen, Speichern, Massepins, Ansichten, Druck. Aufruf: python3 t207.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, faulthandler
faulthandler.dump_traceback_later(60, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt207"); shutil.rmtree("/tmp/cfgt207", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
from PySide6.QtPrintSupport import QPrinter
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t207"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n, flush=True)
app = QApplication([]); w = L.MainWindow(); w.resize(1300, 900); w.show(); m, v = w.model, w.view
ok("Bibliothek fehlerfrei", not L.LIB_ERRORS); rf = [e for e in L.LIB if L.category_of(e[2]) == "RF connectors"]; by = {e[0]: e for e in rf}
ok("Sieben Teile, vier Buchsen weiter da", {"SMA-Buchse stehend", "SMA-Buchse liegend", "BNC-Buchse stehend", "BNC-Buchse liegend", "SMA-Stecker stehend", "SMA-Stecker liegend", "SMA-Buchse Platinenkante"} == set(by))
hit = lambda q: {e[0] for i, e in enumerate(L.LIB) if L.search_match(L.search_terms(q), L.search_index(i))}
ok("Suche SMA-Stecker", hit("SMA-Stecker") >= {"SMA-Stecker stehend", "SMA-Stecker liegend"}); ok("Suche SMA plug", hit("SMA plug") == {"SMA-Stecker stehend", "SMA-Stecker liegend"})
m.reset(30, 20, 78.7, 53.3)
for n, x, y, rot in (("SMA-Buchse stehend", 3, 4, 0), ("SMA-Stecker stehend", 9, 4, 0), ("SMA-Buchse liegend", 3, 17, 0), ("SMA-Stecker liegend", 9, 17, 0), ("SMA-Stecker liegend", 27, 8, 270), ("SMA-Stecker stehend", 16, 4, 90)):
    c = v.make_comp(by[n], x, y, rot); m.next_id += 1; m.components.append(c)
    p = L.comp_pins(c); ok(f"{n} {rot}°: Lochbild 5,08 mm", (p[0][0], p[0][1]) == (x, y) and {(a - x, b - y) for a, b, *_ in p[1:]} == {(-1, -1), (1, -1), (1, 1), (-1, 1)} and m.pins_inside(c))
v.commit(); v.fit(); app.processEvents()
s = next(c for c in m.components if c["name"] == "SMA-Stecker stehend"); ok("Pinnamen", list(L.comp_pin_names(s)) == ["S", "M1", "M2", "M3", "M4"]); ok("Allgemeine Bauform", L.DEFS[s["type"]].get("generic") is True)
f = OUT + "/t.lrp"; open(f, "w", encoding="utf-8").write(m.dump()); st = m.board_state(); ok("Speichern/Laden", w.load_project(f, quiet=True) is not False and w.model.board_state() == st)
v.select(None); v.fit(); v.export_png(OUT + "/oben.png"); v.set_mirror(True); v.fit(); v.export_png(OUT + "/loet.png"); v.set_mirror(False)
for plain in (1, 0):
    pr = w._make_printer(); pr.setOutputFormat(QPrinter.PdfFormat); pr.setOutputFileName(f"{OUT}/druck_{plain}.pdf")
    w.paint_print(pr, {"top": True, "bottom": True, "lists": True, "plain": bool(plain), "scale": "1:1", "titleblock": True})
L.set_lang("en"); w.fill_lib(); ok("Englisch", L.T("SMA-Stecker liegend") == "SMA plug right angle" or L.NAME_EN.get("SMA-Stecker liegend") == "SMA plug right angle"); os._exit(0)
