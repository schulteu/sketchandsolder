"""Drehko-Anpassung: Vorschläge aus der Bibliothek, Gegenrechnung, Setzen auf die Platine, Grenzen für L, DE/EN.
Aufruf: python3 t125.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, faulthandler, math
faulthandler.dump_traceback_later(60, exit=True)
os.environ["QT_QPA_PLATFORM"] = "offscreen"; sys.path.insert(0, sys.argv[1])
os.environ["XDG_CONFIG_HOME"] = "/tmp/cfg125"; shutil.rmtree("/tmp/cfg125", ignore_errors=True)
import SketchAndSolder as L
from PySide6.QtCore import Qt, QPoint
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t125"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n)
app = QApplication([]); L.set_lang("de"); w = L.MainWindow(); w.resize(1300, 900); w.show()
tr = L.lib_trimmers()
ok("Alle 20 Drehkondensatoren mit Bereich erkannt", len(tr) == 20 and (1.5, 5.0) in [x[1:] for x in tr] and (5.5, 65.0) in [x[1:] for x in tr])
# Gegenrechnung über viele Werte: Bereich genau getroffen, Cp >= 0, Cs > 0; nicht passende wirklich nicht lösbar
good = bad = 0; wrong = []
for f0 in (1.8e6, 7e6, 14e6, 28e6, 100e6):
    for bw in (1.01, 1.05, 1.2, 1.5):
        for l in (1e-7, 1e-6, 5e-6, 2e-5, 1e-4):
            for c0 in (0, 5, 10):
                fit, near = L.match_trimmers(tr, f0, f0 * bw, l, c0)
                if fit and near: wrong.append("near")
                for t, lo, hi, r in fit:
                    a, b = L.trim_range(lo, hi, r["cp"], r["cs"], c0); f = lambda c: 1 / (2 * math.pi * math.sqrt(l * c * 1e-12)); good += 1
                    if abs(f(a) / (f0 * bw) - 1) > 1e-6 or abs(f(b) / f0 - 1) > 1e-6 or r["cp"] < -1e-6 or r["cs"] <= 0: wrong.append((t[0], f0, bw, l, c0))
                for t, lo, hi in tr:
                    r = L.trim_calc(lo, hi, f0, f0 * bw, l, c0)
                    if r["err"] in ("l_small", "l_big"):
                        bad += 1
                        for lx, want in ((r["l_min"] * 1.001, None), (r["l_max"] * .999, None), (r["l_min"] * .99, "l_small"), (r["l_max"] * 1.01, "l_big")):
                            if L.trim_calc(lo, hi, f0, f0 * bw, lx, c0)["err"] != want: wrong.append((t[0], "Grenze", want, f0, bw, c0))
ok(f"Gegenrechnung ({good} passende, {bad} L-Grenzen)", good > 100 and bad > 100 and not wrong); print(wrong[:4])
ok("Zu grosses L wird gemeldet (vorher Cp negativ)", L.trim_calc(15, 500, 3.5e6, 3.8e6, 1e-3, 10)["err"] == "l_big")
w.open_trimmer(); d = w._trimmer
def val(fl, fh, l, c0): d.f_min.setValue(fl); d.f_max.setValue(fh); d.l_val.setValue(l); d.c0.setValue(c0); app.processEvents()
val(7, 7.2, 5, 5)
ok("Liste gefuellt, nach Cp sortiert, erster gewaehlt", d.lib_list.topLevelItemCount() == len(d.lib_fit) > 3 and [x[3]["cp"] for x in d.lib_fit] == sorted(x[3]["cp"] for x in d.lib_fit) and d.lib_place.isEnabled())
print([d.lib_list.topLevelItem(i).text(0) + " | " + d.lib_list.topLevelItem(i).text(1) + " | " + d.lib_list.topLevelItem(i).text(2) for i in range(d.lib_list.topLevelItemCount())])
d.lib_list.setCurrentItem(d.lib_list.topLevelItem(2)); pick = d._trimmer(); d.l_val.setValue(5.05); ok("Auswahl bleibt bei kleiner Aenderung", d._trimmer()[0][2] == pick[0][2]); d.l_val.setValue(5)
d.grab().save(f"{OUT}/dialog.png"); d.lib_take.click(); ok("Kapazitaet uebernommen", (d.cv_min.value(), d.cv_max.value()) == pick[1:] and d.res["ok"])
n = len(w.model.components); d.lib_place.click()
p = w.view.mapFromScene(20 * L.G, 12 * L.G); QTest.mouseMove(w.view.viewport(), p); QTest.mouseClick(w.view.viewport(), Qt.LeftButton, Qt.NoModifier, p); app.processEvents()
c = w.model.components[-1] if len(w.model.components) == n + 1 else {}
ok("Auf Platine gesetzt, Typ und Wert richtig", c.get("type") == pick[0][2] and c.get("value") == f"{L.fmt_num(pick[1])}–{L.fmt_num(pick[2])} pF"); print(c.get("ref"), c.get("value"))
val(7, 7.2, 0.1, 5); t = d.lib_head.text(); ok("Keiner passt: Hinweis mit L-Bereich, Knoepfe aus", not d.lib_fit and "Am nächsten" in t and not d.lib_place.isEnabled()); print(t)
val(3, 30, 5, 50); ok("Bereich zu gross: Hinweis", "zu groß" in d.lib_head.text()); val(9, 7, 5, 5); ok("Falsche Eingabe ohne Absturz", d.lib_head.text() == "" and not d.lib_fit)
d.reset_btn.click(); ok("Zuruecksetzen", d.f_max.value() == 3.8)
d0 = L.TrimmerDialog(); ok("Ohne Hauptfenster", not d0.lib_place.isEnabled() and d0.lib_take.isEnabled())
L.set_lang("en"); e = L.TrimmerDialog(w); e.show(); app.processEvents(); e.grab().save(f"{OUT}/dialog_en.png")
txt = [e.lib_head.text(), e.lib_note.text(), e.lib_take.text(), e.lib_place.text(), e.lib_list.headerItem().text(0), e.lib_list.topLevelItem(0).text(0)]; print(txt)
ok("Englisch", not any(x in " ".join(txt) for x in ("Dreh", "Biblio", "Platine", "Kapaz", "passt")))
sys.stdout.flush(); os._exit(0)
