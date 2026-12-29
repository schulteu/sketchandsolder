"""HF-Mischer (Kategorie, NE612/SA612A, Belegung, Kennwerte). Aufruf: python3 t351.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, faulthandler
faulthandler.dump_traceback_later(120, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt351"); shutil.rmtree("/tmp/cfgt351", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QLabel
from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QImage, QPainter
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t351"; os.makedirs(OUT, exist_ok=True)
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, "" if c else x, flush=True)
app = QApplication([]); w = L.MainWindow(); w.resize(1500, 1000); w.show(); app.processEvents(); m, v = w.model, w.view
CAT = "RF mixers"; T = "mixer_ne612_dip8"; es = [e for e in L.LIB if L.category_of(e[2]) == CAT]
ok("Kategorie und ID", T in [e[2] for e in es] and L.cat_label(CAT) == "HF-Mischer" and all(L.cat_key(x) == CAT for x in ("HF-Mischer", "rf_mixers", "Mischer")) and not L.LIB_ERRORS, L.LIB_ERRORS)
ok("Wert = Typ", L.type_value(T) == "NE612")
def hits(q): return {e[2] for i, e in enumerate(L.LIB) if L.search_match(L.search_terms(q), L.search_index(i))}
for q in ("ne612", "sa612a", "sa612an", "ne602", "mischer", "mixer", "hf-mischer"): ok(f"Suche {q}", T in hits(q))
rows = L.pinout_of(T)[1]
ok("Belegung laut Datenblatt", [(r[0], r[1]) for r in rows] == list(zip("12345678", "IN_A IN_B GND OUT_A OUT_B OSC_B OSC_E VCC".split())), rows)
ok("Bauteil-Pins gleich benannt", [p["name"] for p in L.DEFS[T]["pins"]] == [r[1] for r in rows])
sp = L.specs_of(T, "NE612")[1]
ok("Kennwerte min ≤ typ ≤ max", len(sp) == 14 and all(a <= b for r in sp for z in [[float(x.replace(",", ".")) for x in r[1:4] if x]] for a, b in zip(z, z[1:])), sp)
for val, gone in (("SA612A", "NE612"), ("SA612AN", "NE612"), ("NE612AN", "SA612A")):
    r = [x[0] for x in L.specs_of(T, val)[1]]; ok(f"Temperatur nur für {val}", len(r) == 13 and not any(gone in x for x in r), r)
ok("Kein Datenblatt", "datasheet" not in L.DEFS[T])
def put(tid, x, y):
    c = v.make_comp(next(e for e in L.LIB if e[2] == tid), x, y, 0, value=L.type_value(tid)); m.next_id += 1; m.components.append(c); m.commit(); v.refresh(); return c
m.reset(24, 12, 160, 100); v.refresh(); c = put(T, 4, 4)
ok("Pins wie IC DIP schmal", list(L.geometry(c)[0]) == list(L.geometry({"type": "ic_dip_schmal", "p": {"n": 8}})[0]))
def lab(win, name): return next((x for x in win.findChildren(QLabel, name) if x.isVisibleTo(win)), None)
def look(win, c, name):
    win.view.sels = [("c", c["id"])]; win.update_props(); app.processEvents(); app.processEvents(); p, s = lab(win, "pinout_table"), lab(win, "specs_table")
    ok(f"Eigenschaften {name}", p and s and all(x.width() >= x.minimumSizeHint().width() and x.height() >= x.heightForWidth(x.width()) for x in (p, s)))
    win.grab().save(f"{OUT}/{name}.png"); win.param_w.grab().save(f"{OUT}/props_{name}.png"); return p, s
look(w, c, "de")
f = OUT + "/t.lrp"; open(f, "w", encoding="utf-8").write(m.dump()); ok("Speichern/Laden", w.load_project(f, quiet=True) is not False and [(x["type"], x["value"]) for x in w.model.components] == [(T, "NE612")])
v = w.view; v.sels = []
for name, mirror, plain in (("oben", False, False), ("loet", True, False), ("tinte", False, True)):
    v.mirror = mirror; v.scene_.plain = plain; v.refresh(); app.processEvents(); im = QImage(720, 480, QImage.Format_RGB32); im.fill(Qt.white); q = QPainter(im); q.setRenderHint(QPainter.Antialiasing)
    v.scene_.render(q, QRectF(im.rect()), QRectF(0, 1 * L.G, 12 * L.G, 8 * L.G)); q.end(); im.save(f"{OUT}/{name}.png")
L.set_lang("en"); w2 = L.MainWindow(w.model); w2.resize(1500, 1000); w2.show(); p, s = look(w2, w.model.components[0], "en")
ok("Englisch", "Conversion gain" in s.text() and "Mixer output A" in p.text() and L.cat_label(CAT) == "RF mixers"); os._exit(0)
