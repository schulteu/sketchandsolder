"""Kategorie Displays und OLED-Modul 1,3 Zoll. Aufruf: python3 t220.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, json, faulthandler
faulthandler.dump_traceback_later(60, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt220"); shutil.rmtree("/tmp/cfgt220", ignore_errors=True); sys.path.insert(0, sys.argv[1])
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t220"; os.makedirs(OUT, exist_ok=True)
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a))
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QLabel
from PySide6.QtGui import QImage, QPainter
from PySide6.QtCore import Qt, QRectF
app = QApplication([]); w = L.MainWindow(); w.resize(1500, 950); w.show(); m, v = w.model, w.view
E = [e for e in L.LIB if L.category_of(e[2]) == "Displays"]
ok("Bibliothek ohne Fehler, 1 Bauteil", not L.LIB_ERRORS and [e[2] for e in E] == ["display_oled_13_i2c"], (L.LIB_ERRORS, E))
ok("Kategorie", L.cat_key("Display") == "Displays" and L.cat_folder("Displays") == "displays")
tops = lambda win: [win.lib.topLevelItem(i).text(0) for i in range(win.lib.topLevelItemCount())]
ok("Liste", "Displays (1)" in tops(w), tops(w))
for q in ("oled", "sh1106", "anzeige", "128 x 64", "128X64", "i2c"):
    w.lib_filter.setText(q); app.processEvents(); ok("Suche " + q, "Displays (1)" in tops(w), tops(w))
w.lib_filter.setText("")
def put(x, y, rot=0): c = v.make_comp(E[0], x, y, rot); m.next_id += 1; m.components.append(c); return c
m.reset(39, 27, 100, 70); c = put(8, 4); v.sels = [("c", c["id"])]; w.update_props(); app.processEvents()
ok("Pins", L.comp_pins(c) == [(8 + i, 4) for i in range(4)] and L.comp_pin_names(c) == ["VCC", "GND", "SCK", "SDA"], L.comp_pin_names(c))
b = L.comp_bbox(c); ok("Größe 36 × 34 mm", abs((b[2] - b[0]) * 2.54 - 36) < .01 and abs((b[3] - b[1]) * 2.54 - 34) < .01, b)
ok("Wert und Name", L.type_value(c["type"]) == "OLED 1.3″ 128×64" and str(c.get("ref", c.get("name", ""))).startswith("DS"), c)
lab = " ".join(x.text() for x in w.param_w.findChildren(QLabel)); ok("Hinweis auf vertauschte Pins, Belegung, Kennwerte", "vertauscht" in lab and "SDA" in lab and "2,8" in lab, lab)
v.fit(); v.refresh(); app.processEvents(); w.grab().save(OUT + "/fenster.png")
put(28, 18, 1); m.commit()
def shot(name, mirror, plain):
    v.sels = []; v.mirror = mirror; v.scene_.plain = plain; v.refresh(); app.processEvents(); im = QImage(1170, 840, QImage.Format_RGB32); im.fill(Qt.white); p = QPainter(im); p.setRenderHint(QPainter.Antialiasing); v.scene_.render(p, QRectF(im.rect()), QRectF(0, 0, 39 * L.G, 28 * L.G)); p.end(); im.save(f"{OUT}/{name}.png")
shot("oben", False, False); shot("tinte", False, True); shot("loet", True, False); v.mirror = v.scene_.plain = False
s = m.dump(); m.load_str(s); ok("Speichern und Laden", m.dump() == s)
L.set_lang("en"); L.init_library(); w2 = L.MainWindow(); ok("Englisch", "Displays (1)" in tops(w2) and L.NAME_EN.get(E[0][0], "").startswith("OLED 1.3"), tops(w2))
ok("Keine Ausnahmen", not errs, errs); print("fertig", flush=True); os._exit(0)
