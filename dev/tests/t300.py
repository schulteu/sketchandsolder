"""Kennwerte passiver Bauteile (Zementwiderstände, Kühlkörper, Potis, Trimmer, Sicherungshalter, Ringkerne).
 Aufruf: python3 t300.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, faulthandler
faulthandler.dump_traceback_later(90, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt300"); shutil.rmtree("/tmp/cfgt300", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from pathlib import Path
from PySide6.QtWidgets import QApplication, QLabel, QPushButton, QSpinBox
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t300"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n, flush=True)
app = QApplication([]); w = L.MainWindow(); w.resize(1400, 1100); w.show(); m, v = w.model, w.view; m.reset(60, 40, 156, 105)
def pump(n=8):
    for _ in range(n): app.processEvents()
def put(name, x, y):
    e = next(e for e in L.LIB if e[0] == name); c = v.make_comp(e, x, y, 0, value=L.type_value(e[2])); m.next_id += 1; m.components.append(c); m.commit(); v.refresh(); return c
def show(c): v.sels = [("c", c["id"])]; w.update_props(); pump(); return w.param_w.findChild(QLabel, "specs_table")
def num(x): return float(x.replace("−", "-").replace(",", ".").replace("±", ""))
cats = {"Resistors": ("Zementwiderstand", "SMD-Widerstand"), "Heat sinks": "Fischer", "Potentiometers and trimmers": ("Piher", "PC-16", "WTP"), "Fuse holders": "ESKA"}
ids = [t for t, d in L.DEFS.items() if L.has_specs(t) and not d.get("specs_table") and L.category_of(t) in cats]
ok(f"34 Bauteile mit Kennwerten ({len(ids)})", len(ids) == 34 and all(L.DEFS[t].get("specs") for t in ids))
bad = []
for lang in ("de", "en"):
    L.LANG = lang
    for t in ids:
        note, rows = L.specs_of(t, L.type_value(t)); names = [r[0] for r in rows]
        if len(set(names)) != len(names) or ("Quelle: " if lang == "de" else "Source: ") not in note or "Trage" in note or "Enter" in note: bad.append((t, note))
        for r in rows:
            z = [num(x) for x in r[1:4] if x]
            if not z or z != sorted(z): bad.append((t, r))
L.LANG = "de"
ok(f"Werte stimmig {bad}", not bad)
def row(name, start): return next(r for r in L.specs_of(next(e[2] for e in L.LIB if e[0] == name), "")[1] if r[0].startswith(start))
ok("Stichproben gegen die Blätter", row("Zementwiderstand 7 W (SQP) liegend", "Betriebsspannung")[3] == "500" and row("Piher PT10 liegend (V05)", "Belastbarkeit (50 °C, linear")[3] == "0,15"
   and row("Piher PT6 stehend (H)", "Widerstandsbereich (linear")[1] == "0,22" and row("Kühlkörper Fischer FK 259 MI 220 O (TO-220 stehend, aufsteckbar)", "Wärmewiderstand")[2] == "24,4")
for i, n in enumerate(("Zementwiderstand 15 W (SQP) liegend", "Kühlkörper Fischer FK 234 SA L 1 (TO-220 liegend)", "Potentiometer PC-16 Mono, Achse waagerecht", "Piher PT10 liegend (V05)", "Spindeltrimmer WTP-3006P",
                       "Sicherungshalter ESKA 503.400 (5×20 mm, offen)")):
    s = show(put(n, 4 + 25 * (i % 2), 6 + 12 * (i // 2))); pump(20); ok("Tabelle sichtbar: " + n, s is not None and s.isVisible() and s.height() >= s.heightForWidth(s.width())); w.grab().save(f"{OUT}/{i}.png")
c = put("Ringkern T-50", 45, 30); s = show(c); ok("Ringkern T-50: Maße und alle Materialien", "12,7" in s.text() and s.text().count("AL-Wert") == 12 and "T-50-2" in s.text())
w.val_edit.setText("T-50-2, 20 Wdg."); w.apply_props(); pump(20); s = w.param_w.findChild(QLabel, "specs_table"); ok("Wert T-50-2: nur Material 2", s.text().count("AL-Wert") == 1 and "4,9" in s.text() and "rot" in s.text()); w.grab().save(OUT + "/ringkern.png")
box = next(b for b in w.param_w.findChildren(QSpinBox) if b.value() == 127); box.setValue(128); pump(); ok("Eigene Maße: keine fremden Kennwerte, Feld bleibt", not s.isVisible() and c["p"]["da"] == 128 and box.isVisible())
box.setValue(127); pump(); ok("Zurück auf T-50: Tabelle wieder da", s.isVisible() and "4,9" in s.text())
L.LANG = "en"; note, rows = L.specs_of(c["type"], "T-50-6", c["p"]); ok("Englisch", rows[-1][0] == "AL value (6, yellow, 10–50 MHz)" and rows[-1][2] == "4" and "In brackets" in note and note.startswith("Only")); L.LANG = "de"
os._exit(0)
