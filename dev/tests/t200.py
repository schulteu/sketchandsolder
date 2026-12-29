"""Drehgeber Alps EC12 (Kategorie, Pins, Kennwerte, Haltelaschen). Aufruf: python3 t200.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, faulthandler
faulthandler.dump_traceback_later(60, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt200"); shutil.rmtree("/tmp/cfgt200", ignore_errors=True); sys.path.insert(0, sys.argv[1])
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t200"; os.makedirs(OUT, exist_ok=True)
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a))
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QLabel
from PySide6.QtGui import QImage, QPainter
from PySide6.QtCore import Qt, QRectF
app = QApplication([]); w = L.MainWindow(); w.resize(1500, 1000); w.show(); m, v = w.model, w.view
CAT = "Rotary encoders"; E = [e for e in L.LIB if L.category_of(e[2]) == CAT]
ok("Bibliothek ohne Fehler, 4 Bauteile", not L.LIB_ERRORS and [e[2] for e in E] == ["encoder_ec12e_shaft", "encoder_ec12e_bushing", "encoder_ec12e_hollow", "encoder_ec12d"], [e[2] for e in E])
ok("Kategorie", L.cat_label(CAT) == "Drehgeber" and L.cat_key("drehgeber") == CAT and L.cat_folder(CAT) == "rotary_encoders")
for q in ("ec12", "encoder", "drehimpulsgeber", "drehgeber"):
    w.lib_filter.setText(q); app.processEvents(); ok("Suche " + q, "Drehgeber (4)" in [w.lib.topLevelItem(i).text(0) for i in range(w.lib.topLevelItemCount())])
w.lib_filter.setText(""); m.reset(39, 27, 100, 70); cs = []
for i, e in enumerate(E):
    c = v.make_comp(e, 4 + (i % 2) * 9, 5 + (i // 2) * 9 - i // 3, 0, value=L.type_value(e[2])); m.next_id += 1; m.components.append(c); cs.append(c)
m.commit(); v.refresh(); a, d = cs[0], cs[3]
ok("Werte", [c["value"] for c in cs] == ["EC12E"] * 3 + ["EC12D"]); ok("Namen", [c["ref"] for c in cs] == ["ENC1", "ENC2", "ENC3", "ENC4"], [c["ref"] for c in cs])
pos = lambda c: {n: (x - c["x"], y - c["y"]) for (x, y), n in zip(L.comp_pins(c), L.comp_pin_names(c))}
ok("EC12E Pins", pos(a) == {"A": (0, 0), "C": (1, 0), "B": (2, 0), "H1": (-1, -3), "H2": (3, -3)}, pos(a))
true = {"A": (-5.55, -4.15), "B": (5.55, -4.15), "C": (-5.55, 4.15), "D": (5.95, 3.45), "E": (0, -6.85)}; p = pos(d)
dev = {n: (((p[n][0] - 2) * 2.54 - x) ** 2 + ((p[n][1] - 1.5) * 2.54 - y) ** 2) ** .5 for n, (x, y) in true.items()}; ok("EC12D höchstens 1 mm daneben", .45 < min(dev.values()) and max(dev.values()) < .95, dev); print("     ", {k: round(x, 2) for k, x in dev.items()})
b = L.comp_bbox(a); ok("Breite EC12E", 12.4 <= (b[2] - b[0]) * 2.54 <= 14.1, b)
ok("Haltelaschen nicht offen", [[n for k, n in enumerate(L.comp_pin_names(c)) if L.pin_counts(c, k)] for c in (a, d)] == [["A", "C", "B"], ["A", "B", "C", "D", "E"]])
fits = lambda t: t.height() >= t.heightForWidth(t.width())
for c in (a, d):
    v.sels = [("c", c["id"])]; w.update_props(); [app.processEvents() for _ in range(5)]; t, s = w.findChild(QLabel, "pinout_table"), w.findChild(QLabel, "specs_table")
    ok("Belegung und Kennwerte " + c["value"], t and s and "Pull-up" in t.text() and "Rastmoment" in s.text() and fits(t) and fits(s)); w.grab().save(f"{OUT}/fenster_{c['value']}.png")
def shot(name, mirror, plain):
    v.sels = []; v.mirror = mirror; v.scene_.plain = plain; v.refresh(); app.processEvents(); im = QImage(1000, 800, QImage.Format_RGB32); im.fill(Qt.white); q = QPainter(im); q.setRenderHint(QPainter.Antialiasing); v.scene_.render(q, QRectF(im.rect()), QRectF(1 * L.G, 0, 20 * L.G, 17 * L.G)); q.end(); im.save(f"{OUT}/{name}.png")
shot("oben", False, False); shot("tinte", False, True); shot("loet", True, False); v.mirror = v.scene_.plain = False
s = m.dump(); m.load_str(s); ok("Speichern und Laden", m.dump() == s)
L.set_lang("en"); L.init_library(); w2 = L.MainWindow(); ok("Englisch", "Rotary encoders (4)" in [w2.lib.topLevelItem(i).text(0) for i in range(w2.lib.topLevelItemCount())] and "Detent" in str(L.specs_of("encoder_ec12d")) and "detents" in L.orders_of("encoder_ec12e_shaft")[0][1])
ok("Keine Ausnahmen", not errs, errs); print("fertig", flush=True); os._exit(0)
