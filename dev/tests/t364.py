"""SMD-Keramikkondensatoren: Kennwerte für C0G und X7R, Auswahl über den Wert, Anzeige in den Eigenschaften. Aufruf: python3 t364.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, faulthandler
faulthandler.dump_traceback_later(60, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt364"); shutil.rmtree("/tmp/cfgt364", ignore_errors=True); sys.path.insert(0, sys.argv[1])
OUT = sys.argv[3] if len(sys.argv) > 3 else None
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a))
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QLabel
app = QApplication([]); w = L.MainWindow(); w.resize(1500, 1300); w.show(); app.processEvents(); m, v = w.model, w.view
A, B = "smd_capacitor_0805", "smd_capacitor_1206"
ok("Bibliothek ohne Fehler", not L.LIB_ERRORS, L.LIB_ERRORS)
names = lambda t, val="": [r[0] for r in L.specs_of(t, val)[1]]
for t, n0, n7 in ((A, 4, 6), (B, 5, 8)):
    a, c, x = names(t, "100 nF"), names(t, "100 pF C0G"), names(t, "100 nF X7R")
    ok(f"{t}: ohne Art beide, sonst nur eine", sum("C0G, " in r and "Kapazität" in r for r in a) == n0 and sum("X7R, " in r and "Kapazität" in r for r in a) == n7
       and not any("X7R" in r for r in c) and not any("C0G" in r for r in x) and "Länge" in c and "Länge" in x and set(a) == set(c) | set(x), (a, c, x))
ok("Schreibweisen NP0, NPO, COG, klein", all(names(A, "47p " + k) == names(A, "C0G") for k in ("NP0", "NPO", "COG", "c0g", "np0")) and names(A, "10n/X7R") == names(A, "X7R"))
g = {r[0]: r for r in L.specs_of(B, "X7R")[1]}
ok("Werte 1206 X7R", g["Größte Kapazität (X7R, 50 V)"][3] == "470" and g["Größte Kapazität (X7R, 100 V)"][3] == "270" and g["Toleranz (X7R)"][1:4] == ("±5", "", "±20"), g)
ok("Hinweistexte", "100 nF X7R" in L.specs_of(A)[0] and "Nur die Zeilen für C0G." in L.specs_of(A, "C0G")[0] and "Quelle: Vishay" in L.specs_of(A)[0])
ok("Andere Baureihen unverändert", len(names("smd_resistor_0805")) == 12)
o = {"w": 100, "h": 70, "kind": "pad", "strip_dir": "h", "pad_n": 2, "pad_gap": .8}; m.set_kind(o); m.reset(*L.board_grid(o), 100, 70)
c = v.make_comp(next(q for q in L.LIB if q[2] == A), 9, 9, 0); c["value"] = "100 pF C0G"; m.next_id += 1; m.components.append(c); m.commit(); v.set_tool("select"); v.sels = [("c", c["id"])]; v.refresh()
(getattr(w, "update_props", None) or getattr(w, "sync_props", lambda: None))(); app.processEvents()
txt = " ".join(q.text() for q in w.findChildren(QLabel) if q.isVisible()); ok("Eigenschaften zeigen nur C0G", "C0G, 50 V" in txt and "X7R, 50 V" not in txt, txt[-300:])
if OUT: w.grab().save(f"{OUT}/c0g.png")
L.LANG = "en"; ok("Englisch", "Only the rows for X7R." in L.specs_of(A, "X7R")[0] and any("Highest capacitance (X7R, 50 V)" == r for r in names(A, "X7R")))
ok("Keine Ausnahme", not errs, errs); sys.stdout.flush(); os._exit(0)
