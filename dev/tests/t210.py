"""Bandpass nach Zverev: k/q-Werte gegen Buchwerte, Buchbeispiele, Schaltung, Dialog, Formeln, Handbuch, DE/EN. Aufruf: python3 t210.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, math, itertools, faulthandler
faulthandler.dump_traceback_later(110, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt210"); shutil.rmtree("/tmp/cfgt210", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QPalette, QColor
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a)); OUT = sys.argv[3] if len(sys.argv) > 3 else None
app = QApplication([]); L.init_library()
near = lambda a, b, t=3e-4: all(abs(x - y) <= max(1.1e-4, t * abs(y)) for x, y in zip(a, b)) and len(a) == len(b)
# einzelne Stützwerte aus Abschnitt 6.10: (Antwort, n, Welligkeit, q0, Dämpfung, q1, qn, k …)
for fam, n, rp, q0, il, *kq in (("butterworth", 4, 0, None, 0, .7654, .7654, .8409, .5412, .8409), ("butterworth", 5, 0, None, 0, .618, .618, 1, .5559, .5559, 1),
        ("chebyshev", 4, .01, None, 0, 1.0457, 1.0457, .7369, .5413, .7369), ("chebyshev", 3, .01, None, 0, 1.1811, 1.1811, .6818, .6818), ("linph0.5", 5, 0, 6.159, 4.0, .7793, .7284, 1.6491, .9616, .5742, 1.0233),
        ("chebyshev", 4, .01, 11.901, 3.304, .7593, 2.3392, .8227, .5121, .7011), ("bessel", 4, 0, 5.024, 3.764, .4139, .5218, 1.6009, .6691, .8155), ("linph0.05", 6, 0, 8.128, 3.138, .6356, .3857, 1.8492, 1.0613, .5810, .8790, 1.6432)):
    loss, sols = L.zv_synth(fam, n, rp, q0)
    ok(f"Buchwert {fam} n={n} q0={q0}", any(near([a, b, *k], kq) for a, b, k in sols) and abs(loss - il) < .06, (loss, sols))
# jede Lösung muss wieder die Sollpole ergeben: charakteristisches Polynom der Koppelmatrix
bad = 0; cnt = 0
for (fam, _), n, q0 in itertools.product(L.ZV_FAMILIES, range(2, 9), (None, 400, 25)):
    if q0 and q0 < 1.15 * L.zv_q0_min(fam, n): continue
    want = L._poly_from_roots(L.zv_poles(fam, n)); sols = L.zv_synth(fam, n, .1, q0)[1]; cnt += len(sols); bad += not sols
    for q1, qn, k in sols:
        a = 1 / q0 if q0 else 0; dg = [1 / q1] + [a] * (n - 2) + [1 / qn]; p0, p1 = [1.0], [dg[0], 1.0]
        for i in range(1, n):
            q = L._poly_mul(p1, [dg[i], 1.0])
            for j, c in enumerate(p0): q[j] += c * k[i - 1] ** 2
            p0, p1 = p1, q
        bad += max(abs(x - y) / abs(y) for x, y in zip(p1, want)) > 1e-5
    bad += abs(-20 * math.log10(1) + 20 * math.log10(math.prod(abs(1j - p) for p in L.zv_poles(fam, n)) / math.sqrt(L._zv_peak(want)[1])) - 3.0103) > 2e-3
ok(f"{cnt} Lösungen ergeben die Sollkurve", not bad and cnt > 200, (bad, cnt))
# Buchbeispiele 6.8: 20 MHz (n = 5, lineare Phase, Qu 120) und 100 MHz (n = 4, Butterworth)
d = L.zv_design("linph0.5", 5, 0, 20e6, 1e6, 2.5e-6, 120 * 6.159 / 6, match="none", predist=True); ck = [c * 1e12 for c in d["Ck"]]
ok("Beispiel 20 MHz", sorted(round(x, 2) for x in ck) == sorted([2.09, 1.22, .73, 1.30]) and abs(d["cn"][0] * 1e12 - 25.3) < .05 and all(abs(x - y) < 15 for x, y in zip(sorted(d["r_t"]), [4570, 4890])), (ck, d["r_t"]))
d = L.zv_design("butterworth", 4, 0, 100e6, 10e6, .075e-6, 1e6, match="div"); ok("Beispiel 100 MHz", near([c * 1e12 for c in d["Ck"]], [2.840, 1.828, 2.840]) and abs(d["cn"][0] * 1e12 - 33.77) < .01, d["Ck"])
# Schaltung gegen Theorie auf allen Bändern
f, m2 = 0, 0
for (nm, a, b), cp, m, pd in itertools.product(L.ZV_BANDS, "CL", ("link", "div", "cs", "none"), (False, True)):
    f0, bw, l = L.zv_preset(a, b); d = L.zv_design("butterworth", 3, 0, f0, bw, l, 200, 50, cp, m, 0, 5e-12 if m == "div" else 0, pd)
    if d["err"]: f += 1; print(nm, cp, m, d["err"]); continue
    fm, b3, lo, hi, il = L.zv_analyze(d); f += abs(b3 / bw - 1) > .09 or abs(fm / f0 - 1) > .02 or pd and abs(il - d["loss"]) > .08
    s, g = L.zv_s21(d, f0); f += abs(s) ** 2 + g * g > 1 + 1e-9
    m2 += (L.zv_db(d, f0 / 1.5) > L.zv_db(d, f0 * 1.5)) != (cp == "C")
ok("160 Entwürfe: Breite, Mitte, Dämpfung", f == 0, f); ok("Flanken: C unten steiler, L oben steiler", m2 == 0, m2)
d = L.zv_design("bessel", 4, 0, 7e6, 4e4, 2e-6, 1e8, match="none"); q = [L.zv_delay(d, 7e6 + x * 1e4) for x in (-1, 0, 1)]; ok("Bessel: Laufzeit flach", max(q) / min(q) < 1.05, q)
ok("vorverzerrt zu schmal", L.zv_design("butterworth", 5, 0, 7e6, 5e4, 2e-6, 200, predist=True)["err"] == "q0"); ok("Endkreis zu verlustreich", L.zv_design("butterworth", 2, 0, 7e6, 3e4, 2e-6, 200)["err"] == "qend")
for lang in ("de", "en"):
    L.QSettings(*L.SETTINGS).remove("tools/zverev"); L.set_lang(lang); w = L.MainWindow(); w.resize(1200, 800); w.show(); w.open_zverev(); z = w._zverev; app.processEvents()
    ok(lang + ": Start 40 m", z.band.currentData() == "40 m" and z.d["err"] is None and abs(z.f0.value() - 7.0993) < 1e-3 and z.plot.shade == (7e6, 7.2e6), z.d)
    z.show_formulas(); app.processEvents(); t = z._formulas.text.toPlainText(); ok(lang + ": Formeln", all(x in t for x in ("ω0", "R_ext", "k12", ("1,4142" if lang == "de" else "1.4142"))) and ("Entnormieren" in t) == (lang == "de"), t[:300])
    if OUT: z.grab().save(f"{OUT}/{lang}_40m.png"); z._formulas.grab().save(f"{OUT}/{lang}_formeln.png")
    n_ok = 0
    for b, m, cp, n, pd in itertools.product(("160 m", "20 m", "10 m"), range(4), range(2), (2, 3, 8), (0, 1)):
        for x in (z.band, z.match, z.coupling, z.order): x.blockSignals(True)
        z.match.setCurrentIndex(m); z.coupling.setCurrentIndex(cp); z.order.setCurrentIndex(n - 2)
        for x in (z.band, z.match, z.coupling, z.order): x.blockSignals(False)
        z.predist.blockSignals(True); z.predist.setChecked(bool(pd)); z.predist.blockSignals(False)
        z.band.setCurrentIndex(z.band.findData(b)); z.recalc()
        n_ok += bool(z.result.text()) and (z.d["err"] is not None or z.tree.topLevelItemCount() >= n)
        if n == 8 and m == 1 and pd == 0: z.plot.grab(); z.sketch.grab()
    ok(lang + ": 144 Einstellungen", n_ok == 144, n_ok); z.predist.setChecked(False)
    z.reset_btn.click(); ok(lang + ": Zurücksetzen", z.band.currentData() == "40 m" and z.order.currentData() == 3.0 and abs(z.bw.value() - 300) < 1, (z.band.currentData(), z.bw.value()))
    z.plot.hover_x = 300; z.grab(); ok(lang + ": Ablesen", len(z.plot.readout(300)[1]) == 3)
    z.mat.setCurrentIndex(3); mat = z.mat.currentData(); z2 = L.ZverevDialog(w); ok(lang + ": Eingaben gemerkt", z2.mat.currentData() == mat, (mat, z2.mat.currentData()))
    z.f0.setValue(9); ok(lang + ": eigene Frequenz", z.band.currentData() == "" and z.plot.shade is None)
    z.reset_btn.click(); z.send_coil("toroid"); ok(lang + ": Ringkernrechner", abs(w._toroid.l_val.value() - z.d["l"] * 1e6) < .01 and w._toroid.core.currentData() == "T-50")
    if OUT and lang == "de":
        for nm, a in (("teiler", (1, 0, 5, 0)), ("spulen", (2, 1, 4, 0)), ("acht", (0, 0, 8, 0)), ("vorverzerrt", (0, 0, 5, 1))):
            z.match.setCurrentIndex(a[0]); z.coupling.setCurrentIndex(a[1]); z.order.setCurrentIndex(a[2] - 2); z.predist.setChecked(bool(a[3])); app.processEvents(); z.grab().save(f"{OUT}/{nm}.png")
        light = app.palette(); p = QPalette(); [p.setColor(r, QColor(c)) for r, c in ((QPalette.Window, "#2b2b2b"), (QPalette.Button, "#333333"), (QPalette.ButtonText, "#f0f0f0"), (QPalette.WindowText, "#f0f0f0"), (QPalette.Base, "#1e1e1e"), (QPalette.Text, "#f0f0f0"))]
        app.setPalette(p); app.processEvents(); z.grab().save(f"{OUT}/dunkel.png"); app.setPalette(light)
    w.show_manual("zverev"); app.processEvents(); ok(lang + ": Handbuch", "Zverev" in w._manual.text.toPlainText()); w._manual.reject(); z.close(); w.close()
ok("keine Fehler", not errs); os._exit(0)
