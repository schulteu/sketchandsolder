"""TDA1519C (SIL9P), TDA2002 und Kennwerte der Dioden, Z-Dioden je Wert. Aufruf: python3 t204.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, faulthandler
faulthandler.dump_traceback_later(90, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt204"); shutil.rmtree("/tmp/cfgt204", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QImage, QPainter
from PySide6.QtWidgets import QApplication, QLabel
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t204"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n, flush=True)
app = QApplication([]); w = L.MainWindow(); w.resize(1400, 1150); w.show(); m, v = w.model, w.view; m.reset(40, 22, 104, 58)
def put(tid, x, y):
    c = v.make_comp(next(e for e in L.LIB if e[2] == tid), x, y, 0, value=L.type_value(tid)); m.next_id += 1; m.components.append(c); m.commit(); v.refresh(); return c
def pump(n=8):
    for _ in range(n): app.processEvents()
def table(c, win=None):
    win = win or w; win.view.sels = [("c", c["id"])]; win.update_props(); pump(); return win.param_w.findChild(QLabel, "specs_table")
a, b, c = put("audio_tda1519c_sil9p", 3, 8), put("audio_tda2002_v", 16, 9), put("audio_tda2002_h", 24, 14)
ok("Werte", [x["value"] for x in (a, b, c)] == ["TDA1519C", "TDA2002", "TDA2002"])
p = L.comp_pins(a); ok("SIL9P: neun Pins in einer Reihe im Raster", len(p) == 9 and [(x - p[0][0], y - p[0][1]) for x, y in p] == [(i, 0) for i in range(9)])
ok("SIL9P: Pinnamen", L.comp_pin_names(a) == ["NINV", "GND1", "RR", "OUT1", "GND2", "OUT2", "VP", "M/SS", "INV"])
s = table(a); t = w.param_w.findChild(QLabel, "pinout_table"); ok("TDA1519C: Belegung und Kennwerte", "Versorgungsspannung" in t.text() and "Brücke" in s.text() and "NXP" in s.text() and s.height() >= s.heightForWidth(s.width())); w.grab().save(OUT + "/tda1519c.png")
s = table(b); ok("TDA2002: Kennwerte", "39,5" in s.text() and "Fairchild" in s.text()); w.grab().save(OUT + "/tda2002.png")
for text, want in {"5V1": 5.1, "BZX55C5V1": 5.1, "BZX55 5,1 V": 5.1, "5.1V": 5.1, "12V": 12, "BZX85C12": 12, "BZX55": None, "": None, "BZX55 / 3V0": 3}.items(): ok(f"Spannung aus {text!r}", L.volts_in(text) == want)
def num(x): return float(x.replace("−", "-").replace(",", "."))
dio = [e[2] for e in L.LIB if e[2].startswith("diode_") and L.DEFS[e[2]].get("specs")]; ok("19 Dioden mit Kennwerten", len(dio) == 19)
bad = []
for tid in dio:
    for val in L.DEFS[tid].get("specs_by_value") or [""]:
        note, rows = L.specs_of(tid, val); names = [r[0] for r in rows]
        if len(set(names)) != len(names) or "Quelle: " not in note: bad.append((tid, val, "doppelt/Quelle"))
        for r in rows:
            z = [num(x) for x in r[1:4] if x]
            if not z or z != sorted(z): bad.append((tid, val, r))
        if val and not (rows[0][0].startswith("Z-Spannung") and num(rows[0][2]) == L.volts_in(val) and 0.92 <= num(rows[0][1]) / num(rows[0][2]) and num(rows[0][3]) / num(rows[0][2]) <= 1.09): bad.append((tid, val, rows[0]))
ok(f"Werte stimmig {bad}", not bad)
z = put("diode_bzx55_liegend", 4, 18); s = table(z); ok("BZX55 ohne Spannung: Hinweis", "Trage die Z-Spannung" in s.text() and "Z-Spannung in" not in s.text())
w.val_edit.setText("5V1"); w.apply_props(); pump(20); s = w.param_w.findChild(QLabel, "specs_table"); ok("Wert 5V1 eintippen: Kennwerte erscheinen", "Z-Spannung in V (5 mA)" in s.text() and "5,4" in s.text() and "Trage" not in s.text()); w.grab().save(OUT + "/bzx55.png")
z["value"] = "5V0"; ok("Unbekannte Spannung", "steht nicht im Datenblatt" in L.specs_of(z["type"], "5V0")[0]); z["value"] = "5V1"
for tid, x in (("diode_1n400x_liegend", 12), ("diode_1n5817_19_liegend", 20), ("diode_1n4148_liegend", 28)):
    s = table(put(tid, x, 18)); ok(tid, s and s.isVisible() and s.height() >= s.heightForWidth(s.width())); w.grab().save(f"{OUT}/{tid}.png")
import time
for q in m.components:                      # je ein neues Fenster: gerade beim ersten Auswählen war die Spalte max. abgeschnitten
    wn = L.MainWindow(m); wn.resize(1400, 1000); wn.show(); table(q, wn)
    for _ in range(10): pump(2); time.sleep(.01)
    ok(f"Tabelle nicht abgeschnitten: {q['type']}", wn.prop_area.widget().width() <= wn.prop_area.viewport().width()); wn.hide()
w.model = m; v = w.view
f = OUT + "/t.lrp"; open(f, "w", encoding="utf-8").write(m.dump()); ok("Speichern/Laden", w.load_project(f, quiet=True) is not False and len(w.model.components) == 7); m, v = w.model, w.view
def shot(name, mirror, plain):
    v.sels = []; v.mirror = mirror; v.scene_.plain = plain; v.refresh(); pump(); im = QImage(1500, 825, QImage.Format_RGB32); im.fill(Qt.white); q = QPainter(im); q.setRenderHint(QPainter.Antialiasing)
    v.scene_.render(q, QRectF(im.rect()), QRectF(0, 0, 40 * L.G, 22 * L.G)); q.end(); im.save(f"{OUT}/{name}.png")
shot("oben", False, False); shot("loet", True, False); shot("tinte", False, True)
L.set_lang("en"); w2 = L.MainWindow(m); w2.resize(1400, 1150); w2.show(); s = table(m.components[0], w2); ok("Englisch", "bridge" in s.text() and "Output power per channel" in s.text() and "Brücke" not in s.text())
s = table(m.components[3], w2); ok("Englisch Z-Diode", "Zener voltage in V (5 mA)" in s.text() and "4.8" in s.text() and "calculated" in s.text()); os._exit(0)
