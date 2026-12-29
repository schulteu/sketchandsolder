"""Wert pro Bauteil auf der Platine ausblenden. Aufruf: python3 t131.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, json, csv, faulthandler
faulthandler.dump_traceback_later(60, exit=True)
os.environ["QT_QPA_PLATFORM"] = "offscreen"; sys.path.insert(0, sys.argv[1])
os.environ["XDG_CONFIG_HOME"] = "/tmp/cfgt131"; shutil.rmtree("/tmp/cfgt131", ignore_errors=True)
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QCheckBox, QGraphicsSimpleTextItem
from PySide6.QtPrintSupport import QPrinter
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t131"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n)
app = QApplication([]); w = L.MainWindow(); w.resize(1300, 850); w.show(); m = w.model; v = w.view
idx = lambda t: next(i for i, e in enumerate(L.LIB) if e[2] == t)
def put(t, x, y, val="", rot=0):
    c = v.make_comp(L.LIB[idx(t)], x, y, rot, value=val or L.type_value(t)); m.next_id += 1; m.components.append(c); return c["id"]
def texts(): return [i.text() for i in v.static if isinstance(i, QGraphicsSimpleTextItem)]
def sel(*ids): v.sels = [("c", i) for i in ids]; v.refresh(); v.selectionChanged.emit(); app.processEvents()
box = lambda: next((b for b in w.param_w.findChildren(QCheckBox) if b.text() == L.T("Wert auf der Platine") and b.isVisible()), None)
act = lambda: {x.text().split("\t")[0]: x for x in v.context_menu().actions()}[L.T("Wert auf der Platine")]
R = next(e[2] for e in L.LIB if L.has_rings(e[2]))
m.reset(L.holes_for(100), L.holes_for(70), 100, 70); a, b, r = put("diode_1n4148_liegend", 5, 8), put("cap", 15, 8, "100 nF"), put(R, 22, 8, "4k7"); p = v.make_comp(next(e for e in L.LIB if e[2] == L.CONN_ID), 30, 15, 0, value="GND"); m.next_id += 1; m.components.append(p); m.commit(); v.refresh(); v.fit(); s0 = m.dump()
ok("Standard: Wert sichtbar", "1N4148" in texts() and "hide_value" not in s0)
sel(a); n = len(m.hist); box().click(); app.processEvents(); app.processEvents(); ok("Haekchen blendet aus", m.comp(a).get("hide_value") is True and "1N4148" not in texts() and "D1" in texts() and "100 nF" in texts() and len(m.hist) == n + 1)
ok("Haekchen und Wertfeld stimmen", box() is not None and not box().isChecked() and w.val_edit.text() == "1N4148" and m.comp(a)["value"] == "1N4148"); w.grab().save(f"{OUT}/fenster.png")
v.undo(); ok("Rueckgaengig", "1N4148" in texts() and m.dump() == s0); v.redo(); ok("Wiederholen", "1N4148" not in texts())
s = m.dump(); m.load_file(s); v.refresh(); ok("Speichern und Laden", m.dump() == s and "1N4148" not in texts()); m.load_file(s0); v.refresh(); ok("Alte Datei zeigt Werte", "1N4148" in texts())
rings = L.ring_text(m.comp(r)); sel(a, b, r); x = act(); ok("Menue mit Haken bei Auswahl", x.isCheckable() and x.isChecked()); x.trigger(); app.processEvents()
ok("Menue blendet mehrere aus", not {"1N4148", "100 nF", "4k7"} & set(texts()) and {"D1", "C1", "R1"} <= set(texts())); ok("Farbringe bleiben", L.ring_text(m.comp(r)) == rings)
sel(a); box().click(); app.processEvents(); app.processEvents(); sel(a, b); ok("Gemischte Auswahl: kein Haken", not act().isChecked()); act().trigger(); ok("Menue blendet wieder ein", {"1N4148", "100 nF"} <= set(texts()) and "4k7" not in texts())
sel(p["id"]); ok("Anschlusspin ohne Haekchen", box() is None and not act().isEnabled())
sel(b, r); v.show_values(False); m.comp(b)["ref"] = ""; v.sels = []; v.refresh(); ok("Ganz ohne Beschriftung", v.name_layout(m.comp(b)) is None); v.arrange_names(); sel(b, r); v.mirror_sel(False); v.sels = []; v.refresh()
k = m.comp(r); k["lbl"] = [0, 5]; v.refresh(); v.set_mirror(True); ok("Loetseite", "R1" in texts() and "4k7" not in texts()); v.set_mirror(False)
v.sels = [("c", r)]; v.copy_selected(quiet=True); v.paste((3, 20)); ok("Kopie bleibt ausgeblendet", m.comp(v.sels[0][1]).get("hide_value") is True)
v.sels = []; o = dict(L.MainWindow.print_opts, lists=True, plain=True); pr = w._make_printer(o); pr.setOutputFormat(QPrinter.PdfFormat); pr.setOutputFileName(f"{OUT}/d.pdf"); w.paint_print(pr, o)
import pymupdf as fitz
d = fitz.open(f"{OUT}/d.pdf"); ok("Druck: Platine ohne, Liste mit Wert", "4k7" not in d[0].get_text() and "R1" in d[0].get_text() and "4k7" in "".join(g.get_text() for g in list(d)[1:]))
ok("Englisch", "Wert auf der Platine" in L.EN)
sys.stdout.flush(); os._exit(0)
