"""Typ als Wert beim Setzen; Bezeichner und Wert untereinander (Bildschirm, Lötseite, Druck).
Aufruf: python3 t108.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, faulthandler
faulthandler.dump_traceback_later(60, exit=True)
os.environ["QT_QPA_PLATFORM"] = "offscreen"; sys.path.insert(0, sys.argv[1])
os.environ["XDG_CONFIG_HOME"] = "/tmp/cfg108"; shutil.rmtree("/tmp/cfg108", ignore_errors=True)
import SketchAndSolder as L
from PySide6.QtCore import QRectF, Qt, QPoint
from PySide6.QtGui import QImage, QPainter
from PySide6.QtTest import QTest
from PySide6.QtPrintSupport import QPrinter
from PySide6.QtWidgets import QApplication, QGraphicsSimpleTextItem
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t108"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n)
app = QApplication([]); w = L.MainWindow(); w.resize(1300, 850); w.show(); m = w.model; v = w.view
want = {"diode_1n4148_liegend": "1N4148", "diode_1n400x_stehend": "1N400x", "diode_1n540x_liegend": "1N540x", "diode_bat42_43_liegend": "BAT42/43",
        "diode_bzx55_liegend": "BZX55", "diode_bb112": "BB112", "bc546_7_8_npn": "BC546/7/8", "bd135_137_139_npn_stehend": "BD135/137/139",
        "bs170_n_kanal_mosfet_selbstsperrend": "BS170", "spannungsregler_to_220_7805": "7805", "regulator_7905_d2pak": "7905", "regler_lm317_to220": "LM317",
        "regler_78l05_to92": "78L05", "finder_40_31": "Finder 40.31", "gerth_304": "Gerth 304", "gerth_fl_4": "Gerth FL 4", "mcu_arduino_nano": "Arduino Nano",
        **{d["id"]: x for d in L.DEFS.values() for n, x in (("Röhre EL84", "EL84"), ("Röhre ECC81/", "ECC81/ECC82/ECC83"), ("Röhre ECC81 (", "ECC81"), ("Röhre EL34", "EL34"), ("Octalsockel", "")) if d["name"].startswith(n)}, "cap": "", "elko_radial": "", "to92": "", "diode_do_41_liegend": "", "led_5_mm_rot": "", "ringkern_amidon": "", "eska_503_400": "", "piher_pt6_liegend_v": "",
        "folienkondensator_wima": "", "zementwiderstand_5_w_sqp": ""}
bad = [(k, L.type_value(k)) for k, x in want.items() if L.type_value(k) != x or k not in L.DEFS]; ok("Typbezeichnung je Bauteil", not bad); print(bad)
L.register_def(dict(L.DEFS["diode_do_35_liegend"], id="x_own", name="AA119, DO-35 liegend", own_type="AA119", generic=False), hidden=True); ok("Eigener Typ", L.type_value("x_own") == "AA119")
def click(x, y): QTest.mouseClick(v.viewport(), Qt.LeftButton, Qt.NoModifier, v.mapFromScene(x * L.G, y * L.G)); app.processEvents()
idx = lambda t: next(i for i, e in enumerate(L.LIB) if e[2] == t)
m.reset(L.holes_for(100), L.holes_for(70), 100, 70); v.refresh(); v.fit()
for t, x, y in (("diode_1n4148_liegend", 3, 1), ("bc546_7_8_npn", 12, 5), ("cap", 18, 5), ("spannungsregler_to_220_7805", 24, 8)): v.set_template(idx(t)); click(x, y)
got = [(c["ref"], c["value"]) for c in m.components]; print("     ", got); ok("Klick setzt Typ als Wert", [b for _, b in got] == ["1N4148", "BC546/7/8", "", "7805"])
v.set_template(idx("diode_1n4148_liegend")); w.start_placing(L.LIB[idx("elko_radial")], "33 µF"); click(30, 14); ok("Wert aus Rechner hat Vorrang", m.components[-1]["value"] == "33 µF")
v.set_template(idx("diode_bzx55_liegend")); click(3, 12); v.set_tool("select"); c = m.components[-1]; v.select(("c", c["id"])); app.processEvents(); w.val_edit.setText("5V1"); w.apply_props(); ok("Wert danach frei änderbar", m.comp(c["id"])["value"] == "5V1" and L.diode_kind(m.comp(c["id"])) == "zener")
texts = lambda: {i.text(): i for i in v.static if isinstance(i, QGraphicsSimpleTextItem)}
v.select(None); v.refresh(); t = texts()
def under(a, b): ra, rb = t[a].sceneBoundingRect(), t[b].sceneBoundingRect(); return abs(ra.left() - rb.left()) < 0.6 and 8 < rb.top() - ra.top() < ra.height() + 2
ok("Wert steht unter dem Bezeichner", under("D1", "1N4148") and under("T1" if "T1" in t else "Q1", "BC546/7/8") and "D1 1N4148" not in t)
bb = L.comp_bbox(m.components[1]); ok("Beschriftung ueber dem Bauteil", t["BC546/7/8"].sceneBoundingRect().bottom() <= bb[1] * L.G)
bb = L.comp_bbox(m.components[0]); ok("Am oberen Rand unter dem Bauteil", t["D1"].sceneBoundingRect().top() >= bb[3] * L.G)
v.mirror = True; v.refresh(); t2 = texts(); ok("Loetseite: nur Bezeichner", "D1" in t2 and "1N4148" not in t2); v.mirror = False; v.refresh()
for k in ("klein", "mittel", "groß"): v.set_pinlabel_size(k); t = texts(); ok(f"Schriftgroesse {k}", under("D1", "1N4148"))
v.set_pinlabel_size("mittel")
v.set_template(idx("cap"));
for x in range(3, 30, 3): v.tpl_value = "100 nF"; v.tpl_rot = 2; click(x, 19)
v.set_tool("select"); v.select(None); app.processEvents(); w.grab().save(f"{OUT}/fenster.png")
o = dict(L.MainWindow.print_opts, lists=False, plain=True); pr = w._make_printer(o); pr.setOutputFormat(QPrinter.PdfFormat); pr.setOutputFileName(f"{OUT}/d.pdf"); w.paint_print(pr, o)
import pymupdf as fitz
pg = fitz.open(f"{OUT}/d.pdf")[0]; pg.get_pixmap(dpi=150, clip=fitz.Rect(0, 0, 400, 560)).save(f"{OUT}/druck.png")
ws = {}; [ws.setdefault(x[4], x) for x in pg.get_text("words")]; ok("Druck: untereinander", "D1" in ws and "1N4148" in ws and ws["D1"][1] < ws["1N4148"][1] and abs(ws["D1"][0] - ws["1N4148"][0]) < 1)
sys.stdout.flush(); os._exit(0)
