"""Werkzeugkasten > Quarz-Lastkondensatoren: Rechnung, Auswahl, Platine, Merken, Sprache. Aufruf: python3 t152.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, re, faulthandler
faulthandler.dump_traceback_later(60, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt152"); shutil.rmtree("/tmp/cfgt152", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t152"; os.makedirs(OUT, exist_ok=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a))
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
app = QApplication([]); w = L.MainWindow(); w.resize(1400, 850); w.show(); app.processEvents(); m, v = w.model, w.view
best = lambda cl, cs: (lambda d: d["rows"][d["best"]][:2])(L.crystal_caps(cl, cs))
ok("20 pF, Streuung 5: 30 pF, 27 oder 33", L.crystal_caps(20, 5)["c"] == 30 and [r[:2] for r in L.crystal_caps(20, 5)["rows"]] == [(27, 27), (27, 33), (33, 33)])
ok("20/4 → 33, 16/4 → 22 (rechnerisch 24), 12,5/4 → 18", (best(20, 4), best(16, 4), best(12.5, 4)) == ((33, 33), (22, 22), (18, 18)), (best(20, 4), best(16, 4), best(12.5, 4)))
ok("Normwert genau getroffen: eine Zeile", L.crystal_caps(15, 4)["rows"] == [(22, 22, 15.0)])
ok("Grenzen", L.crystal_caps(5, 5) is None and L.crystal_caps(3, 5) is None and L.crystal_caps(5.5, 5)["rows"][0][0] == 1 and L.crystal_caps(200, 0)["c"] == 400)
ok("Rückrechnung überall, beste gleiche Kombination", all(abs(r[2] - (r[0] * r[1] / (r[0] + r[1]) + cs)) < 1e-9 and r[0] <= r[1] for cl in range(6, 60) for cs in (0, 2.5, 5) for r in L.crystal_caps(cl, cs)["rows"]))
w.open_crystal(); d = w._crystal; app.processEvents()
ok("7 Bauformen, Start 8 MHz", d.type.count() == 7 and d.freq_text() == "8 MHz" and d.freq.text() == "8", (d.type.count(), d.freq.text()))
d.cl.setValue(20); d.freq.setValue(3.579545); ok("Frequenztext", d.freq_text() == "3,579545 MHz", d.freq_text()); ok("Empfehlung markiert", d.choice() == (33, 33) and d.sketch.vals["ca"] == "33 pF")
d.grab().save(OUT + "/dialog_de.png")
m.reset(24, 18, 65, 50); v.refresh(); n = len(m.undo) if hasattr(m, "undo") and isinstance(m.undo, list) else None
d.place_btn.click(); app.processEvents(); cs = m.components
ok("Quarz und zwei Kondensatoren", [(c["type"], c["value"]) for c in cs] == [("crystal_hc49u_v", "3,579545 MHz"), ("cap", "33 pF"), ("cap", "33 pF")], [(c["type"], c["value"]) for c in cs])
ok("Bezeichner und Raster", [c["ref"] for c in cs] == ["Q1", "C1", "C2"] and all(abs(L.comp_pins(c)[1][0] - L.comp_pins(c)[0][0]) == 1 for c in cs[1:]))
allp = [p for c in cs for p in L.comp_pins(c)]; ok("Keine Pins übereinander", len(set(allp)) == 6)
v.fit(); app.processEvents(); w.grab().save(OUT + "/platine.png")
v.undo(); ok("Ein Rückgängig-Schritt", not m.components)
d.tree.setCurrentItem(d.tree.topLevelItem(1 if d.d["best"] != 1 else 0)); app.processEvents(); ok("Andere Zeile gilt", d.choice() == (27 + 0, 33) or d.choice() == d.d["rows"][1][:2]); ch = d.choice(); d.place_btn.click(); ok("Gewähltes Paar auf der Platine", [c["value"] for c in m.components[1:]] == [L.fmt_num(x, 1) + " pF" for x in ch] and ch[0] != ch[1])
d.cl.setValue(4); d.cs.setValue(5); ok("Nicht lösbar: Hinweis, Knopf aus", not d.place_btn.isEnabled() and "c0392b" in d.result.text() and d.tree.topLevelItemCount() == 0 and d.sketch.vals["ca"] == "")
d.type.setCurrentIndex(d.type.findData("crystal_kx38_h")); ok("Uhrenquarz: 32,768 kHz und 12,5 pF", d.freq_text() == "32,768 kHz" and d.cl.value() == 12.5)
d.cl.setValue(6); d.type.setCurrentIndex(d.type.findData("crystal_kx38_v")); ok("Gleiche Art: Eingaben bleiben", d.cl.value() == 6)
e = L.CrystalDialog(w); ok("Eingaben gemerkt", e.freq_text() == "32,768 kHz" and e.cl.value() == 6 and e.type.currentData() == "crystal_kx38_v")
d.reset_btn.click(); ok("Zurücksetzen", d.freq_text() == "8 MHz" and d.cl.value() == 16 and d.type.currentData() == "crystal_hc49u_v")
d.type.setCurrentIndex(d.type.findData("crystal_kx38_v")); ok("Wechsel nach Zurücksetzen", d.freq_text() == "32,768 kHz")
L.set_lang("en"); e = L.CrystalDialog(w); e.reset_btn.click(); e.show(); app.processEvents(); e.grab().save(OUT + "/dialog_en.png")
txt = " ".join([e.windowTitle(), e.result.text(), e.place_btn.text(), e.tree.topLevelItem(0).text(0)] + [e.tree.headerItem().text(i) for i in range(5)] + [x.text() for x in e.findChildren(L.QLabel)] + [e.cl.toolTip(), e.cs.toolTip(), e.type.itemText(0)])
ok("Englisch vollständig", not re.search(r"[äöüß]|Quarz|kapazit|Wähle|Nicht|Empfehl", txt.replace("Würth", "")), txt)
ok("keine Fehler", not errs); os._exit(0)
