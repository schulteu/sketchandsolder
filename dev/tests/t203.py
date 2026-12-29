"""Kennwerte der Transistoren und FETs in den Eigenschaften. Aufruf: python3 t203.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, faulthandler
faulthandler.dump_traceback_later(90, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt203"); shutil.rmtree("/tmp/cfgt203", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QLabel
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t203"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n, flush=True)
app = QApplication([]); w = L.MainWindow(); w.resize(1400, 1150); w.show(); w.model.reset(30, 20, 80, 55)
def show(tid, win):
    """Bauteil tid setzen, auswählen und die Kennwerte-Tabelle der Eigenschaften liefern."""
    v = win.view; c = v.make_comp(next(e for e in L.LIB if e[2] == tid), 10, 10, 0, value=L.type_value(tid)); win.model.next_id += 1; win.model.components = [c]; win.model.commit(); v.refresh(); v.sels = [("c", c["id"])]; win.update_props()
    for _ in range(8): app.processEvents()
    return win.param_w.findChild(QLabel, "specs_table")
def num(x): return abs(float(x.replace("−", "-").replace("±", "").replace(",", ".")))
ids = {L.DEFS[e[2]]["name"]: e[2] for e in L.LIB if L.DEFS.get(e[2], {}).get("specs_note", "").startswith("Bei 25 °C. Höchstwerte") and L.category_of(e[2]) == "Transistors and FETs"}
ok("30 bedrahtete und 9 SMD-Transistoren und FETs mit Kennwerten", len(ids) == 39)
bad = []
for n, t in ids.items():
    note, rows = L.specs_of(t); seen = set()
    if "Quelle: " not in note: bad.append((n, "Quelle"))
    if ("Beträge: Beim PNP" in note) != ("(PNP" in n): bad.append((n, "PNP-Hinweis"))
    for r in rows:
        z = [num(x) for x in r[1:4] if x]
        if not z or z != sorted(z): bad.append((n, r))
        if r[0] in seen: bad.append((n, "doppelt", r[0]))
        seen.add(r[0])
ok(f"Werte stimmig {bad}", not bad)
for n, words in {"BC546/7/8 (NPN)": ("0,55", "Gruppe B", "CDIL"), "2N3055 (NPN)": ("1,52", "onsemi"), "MJ2955 (PNP)": ("Beträge",), "BF245A/B/C (N-Kanal-JFET, selbstleitend)": ("IDSS", "BF245C", "−7,5", "UGSoff in V"), "BS170 (N-Kanal-MOSFET, selbstsperrend)": ("±20", "RDSon in Ω", "UGSth in V"),
                 "BFX89/BFY90 (NPN)": ("BFY90",), "BD135/137/139 (NPN), stehend": ("Gruppe -10",)}.items():
    s = show(ids[n], w); ok(f"{n}: Tabelle vollständig", s and s.isVisible() and all(x in s.text() for x in words) and s.height() >= s.heightForWidth(s.width())); w.grab().save(f"{OUT}/{ids[n][:14]}_{n[:5]}.png")
L.set_lang("en"); w2 = L.MainWindow(w.model); w2.resize(1400, 1150); w2.show(); s = show(ids["BC546/7/8 (NPN)"], w2)
ok("Englisch", "Current gain hFE" in s.text() and "group B" in s.text() and "0.55" in s.text() and "Source: CDIL" in s.text() and not any(x in s.text() for x in ("Gruppe", "Spitze", "Umgebung")))
os._exit(0)
