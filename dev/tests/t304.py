"""Regler 78xx, 79xx und LM317 im TO-220 liegend. Aufruf: python3 t304.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, faulthandler
faulthandler.dump_traceback_later(90, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt304"); shutil.rmtree("/tmp/cfgt304", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QLabel
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t304"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n, flush=True)
app = QApplication([]); w = L.MainWindow(); w.resize(1500, 1000); w.show(); m, v = w.model, w.view; m.reset(38, 24, 100, 64)
def put(tid, x, y, rot=0):
    """Bauteil tid an (x, y) setzen; Rückgabe: Bauteil."""
    c = v.make_comp(next(e for e in L.LIB if e[2] == tid), x, y, rot, value=L.type_value(tid)); m.next_id += 1; m.components.append(c); m.commit(); v.refresh(); return c
def pump():
    for _ in range(10): app.processEvents()
flat = [e[2] for e in L.LIB if e[2].endswith("_to220_h")]
ok("19 liegende Regler, Bibliothek ohne Fehler", len(flat) == len(set(flat)) == 19 and not L.LIB_ERRORS)
stand = lambda t: "spannungsregler_to_220_7805" if "7805" in t else t[:-2]
ok("Pins, Belegung und Kennwerte wie stehend", all(L.DEFS[t][k] == L.DEFS[stand(t)][k] for t in flat for k in ("pins", "pinout", "specs", "specs_note", "specs_note_en")))
ok("Wert beim Setzen = Typ", all(L.type_value(t) == t.split("_")[1].upper() for t in flat))
hole = [next(s for s in L.DEFS[t]["shapes"] if s["shape"] == "ring") for t in flat]
ok("Schraubenloch auf Rasterloch, Ø 3,5–4 mm", all((s["cx"], s["cy"]) == (1, -6) and 3.5 <= 2 * 2.54 * s["r_inner"] <= 4 for s in hole))
hs = next(d for d in L.DEFS.values() if "FK 234" in d["name"]); ok("Loch wie M1 des Kühlkörpers FK 234", (hs["pins"][0]["x"], hs["pins"][0]["y"]) == (1, -6))
ok("Hinweis auf zu kurze Beinchen am FK 234", all("verlängern" in L.DEFS[t]["info"] for t in flat + [hs["id"]]))
ok("Kühlfahne richtig benannt", all(x in L.DEFS[t]["info"] for t, x in (("regler_7805_to220_h", "Kühlfahne = GND"), ("regler_7912_to220_h", "Kühlfahne = IN"), ("regler_lm317_to220_h", "Kühlfahne = OUT"))))
for q in ("7812 liegend", "lm317 liegend", "7905 lying"): ok(f"Suche {q}", any(L.search_match(L.search_terms(q), L.search_index(i)) for i, e in enumerate(L.LIB) if e[2] in flat))
a = put("regler_7805_to220_h", 3, 9); put("regler_7912_to220_h", 10, 9); put("regler_lm317_to220_h", 17, 9); put("spannungsregler_to_220_7805", 3, 14); put("regler_7824_to220_h", 12, 15, 1)
k = put(hs["id"], 25, 11); b = put("regler_7809_to220_h", 25, 11); screw = next(e[2] for e in L.LIB if "schraube M3" in e[0]); put(screw, 11, 3)
v.fit(); v.sels = [("c", a["id"])]; w.update_props(); pump()
t = [(w.param_w.findChild(QLabel, n) or QLabel()).text() for n in ("pinout_table", "specs_table")]; ok("Eigenschaften mit Belegung und Kennwerten", "Eingang" in t[0] and "4,75" in t[1])
w.grab().save(OUT + "/liegend.png"); v.set_mirror(True); v.fit(); pump(); w.grab().save(OUT + "/loetseite.png"); v.set_mirror(False)
L.set_lang("en"); w2 = L.MainWindow(m); ok("Englisch", any(L.NAME_EN.get(e[0]) == "7805 (+5 V, 1 A), lying" for e in L.LIB if e[2] == flat[1]) and "tab down" in L.DEFS[flat[1]]["info_en"])
os._exit(0)
