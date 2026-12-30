"""Röhren mit Kennwerten: PCL82, ECC81 bis ECC83, EL84, EL34 (Belegung, Kennwerte je System, Zwischenüberschriften). Aufruf: python3 t420.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, json, faulthandler
faulthandler.dump_traceback_later(90, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt420"); shutil.rmtree("/tmp/cfgt420", ignore_errors=True); sys.path.insert(0, sys.argv[1])
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t420"; os.makedirs(OUT, exist_ok=True)
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a))
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QLabel
from PySide6.QtGui import QImage, QPainter
from PySide6.QtCore import Qt, QRectF
app = QApplication([]); w = L.MainWindow(); w.resize(1500, 1000); w.show(); m, v = w.model, w.view
T = "tube_pcl82"; E = [e for e in L.LIB if e[2] == T]
ok("Bibliothek ohne Fehler, gerade und gebogen", not L.LIB_ERRORS and len(E) == 2, (L.LIB_ERRORS, E))
ok("Kategorie Röhren, Wert PCL82", L.category_of(T) == "Tubes" and L.cat_label("Tubes") == "Röhren" and L.type_value(T) == "PCL82")
for q in ("pcl82", "triode", "elektronenröhre", "valve"):
    ok("Suche " + q, any(L.search_match(L.search_terms(q), L.search_index(i)) for i, e in enumerate(L.LIB) if e[2] == T))
ok("Alte Röhren und Fassungen noch da", all(any(n in e[0] for e in L.LIB) for n in ("ECC81", "ECC82", "ECC83", "EL84", "EL34", "Novalsockel", "Octalsockel")))
m.reset(39, 27, 100, 70); C = []
for e, x in zip(E, (9, 27)):
    c = v.make_comp(e, x, 9, 0, value="PCL82"); m.next_id += 1; m.components.append(c); C.append(c)
m.commit(); v.refresh()
want = ["1 gT", "2 kP+g3+s", "3 g1P", "4 f", "5 f", "6 aP", "7 g2P", "8 kT", "9 aT"]
ok("Belegung laut Philips-Blatt", all(L.comp_pin_names(c) == want for c in C) and [r[1] for r in L.pinout_of(T)[1]] == want, L.comp_pin_names(C[0]))
noval = next(i for i, d in L.DEFS.items() if d["name"] == "Novalsockel (B9A)")
ok("Lochbild wie die leere Fassung", all(L.comp_pins(c) == L.comp_pins({**c, "type": noval}) for c in C))
rows = L.specs_of(T, "PCL82")[1]; part, at = "", {}
for r in rows:
    if not any(r[1:]): part = r[0]
    else: at[part, r[0]] = r[1:]
ok("Überschriften", [r[0] for r in rows if not any(r[1:])] == ["Heizung", "Triode", "Pentode"])
for k, x in {("Heizung", "Heizspannung Uf"): ("", "16", "", "V"), ("Heizung", "Heizstrom If"): ("", "300", "", "mA"),
             ("Triode", "Anodenspannung Ua"): ("", "100", "250", "V"), ("Triode", "Steilheit S"): ("", "2,2", "", "mA/V"), ("Triode", "Verstärkung µ"): ("", "70", "", ""),
             ("Triode", "Anodenverlustleistung Pa"): ("", "", "1", "W"), ("Triode", "Kapazität Cag"): ("", "4,4", "", "pF"),
             ("Pentode", "Anodenspannung Ua"): ("", "170", "250", "V"), ("Pentode", "Schirmgitterspannung Ug2"): ("", "170", "250", "V"), ("Pentode", "Schirmgitterstrom Ig2"): ("", "9", "", "mA"),
             ("Pentode", "Gitterspannung Ug1"): ("", "-11,5", "", "V"), ("Pentode", "Anodenstrom Ia"): ("", "41", "", "mA"), ("Pentode", "Innenwiderstand Ri"): ("", "16", "", "kΩ"),
             ("Pentode", "Anodenverlustleistung Pa (NF-Endstufe)"): ("", "", "7", "W")}.items():
    ok(" ".join(k), at.get(k) == x, at.get(k))
ok("Ri der Triode = µ/S", round(70 / 2.2) == 32 and at["Triode", "Innenwiderstand Ri (berechnet aus µ/S)"][1] == "32")
for c, n in zip(C, ("gerade", "gebogen")):
    v.sels = [("c", c["id"])]; w.update_props(); [app.processEvents() for _ in range(5)]; s = w.findChild(QLabel, "specs_table")
    ok("Tabellen in den Eigenschaften " + n, w.findChild(QLabel, "pinout_table") and s and s.text().count("colspan='4'") == 3 and s.height() >= s.heightForWidth(s.width())); w.grab().save(f"{OUT}/fenster_{n}.png")
    w.param_w.grab().save(f"{OUT}/eigenschaften_{n}.png")
other = L.specs_html(*L.specs_of("opamp_ua741_dip8")); ok("Andere Bauteile ohne Überschriften", "colspan" not in other)
def shot(name, mirror, plain):
    v.sels = []; v.mirror = mirror; v.scene_.plain = plain; v.refresh(); app.processEvents(); im = QImage(1600, 720, QImage.Format_RGB32); im.fill(Qt.white); q = QPainter(im); q.setRenderHint(QPainter.Antialiasing); v.scene_.render(q, QRectF(im.rect()), QRectF(0, 0, 40 * L.G, 18 * L.G)); q.end(); im.save(f"{OUT}/{name}.png")
shot("oben", False, False); shot("tinte", False, True); shot("loet", True, False); v.mirror = v.scene_.plain = False
s = m.dump(); m.load_str(s); ok("Speichern und Laden", m.dump() == s)
L.set_lang("en"); L.init_library(); en = L.specs_of(T, "PCL82")[1]
ok("Englisch", [r[0] for r in en if not any(r[1:])] == ["Heater", "Triode", "Pentode"] and any(r[0] == "Anode voltage Va" for r in en) and any(r[2] == "-11.5" for r in en) and L.pinout_of(T)[1][0][2] == "Triode grid")
ok("keine Fehler", not errs); os._exit(0)
