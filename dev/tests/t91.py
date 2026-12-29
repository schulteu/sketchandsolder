"""Sicherungshalter: Kategorie DE/EN, Setzen, Drehen, Speichern/Laden, Datenblatt, Stückliste, Druck, Lötseite.
Aufruf: python3 t91.py <Testkopie> new [Ausgabeordner]"""
import sys, os, faulthandler
faulthandler.dump_traceback_later(60, exit=True)          # hängender Dialog bricht den Test ab
os.environ["QT_QPA_PLATFORM"] = "offscreen"; sys.path.insert(0, sys.argv[1])
os.environ["XDG_CONFIG_HOME"] = "/tmp/cfg91"
import shutil; shutil.rmtree("/tmp/cfg91", ignore_errors=True)
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
from PySide6.QtPrintSupport import QPrinter
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t91"; os.makedirs(OUT, exist_ok=True)
app = QApplication([]); w = L.MainWindow(); w.resize(1300, 850); w.show(); v, m = w.view, w.model
def ok(name, cond): print(("ok   " if cond else "FAIL ") + name)
def tree(win): return {win.lib.topLevelItem(i).text(0).split(" (")[0]: [win.lib.topLevelItem(i).child(j).text(0) for j in range(win.lib.topLevelItem(i).childCount())] for i in range(win.lib.topLevelItemCount())}
ok("keine Bibliotheksfehler", not L.LIB_ERRORS)
idx = [i for i, e in enumerate(L.LIB) if L.category_of(e[2]) == "Fuse holders"]
ok("2 Halter in der Liste", [L.LIB[i][2] for i in idx] == ["eska_503_400", "eska_506_000"] and len(tree(w).get("Sicherungshalter", [])) == 2)
ok("definiert, Kennwerte statt Datenblatt", all(not L.is_generic(L.LIB[i][2]) and L.has_specs(L.LIB[i][2]) and i not in L.LIB_DS for i in idx))
ok("Aliase, Praefix F", L.cat_key("Sicherungen") == L.cat_key("fuses") == "Fuse holders" and L.cat_folder("Fuse holders") == "fuse_holders")
m.reset(L.holes_for(70), L.holes_for(50), 70, 50); v.commit(); app.processEvents()
w.place_parts([(L.LIB[idx[0]], "T 1 A", None), (L.LIB[idx[1]], "T 630 mA", None)])
a, b = m.components
for c, y in ((a, 5), (b, 12)): c["x"], c["y"] = 4, y
v.commit()
ok("F1/F2, 9 Loecher Abstand", [a["ref"], b["ref"]] == ["F1", "F2"] and all(L.comp_pins(c)[1][0] - L.comp_pins(c)[0][0] == 9 for c in (a, b)))
for c, wh in ((a, (22, 9)), (b, (24.4, 9.4))):
    x0, y0, x1, y1 = L.comp_bbox(c); print("     Umriss mm", round((x1-x0)*2.54, 1), round((y1-y0)*2.54, 1), "Datenblatt", wh)
w.path = f"{OUT}/fuse.lrp"; L.MainWindow.ask_change_note = lambda s: True; st = m.board_state(); w.save_file()
ok("Speichern/Laden gleich", w.load_project(w.path, True) in (True, None) and w.model.board_state() == st); m = w.model
ok("Stueckliste", any("503.400" in x for x in w.list_lines()) and any("506.000" in x for x in w.list_lines()))
v.select(None); v.fit(); app.processEvents(); v.refresh(); w.grab().save(f"{OUT}/oben.png"); v.viewport().grab().save(f"{OUT}/platine_oben.png")
v.set_mirror(True); v.fit(); app.processEvents(); v.viewport().grab().save(f"{OUT}/platine_loet.png"); v.set_mirror(False)
for plain in (1, 0):
    pr = w._make_printer(); pr.setOutputFormat(QPrinter.PdfFormat); pr.setOutputFileName(f"{OUT}/druck_{plain}.pdf")
    w.paint_print(pr, {"top": True, "bottom": True, "lists": True, "plain": bool(plain), "scale": "1:1", "titleblock": True})
v.select(("c", m.components[0]["id"])); v.rotate(2); q = L.comp_pins(m.components[0]); ok("Drehen", abs(q[1][1] - q[0][1]) == 9)
w.switch_language("en"); w2 = app._main_window; ok("Englisch", len(tree(w2).get("Fuse holders", [])) == 2)
L.QSettings(*L.SETTINGS).setValue("lang", "de"); sys.stdout.flush(); os._exit(0)
