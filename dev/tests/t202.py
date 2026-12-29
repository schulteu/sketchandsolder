"""Kennwerte der Spannungsregler 78xx, 79xx, LM317 in den Eigenschaften. Aufruf: python3 t202.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, faulthandler
faulthandler.dump_traceback_later(90, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt202"); shutil.rmtree("/tmp/cfgt202", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QLabel
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t202"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n, flush=True)
app = QApplication([]); w = L.MainWindow(); w.resize(1400, 1150); w.show(); m = w.model; m.reset(30, 20, 80, 55)
def show(tid, win=None):
    """Bauteil tid setzen, auswählen und die Kennwerte-Tabelle der Eigenschaften liefern."""
    win = win or w; v = win.view
    c = v.make_comp(next(e for e in L.LIB if e[2] == tid), 8, 8, 0, value=L.type_value(tid)); win.model.next_id += 1; win.model.components = [c]; win.model.commit(); v.refresh(); v.sels = [("c", c["id"])]; win.update_props()
    for _ in range(8): app.processEvents()
    return win.param_w.findChild(QLabel, "specs_table")
regs = [e[2] for e in L.LIB if L.category_of(e[2]) == L.category_of("regler_lm317_to220")]
with_specs = [t for t in regs if L.specs_of(t)[1]]
ok("Alle 66 Regler mit Kennwerten", len(with_specs) == len(regs) == 66)
def num(x): return float(x.replace("−", "-").replace(",", "."))
bad = []
for t in with_specs:
    note, rows = L.specs_of(t); name = L.DEFS[t]["name"]
    if "Quelle: " not in note or any(not (r[1] or r[2] or r[3]) for r in rows): bad.append((t, "leer/Quelle"))
    for r in rows:                                # Beträge aufsteigend, sonst Zahlendreher
        z = [abs(num(x)) for x in r[1:4] if x]
        if z != sorted(z): bad.append((t, r))
    if name[:2] in ("78", "79"):
        u = {"78L62": 6.2}.get(name[:5], int(name[2:].lstrip("L")[:2])) * (-1 if name[1] == "9" else 1)
        if num(rows[0][2]) != u: bad.append((t, "Nennspannung"))
        if not 0.9 < num(rows[1][1]) / u < 1 or not 1 < num(rows[1][3]) / u < 1.1: bad.append((t, "Toleranz"))
ok(f"Werte stimmig {bad}", not bad)
for tid, words in {"spannungsregler_to_220_7805": ("4,75", "absoluter Grenzwert", "Fairchild LM78XX"), "regler_7912_to220": ("−11,5", "−14,5 bis −30 V", "nach dem Betrag"), "regler_lm317_to220": ("1,25", "Mindestlast", "National"),
                   "regler_7924_to220": ("widersprüchlich",), "regler_78l05_to92": ("158,7", "Legacy chip", "0,6 W"), "regler_79l12_to92": ("−14,6 bis −27 V", "SNOSBR8K"), "regulator_7805_d2pak": ("onsemi MC7800", "Kupferfläche"), "regulator_7905_d2pak": ("onsemi MC7900", "1,3"), "regulator_lm317_d2pak": ("New Chip",)}.items():
    s = show(tid); ok(f"{tid}: Tabelle vollständig", s and s.isVisible() and all(x in s.text() for x in words) and s.height() >= s.heightForWidth(s.width()))
    w.grab().save(f"{OUT}/{tid}.png")
L.set_lang("en"); w2 = L.MainWindow(m); w2.resize(1400, 1150); w2.show(); s = show("regler_7912_to220", w2)
ok("Englisch", "Dropout voltage" in s.text() and "−14.5 to −30 V" in s.text() and "Source: Fairchild" in s.text()); w2.grab().save(OUT + "/en.png")
os._exit(0)
