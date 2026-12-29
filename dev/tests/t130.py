"""Drehko-Anpassung: Drehko, Cp und Cs mit Normwerten gemeinsam auf die Platine legen. Aufruf: python3 t130.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, faulthandler, math
faulthandler.dump_traceback_later(60, exit=True)
os.environ["QT_QPA_PLATFORM"] = "offscreen"; sys.path.insert(0, sys.argv[1])
os.environ["XDG_CONFIG_HOME"] = "/tmp/cfg130"; shutil.rmtree("/tmp/cfg130", ignore_errors=True)
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QMessageBox
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t130"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n)
QMessageBox.information = staticmethod(lambda *a, **k: print("Meldung:", a[2]))
app = QApplication([]); L.set_lang("de"); w = L.MainWindow(); w.resize(1300, 900); w.show(); m = w.model
e12 = lambda c: abs(L.e12_near(c) / c - 1) < 1e-6 and c >= 1
vs = [1 * 1.013 ** i for i in range(800)]; ps = [L.e12_parallel(v) for v in vs]
ok("E12: 1 oder 2 Normwerte, ab 10 pF hoechstens 2 % daneben", all(len(p) in (1, 2) and all(map(e12, p)) for p in ps) and max(abs(sum(p) / v - 1) for v, p in zip(vs, ps) if v >= 10) < .02)
print("groesste Abweichung ab 10 pF: %.2f %%" % (100 * max(abs(sum(p) / v - 1) for v, p in zip(vs, ps) if v >= 10)))
w.open_trimmer(); d = w._trimmer
def val(fl, fh, l, c0): d.f_min.setValue(fl); d.f_max.setValue(fh); d.l_val.setValue(l); d.c0.setValue(c0); app.processEvents()
val(7, 7.2, 5, 5)
k = next(i for i, x in enumerate(d.lib_fit) if "Ø 5 mm 4–20" in x[0][0]); d.lib_list.setCurrentItem(d.lib_list.topLevelItem(k)); r = d.lib_fit[k][3]
cps, css = L.trim_parts(r); print(d.lib_plan.text()); print("exakt", r["cp"], r["cs"])
f = [1 / (2 * math.pi * math.sqrt(5e-6 * c * 1e-12)) for c in L.trim_range(4, 20, sum(cps), sum(css), 5)]
ok("Bereich mit Normwerten hoechstens 1 % daneben", abs(f[1] / 7e6 - 1) < .01 and abs(f[0] / 7.2e6 - 1) < .01 and L.fmt_f(f[1]) in d.lib_plan.text())
n = len(m.components); h = m.hi; d.lib_all.click(); new = m.components[n:]
ok("Drehko, Cp und Cs gesetzt", [c["type"] for c in new] == [d.lib_fit[k][0][2]] + ["cap"] * len(cps + css) and [c["value"] for c in new[1:]] == [L.fmt_c(c * 1e-12) for c in cps + css] and new[0]["value"] == "4–20 pF")
ok("Kleinstes Raster, auf der Platine, Bezeichner genannt", all(c["p"]["span"] == 1 for c in new[1:]) and all(m.pins_inside(c) for c in new) and all(c["ref"] in d.lib_plan.text() for c in new)); print(d.lib_plan.text().split("\n")[-1])
pins = [p for c in new for p in L.comp_pins(c)]; ok("Keine Pins doppelt belegt", len(pins) == len(set(map(tuple, pins))))
app.processEvents(); d.grab().save(f"{OUT}/dialog.png"); w.grab().save(f"{OUT}/platine.png")
w.view.undo() if hasattr(w.view, "undo") else w.undo(); ok("Ein Schritt rueckgaengig", len(w.model.components) == n)
# Cs entfaellt
fl = 7e6; lo, hi, c0 = 3, 10, 5; ct = lambda fr, l: 1e12 / ((2 * math.pi * fr) ** 2 * l)
lm = L.trim_calc(lo, hi, 7e6, 7.2e6, 1e-6, c0)["l_min"]; r = L.trim_calc(lo, hi, 7e6, 7.2e6, lm * 1.001, c0)
ok("Cs entfaellt bei kleinstem L", r["ok"] and L.trim_parts(r)[1] == [])
r = L.trim_calc(lo, hi, 7e6, 7.2e6, r["l_max"] * .9999, c0); ok("Cp entfaellt bei groesstem L", r["ok"] and L.trim_parts(r)[0] == [])
val(7, 7.2, 5, 5); w.model.reset(4, 4, 10.16, 10.16); d.lib_all.click(); ok("Kein Platz: ohne Absturz, keine Zuordnung", "Auf der Platine:" not in d.lib_plan.text())
worst = max((abs(1 / (2 * math.pi * math.sqrt(l * c * 1e-12)) / f - 1), x[0][0], l) for l in (2e-6, 5e-6, 1e-5, 2e-5) for x in L.match_trimmers(L.lib_trimmers(), 7e6, 7.2e6, l, 5)[0]
            for a, b in [L.trim_parts(x[3])] for c, f in zip(L.trim_range(x[1], x[2], sum(a), sum(b) or None, 5), (7.2e6, 7e6)))
print("schlechteste Frequenzabweichung mit Normwerten:", worst); ok("Frequenz mit Normwerten ueberall < 1,5 %", worst[0] < .015)
val(7, 7.2, 0.1, 5); ok("Keiner passt: Knopf aus", not d.lib_all.isEnabled() and d.lib_plan.text() == "")
L.set_lang("en"); e = L.TrimmerDialog(w); e.show(); app.processEvents(); e.f_max.setValue(3.7); e.l_val.setValue(12); e.f_min.setValue(3.5); e.c0.setValue(10); app.processEvents(); e.grab().save(f"{OUT}/dialog_en.png"); print(e.lib_plan.text(), "|", e.lib_all.text())
ok("Englisch", "standard values" in e.lib_plan.text() and "Drehko" not in e.lib_all.text() + e.lib_plan.text())
sys.stdout.flush(); os._exit(0)
