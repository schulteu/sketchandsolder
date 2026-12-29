"""78Lxx/79Lxx im TO-92, TO-220-Zeichnung und Untergruppen der Regler, BB112. Aufruf: python3 t303.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, json, faulthandler
faulthandler.dump_traceback_later(90, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt303"); shutil.rmtree("/tmp/cfgt303", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QLabel
from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPainter
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t303"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n, flush=True)
app = QApplication([]); w = L.MainWindow(); w.resize(1400, 1150); w.show(); m, v = w.model, w.view; m.reset(30, 20, 80, 55)
entry = lambda t: next(e for e in L.LIB if e[2] == t)
def put(tid, x, y):
    """Bauteil tid an (x, y) setzen; Rückgabe: Bauteil."""
    c = v.make_comp(entry(tid), x, y, 0, value=L.type_value(tid)); m.next_id += 1; m.components.append(c); m.commit(); v.refresh(); return c
def tables(c, win=None):
    """Belegung und Kennwerte aus den Eigenschaften als Text."""
    win = win or w; win.view.sels = [("c", c["id"])]; win.update_props()
    for _ in range(8): app.processEvents()
    return [(win.param_w.findChild(QLabel, n) or QLabel()).text() for n in ("pinout_table", "specs_table")]
P, N = [f"regler_78l{x}_to92" for x in ("05", "06", "62", "08", "09", "10", "12", "15", "18", "24")], [f"regler_79l{x}_to92" for x in ("05", "12", "15")]
ok("Bibliothek ohne Fehler", not L.LIB_ERRORS)
ids = [e[2] for e in L.LIB]; ok("Serie vollständig, keine Doppel", all(ids.count(t) == 1 for t in P + N))
ok("Pins 78Lxx = OUT GND IN, 79Lxx = GND IN OUT", all([q["name"] for q in L.DEFS[t]["pins"]] == n for l, n in ((P, ["OUT", "GND", "IN"]), (N, ["GND", "IN", "OUT"])) for t in l))
ok("Belegung nummeriert wie die Pins", all([(r["pin"], r["name"]) for r in L.DEFS[t]["pinout"]] == [(str(i + 1), q["name"]) for i, q in enumerate(L.DEFS[t]["pins"])] for t in P + N))
ok("Werte beim Setzen", [L.type_value(t) for t in P + N] == ["78L05", "78L06", "78L62", "78L08", "78L09", "78L10", "78L12", "78L15", "78L18", "78L24", "79L05", "79L12", "79L15"])
def body(tid):
    """Umriss der Zeichnung in mm: (Breite, Tiefe)."""
    r = [s for s in L.DEFS[tid]["shapes"] if s["shape"] == "rect"]
    return (max(s["x"] + s["w"] for s in r) - min(s["x"] for s in r)) * 2.54, (max(s["y"] + s["h"] for s in r) - min(s["y"] for s in r)) * 2.54
t220 = [e[2] for e in L.LIB if L.category_of(e[2]) == "Voltage regulators" and e[2] not in P + N and not e[2].endswith("_h") and not L.DEFS[e[2]].get("smd")]
ok("19 Regler im TO-220 in Datenblattmaßen", len(t220) == 19 and all(9.65 <= b <= 10.67 and 4.0 <= d <= 4.7 for b, d in map(body, t220)))
groups = {L.LIB_GROUP.get(i) for i, e in enumerate(L.LIB) if L.category_of(e[2]) == "Voltage regulators"} - {None}
ok("Untergruppen beginnen mit dem Gehäuse", len(groups) == 10 and all(g.startswith(("TO-92: ", "TO-220: ", "TO-220 liegend: ", "SMD DPAK: ", "SMD D2PAK: ")) and (L.EN.get(g) or L.NAME_EN.get(g)) for g in groups))
for q, t in (("78l12", P[6]), ("to-92 79l", N[0]), ("to-220 7805", "spannungsregler_to_220_7805"), ("festspannungsregler", N[2])):
    ok(f"Suche {q}", any(any(L.search_match(L.search_terms(q), (x,)) for x in L.search_index(i)) for i, e in enumerate(L.LIB) if e[2] == t))
a, b, c, d, e = put(P[0], 3, 5), put(P[2], 9, 5), put(N[1], 15, 5), put("diode_bb112", 21, 5), put("spannungsregler_to_220_7805", 4, 12); put("regler_7912_to220", 12, 12)
p, s = tables(a); ok("78L05 deutsch", ">1</td><td" in p and "Ausgang" in p and "flache Seite" in p and "4,75" in s and "0,6 W" in s); w.grab().save(OUT + "/78l05.png")
p, s = tables(b); ok("78L62: Komma im Namen und Tabelle", entry(P[2])[0].startswith("78L62 (+6,2 V") and "6,45" in s and L.DEFS[P[2]]["name_en"] == "78L62 (+6.2 V, 100 mA)")
k = put(P[9], 20, 12); p, s = tables(k); ok("78L24 nach ST", "22,8" in s and "ST L78L" in s and "AC" in s and ">40</td>" in s and "0,33 µF" in L.DEFS[P[9]]["info"]); w.grab().save(OUT + "/78l24.png")
ok("Reihenfolge nach Spannung", [t for t in ids if t in P] == P)
ok("78L10: kein erfundener Grenzwert", not any("Grenzwert" in r.get("cond", "") for r in L.DEFS[P[5]]["specs"]))
p, s = tables(c); ok("79L12: negativ", "−11,5" in s and "nach dem Betrag" in s and "232" in s); w.grab().save(OUT + "/79l12.png")
p, s = tables(d); ok("BB112: Anode 1, Kathode 3, Siemens", ">1</td><td" in p and ">3</td><td" in p and "Anode" in p and "Ring" not in p and "440" in s and "520" in s and "17,5" in s and "Philips" not in s and "Siemens" in s); w.grab().save(OUT + "/bb112.png")
img = QImage(1200, 825, QImage.Format_RGB32); img.fill(Qt.white); q = QPainter(img); v.scene().render(q); q.end(); img.save(OUT + "/platine.png")
old = {"version": 3, "cols": 20, "rows": 12, "w_mm": 55, "h_mm": 35, "components": [{"id": 1, "name": "Spannungsregler 78L05 TO-92", "prefix": "U", "type": "regler_78l05_to92", "ref": "U1", "value": "78L05", "x": 5, "y": 5, "rot": 0}], "next_id": 2}
base = json.load(open(os.path.join(sys.argv[1], "examples", "power_supply_5v.lrp"), encoding="utf-8")) if os.path.exists(os.path.join(sys.argv[1], "examples", "power_supply_5v.lrp")) else None
if base:
    proto = dict(base["components"][4]); proto.update(old["components"][0]); base["components"] = [proto]; base["wires"] = []
    f = OUT + "/alt.lrp"; json.dump(base, open(f, "w", encoding="utf-8")); w.load_project(f, quiet=True)
    m = w.model; k = m.components[0]; ok("Alte .lrp mit 78L05: Pins an alter Stelle", L.comp_pins(k) == [(5, 5), (6, 5), (7, 5)] and L.comp_pin_names(k) == ["OUT", "GND", "IN"])
L.set_lang("en"); w2 = L.MainWindow(m); w2.resize(1400, 1150); w2.show()
m.components.clear(); k = w2.view.make_comp(entry(N[0]), 5, 5, 0, value="79L05"); m.components.append(k); m.commit(); w2.view.refresh()
p, s = tables(k, w2); ok("Englisch", "Input" in p and "flat side" in p and "Required input voltage" in s and "−7.3 to −20 V" in s and "Source: TI" in s)
os._exit(0)
