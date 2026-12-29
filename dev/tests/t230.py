"""Zementwiderstände: helle Farbe, Aufdruck aus Wert und Leistung. Aufruf: python3 t230.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, faulthandler
faulthandler.dump_traceback_later(90, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt230"); shutil.rmtree("/tmp/cfgt230", ignore_errors=True); sys.path.insert(0, sys.argv[1])
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t230"; os.makedirs(OUT, exist_ok=True)
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a))
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QImage, QPainter, QColor
from PySide6.QtCore import Qt, QRectF
app = QApplication([]); w = L.MainWindow(); w.resize(1500, 950); w.show(); m, v = w.model, w.view
E = [e for e in L.LIB if "SQP" in e[0]]
ok("8 Zementwiderstände, keine Bibliotheksfehler", len(E) == 8 and not L.LIB_ERRORS, (len(E), L.LIB_ERRORS))
by = {(e[0].split()[1], "liegend" in e[0]): e for e in E}
for a, b in (("10", "10 Ω"), ("4k7", "4k7"), ("0R22", "0R22"), ("4,7k", "4,7 kΩ"), ("4.7 kOhm", "4.7 kΩ"), ("47 Ω", "47 Ω"), ("10R", "10 Ω"), ("1M", "1 MΩ"), ("siehe Text", "siehe Text"), ("", "")):
    ok("Schreibweise " + repr(a), L.ohm_label(a) == b, L.ohm_label(a))
def put(k, x, y, rot=0, val="", mir=False):
    c = v.make_comp(by[k], x, y, rot); m.next_id += 1; c["value"] = val; c["mir"] = mir; m.components.append(c); return c
mark = lambda c: next(s for s in L.comp_shapes(c) if s[0] == "mark")
texts = lambda c: [r[0] for r in mark(c)[4]]
m.reset(60, 45, 155, 117)
c = put(("5", True), 2, 3)
ok("Ohne Wert nur Leistung", texts(c) == ["5 W"] and v.name_lines(c) == [c["ref"]], texts(c))
c["value"] = "10"; ok("Wert und Leistung", texts(c) == ["10 Ω  5 W"], texts(c)); ok("Wert nicht doppelt", v.name_lines(c) == [c["ref"]], v.name_lines(c))
c["hide_value"] = True; ok("Wert ausgeblendet", texts(c) == ["5 W"]); del c["hide_value"]
c["value"] = "10 Ω 7 W"; ok("Leistung im Wert nicht doppelt", texts(c) == ["10 Ω 7 W"], texts(c))
c["value"] = "sehr langer Text, der nie auf den kleinen Körper passt"; ok("Zu lang: bleibt daneben", texts(c) == ["5 W"] and len(v.name_lines(c)) == 2, texts(c))
c["value"] = "10"
ang = []
for rot in range(8):
    for mir in (False, True):
        d = dict(c, rot=rot, mir=mir); ang.append(mark(d)[3])
        # Textkasten liegt im Körper
        rows, (bw, bh) = mark(d)[4], mark(d)[6]
        if any(abs(o) + s / 2 > bh / 2 + 1e-6 for _t, o, s in rows): ok(f"Aufdruck im Körper {rot}", False, rows)
ok("Nie auf dem Kopf", all(-90 <= a <= 45 for a in ang), ang)
put(("7", True), 2, 8, val="4k7"); put(("10", True), 2, 13, val="0,22"); put(("15", True), 2, 19, val="100k")
put(("5", False), 27, 3, val="0R22"); put(("7", False), 34, 3, 2, "100k"); put(("10", False), 41, 3, 4, "4k7"); put(("15", False), 50, 4, 0, "47")
put(("5", True), 30, 10, 2, "33"); put(("5", True), 36, 21, 6, "330", True); put(("5", True), 40, 10, 1, "1k"); put(("5", False), 53, 13, 1, "10"); put(("5", True), 20, 25, 4, "47")
put(("5", True), 2, 28); put(("5", True), 16, 30, val="Heizwiderstand sehr lang geschrieben")
m.commit()
s = m.dump(); m.load_str(s); ok("Speichern und Laden", m.dump() == s)
def shot(name, mirror, plain, tr=True):
    v.sels = []; v.body_alpha = 140 if tr else 255; v.mirror = mirror; v.scene_.plain = plain; v.refresh(); app.processEvents()
    im = QImage(1500, 900, QImage.Format_RGB32); im.fill(Qt.white); p = QPainter(im); p.setRenderHint(QPainter.Antialiasing)
    if mirror: p.translate(1500, 0); p.scale(-1, 1)
    v.scene_.render(p, QRectF(0, 0, 1500, 900), QRectF(-L.G, -L.G, 60 * L.G, 36 * L.G)); p.end(); im.save(f"{OUT}/{name}.png"); return im
im = shot("oben", False, False); shot("loet", True, False); shot("tinte", False, True)
q = im.pixelColor(round((2.2 + 1 + 2.5) * 25), round((3 - 1.4 + 1) * 25)); ok("Körper hell auf der Platine", min(q.red(), q.green(), q.blue()) > 195, q.name())
items = [i.text() for i in v.scene_.items() if hasattr(i, "text") and callable(i.text)]; ok("Aufdruck gezeichnet", "4k7  7 W" in items, items)
v.mirror, v.scene_.plain = True, False; v.refresh(); items = [i.text() for i in v.scene_.items() if hasattr(i, "text") and callable(i.text)]
ok("Lötseite ohne Aufdruck, mit Namen", not any(" W" in t for t in items) and items, items); v.mirror = False
v.arrange_names() if hasattr(v, "arrange_names") else None
for k in ("klein", "groß"): v.set_pinlabel_size(k)
v.set_pinlabel_size("mittel"); v.sels = [("c", m.components[1]["id"])]; w.update_props(); w.val_edit.setText("2k2"); w.apply_props(); app.processEvents()
ok("Wert aus den Eigenschaften", texts(m.comp(m.components[1]["id"]))[0].startswith("2k2"))
v.fit(); v.refresh(); app.processEvents(); w.grab().save(OUT + "/fenster.png")
ok("Keine Ausnahmen", not errs, errs); print("fertig", flush=True); os._exit(0)
