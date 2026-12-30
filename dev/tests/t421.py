"""Röhren ECC81, ECC82, ECC83, EL84 und EL34: Belegung, Kennwerte, alte Projekte. Aufruf: python3 t421.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, json, faulthandler
faulthandler.dump_traceback_later(90, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt421"); shutil.rmtree("/tmp/cfgt421", ignore_errors=True); sys.path.insert(0, sys.argv[1])
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t421"; os.makedirs(OUT, exist_ok=True)
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a))
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QLabel
from PySide6.QtGui import QImage, QPainter
from PySide6.QtCore import Qt, QRectF
app = QApplication([]); w = L.MainWindow(); w.resize(1500, 1000); w.show(); m, v = w.model, w.view
ID = {"ECC81": "tube_ecc81", "ECC82": "tube_ecc82", "ECC83": "tube_ecc83", "EL84": "r_hre_el84_noval", "EL34": "r_hre_el34_octal"}; OLD = "r_hre_ecc81_ecc82_ecc83_noval"
ok("Bibliothek ohne Fehler, je zwei Einträge", not L.LIB_ERRORS and all(sum(e[2] == i for e in L.LIB) == 2 for i in ID.values()), L.LIB_ERRORS)
ok("Werte beim Setzen", all(L.type_value(i) == t for t, i in ID.items()))
ok("Sammeleintrag nur noch für alte Projekte", OLD in L.DEFS and not any(e[2] == OLD for e in L.LIB))
ecc = ["1 a2", "2 g2", "3 k2", "4 f", "5 f", "6 a1", "7 g1", "8 k1", "9 fM"]
PINS = {"ECC81": ecc, "ECC82": ecc, "ECC83": ecc, "EL84": ["1 ic", "2 g1", "3 k+g3", "4 f", "5 f", "6 ic", "7 a", "8 ic", "9 g2"], "EL34": ["1 g3", "2 f", "3 a", "4 g2", "5 g1", "6 nc", "7 f", "8 k"]}
def table(t):
    part, at = "", {}
    for r in L.specs_of(ID[t], t)[1]:
        if not any(r[1:]): part = r[0]
        else: at[part.split(" (")[0], r[0]] = r[1:]
    return at
# Je Röhre: Ua, Ug, Ia, Ik, S, µ, Ri, Pa laut Philips-Blatt
TRI = {"ECC81": ("-50", "-2,0", "10", "15", "5,5", "60", "11", "2,5", "90"), "ECC82": ("-100", "-8,5", "10,5", "20", "2,2", "17", "7,7", "2,75", "180"), "ECC83": ("-50", "-2,0", "1,2", "8", "1,6", "100", "62,5", "1", "180")}
for t, (lo, ug, ia, ik, sl, mu, ri, pa, ukf) in TRI.items():
    a = table(t); g = lambda n: a["Je Triode", n]
    ok("Kennwerte " + t, g("Anodenspannung Ua") == ("", "250", "300", "V") and g("Gitterspannung Ug") == (lo, ug, "", "V") and g("Anodenstrom Ia")[1] == ia and g("Katodenstrom Ik")[2] == ik and g("Steilheit S")[1] == sl
       and g("Verstärkung µ")[1] == mu and g("Innenwiderstand Ri")[1] == ri and g("Anodenverlustleistung Pa")[2] == pa and a["Heizung", "Spannung Faden–Katode Ukf"][2] == ukf, a)
    ok("µ = S · Ri " + t, abs(float(sl.replace(",", ".")) * float(ri.replace(",", ".")) / float(mu) - 1) < .02)
PEN = {"EL84": ("250", "300", "250", "300", "-7,3", "48", "5,5", "65", "11,3", "19", "38", "760"), "EL34": ("250", "800", "265", "500", "-13,5", "100", "14,9", "150", "12,5", "11", "17", "1500")}
for t, x in PEN.items():
    a = table(t); g = lambda n: next(r for (p, k), r in a.items() if p == "Pentode" and k.startswith(n))
    ok("Kennwerte " + t, (*g("Anodenspannung Ua")[1:3], *g("Schirmgitterspannung Ug2")[1:3], g("Gitterspannung Ug1")[1], g("Anodenstrom Ia")[1], g("Schirmgitterstrom Ig2")[1], g("Katodenstrom Ik")[2], g("Steilheit S")[1], g("Verstärkung µ")[1], g("Innenwiderstand Ri")[1], a["Heizung", "Heizstrom If"][1]) == x, a)
m.reset(39, 39, 100, 100); C = {}
for (t, i), (x, y) in zip(ID.items(), ((6, 6), (18, 6), (30, 6), (8, 20), (24, 20))):
    e = [e for e in L.LIB if e[2] == i][0]; c = v.make_comp(e, x, y, 0, value=t); m.next_id += 1; m.components.append(c); C[t] = c
m.commit(); v.refresh()
for t, c in C.items():
    ok("Belegung " + t, L.comp_pin_names(c) == PINS[t] == [r[1] for r in L.pinout_of(ID[t])[1]])
    v.sels = [("c", c["id"])]; w.update_props(); [app.processEvents() for _ in range(5)]; s = w.findChild(QLabel, "specs_table")
    ok("Tabellen vollständig " + t, w.findChild(QLabel, "pinout_table") and s and s.text().count("colspan='4'") == 2 and s.height() >= s.heightForWidth(s.width())); w.param_w.grab().save(f"{OUT}/eigenschaften_{t}.png")
ok("ic und nc zählen nicht als offene Pins", [sum(L.pin_counts(C[t], k) for k in range(len(PINS[t]))) for t in ("EL84", "EL34")] == [6, 7])
def shot(name, mirror, plain):
    v.sels = []; v.mirror = mirror; v.scene_.plain = plain; v.refresh(); app.processEvents(); im = QImage(1400, 1000, QImage.Format_RGB32); im.fill(Qt.white); q = QPainter(im); q.setRenderHint(QPainter.Antialiasing); v.scene_.render(q, QRectF(im.rect()), QRectF(0, 0, 36 * L.G, 26 * L.G)); q.end(); im.save(f"{OUT}/{name}.png")
shot("oben", False, False); shot("tinte", False, True); shot("loet", True, False); v.mirror = v.scene_.plain = False
s = m.dump(); m.load_str(s); ok("Speichern und Laden", m.dump() == s)
old = {"version": 3, "cols": 30, "rows": 20, "wires": [], "next_id": 4, "components": [{"id": k, "name": n, "prefix": "V", "type": i, "ref": f"V{k}", "value": val, "x": 7 * k, "y": 8, "rot": 0, "mir": False, "p": {}} for k, (n, i, val) in enumerate((("Röhre ECC81/ECC82/ECC83 (Noval)", OLD, "ECC83"), ("Röhre EL84 (Noval)", ID["EL84"], "EL84"), ("Röhre EL34 (Octal)", ID["EL34"], "EL34")), 1)]}
m.load_str(json.dumps(old)); v.refresh(); ok("Altes Projekt: Pins unverändert", [L.comp_pin_names(c) for c in m.components] == [ecc, PINS["EL84"], PINS["EL34"]] and L.specs_of(ID["EL84"], "EL84")[1])
L.set_lang("en"); L.init_library(); ok("Englisch", all([r[0] for r in L.specs_of(i, t)[1] if not any(r[1:])][0] == "Heater" and "datasheet" in L.specs_of(i, t)[0] for t, i in ID.items()))
ok("keine Fehler", not errs); os._exit(0)
