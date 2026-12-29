"""LC-Anpassglied: Anpassung aller Lösungen, Vergleichswerte, Belastung, Dialog, Platine, Formeln, DE/EN. Aufruf: python3 t240.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, re, math, itertools, ast, faulthandler
faulthandler.dump_traceback_later(110, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt240"); shutil.rmtree("/tmp/cfgt240", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QPointF
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a)); OUT = sys.argv[3] if len(sys.argv) > 3 else None
app = QApplication([]); L.init_library(); L.QMessageBox.information = staticmethod(lambda *a, **k: None)
ser, par = lambda r, x=0: L.mn_end("ser", r, x), lambda r, c: L.mn_end("par", r, c * 1e-12)
near = lambda a, b, t=.005: abs(a / b - 1) < t
# Vergleich mit Handrechnung: 50 Ω → 200 Ω bei 10 MHz: Q = √3, XL = 86,6 Ω, XC = 115,5 Ω
d = L.mn_design("l", 10e6, ser(50), ser(200), 3, 0); e = d["elems"]
ok("50 auf 200 Ω: zwei Lösungen, Tiefpass zuerst", [L.mn_class(s[1])[0] for s in d["sols"]] == [0, 1] and near(e[0]["value"], 86.6025 / (2e7 * math.pi)) and near(e[1]["value"], 1 / (2e7 * math.pi * 115.470)), d["sols"])
# unabhängige Kontrolle: eigene Zweipolrechnung statt mn_walk
def zin(elems, z, f):
    for x in reversed(elems):
        y = 2j * math.pi * f * x["value"] if x["kind"] == "L" else 1 / (2j * math.pi * f * x["value"]); z = z + y if x["pos"] == "ser" else z * y / (z + y)
    return z
EX = [ser(50), ser(25, -40), ser(200, 90), ser(5, -300), ser(2500), ser(12, 60), par(500, 30), par(3300, 2), par(50, 400)]
bad = []; cnt = {}; nosol = 0
for a, b, f in itertools.product(EX, EX, (1.9e6, 7.1e6, 28.5e6)):
    zs, zl = L.mn_z(a, f, f), L.mn_z(b, f, f)
    for topo, q in itertools.product(("l", "pi_lp", "t_lp", "t_hp"), (1, 5, 30)):
        d = L.mn_design(topo, f, a, b, q, 0)
        if d["err"]: nosol += d["err"] == "q"; ok("Q-Grenze", q < d["q_min"]) if d["err"] == "q" and q >= d["q_min"] else None; continue
        for els in ([s[1] for s in d["sols"]] if topo == "l" else [d["elems"]]):
            z = zin(els, zl, f); cnt[topo] = cnt.get(topo, 0) + 1
            if abs(z - zs.conjugate()) > 2e-3 * abs(zs) * (1 if topo == "l" else q) or min(x["value"] for x in els) <= 0: bad.append((topo, q, zs, zl, z, els))
        if topo == "l" and not 1 <= len(d["sols"]) <= 4: bad.append(("Anzahl", zs, zl))
        if L.mn_db(d, f) > 1e-3: bad.append(("Dämpfung", topo, zs, zl, L.mn_db(d, f)))
ok(f"Z_in = Z_S* bei {cnt}, {nosol}-mal Q zu klein", not bad, (len(bad), bad[:2]))
ok("Grundform Pi, T", [[x["pos"] + x["kind"] for x in L.mn_design(t, 7e6, ser(50), ser(200), 4, 0)["elems"]] for t in ("pi_lp", "t_lp", "t_hp")] == [["shC", "serL", "shC"], ["serL", "shC", "serL"], ["serC", "shL", "serC"]])
ok("keine Anpassung nötig", L.mn_design("l", 7e6, ser(50), ser(50), 3, 200)["err"] == "fits")
ok("nur Blindanteil: ein Bauteil", [x["kind"] for x in L.mn_design("l", 7e6, ser(50), ser(50, -40), 3, 200)["elems"]] == ["L"])
# Leistungsbilanz und Belastung: 100 W an 2500 Ω → 707 V Spitze am Querkondensator
d = L.mn_design("l", 14e6, ser(50), ser(2500), 3, 0); s = L.mn_stress(d, 100); ok("Belastung 707 V, 1,41 A", near(s[1][0], 707.1) and near(s[0][1], math.sqrt(2)), s)
d = L.mn_design("l", 14e6, ser(50), ser(2500), 3, 200); s = L.mn_stress(d, 100); r = 2 * math.pi * 14e6 * d["elems"][0]["value"] / 200; u, i, _ = L.mn_walk(d["elems"], 2500, 14e6, 14e6, 200)
ok("Verlust = I²R der Spule", near(100 * 10 ** (-L.mn_db(d, 14e6) / 10) + s[0][1] ** 2 * r, 100 * (1 - ((L.mn_swr(d, 14e6) - 1) / (L.mn_swr(d, 14e6) + 1)) ** 2), 1e-6))
ok("SWR ohne Glied 50/200 = 4", near(L.mn_swr(L.mn_design("l", 7e6, ser(50), ser(200), 3, 200), 7e6, []), 4))
b, m = L.mn_flux("T-44-2, 15 Wdg.", 25 * math.sqrt(2), 7e6); da, di, h = L.AMIDON_CORES["T-44"]; ok("Flussdichte (Amidon-Beispiel 40,3 G bei 0,133 cm²)", near(b * (da - di) / 2 * h / 100 / .133, 40.3, .002) and near(m, 57), (b, m))
rg = L.mn_range(d, 2); ok("Bandgrenzen haben SWR 2", all(near(L.mn_swr(d, x), 2, 1e-3) for x in rg), rg)
# alle Texte des neuen Teils übersetzt
src = open(L.__file__, encoding="utf-8").read(); blk = src[src.index("MN_TOPO = "):src.index("#  Werkzeugkasten > LM317-Rechner")]
keys = {n.args[0].value for n in ast.walk(ast.parse(blk.rsplit("# ---", 1)[0])) if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "T" and n.args and isinstance(n.args[0], ast.Constant)} | {t for _k, t in L.MN_TOPO} | {x[0] for x in L.MatchDialog.EXAMPLES} | {"Tiefpass", "Hochpass", "Zwei Spulen", "Zwei Kondensatoren"}
ok(f"{len(keys)} Texte übersetzt", not [k for k in keys if k not in L.EN], [k for k in keys if k not in L.EN])
for lang in ("de", "en"):
    L.QSettings(*L.SETTINGS).clear(); L.set_lang(lang); w = L.MainWindow(); w.resize(1200, 800); w.show(); w.open_match(); z = w._match; app.processEvents(); z.show_formulas()
    if OUT: z.grab().save(f"{OUT}/{lang}_start.png")
    print("      Fenster", z.width(), z.height(), z.minimumSizeHint().width(), z.minimumSizeHint().height()); print("     ", z.result.text())
    ok(f"{lang}: Start mit mehreren Lösungen", z.sol.count() >= 2 and z.sol.isEnabled() and z.tree.topLevelItemCount() == 2 and L.T("4. Bauteile") in z._formulas.text.toPlainText())
    z.sol.setCurrentIndex(1); k = z.sol.currentData(); z.power.setValue(20); ok(f"{lang}: Lösung bleibt", z.sol.currentData() == k and z.sol.currentIndex() == 1)
    z2 = L.MatchDialog(w); ok(f"{lang}: Eingaben gemerkt", z2.sol.currentData() == k and z2.power.value() == 20 and z2.load[2].value() == -40)
    for t in ("l", "pi_lp", "t_lp", "t_hp"):
        for x in range(4):
            z.set_example(z.EXAMPLES[x]); z.topo.setCurrentIndex(z.topo.findData(t)); z.q_val.setValue(9)
            for v in (0, 1): z.view.setCurrentIndex(v); z.span.setCurrentIndex(2 * v); app.processEvents()
            n0 = len(w.model.components); z.place_btn.click(); cs = w.model.components[n0:]
            ok(f"{lang} {t} {x}: gelegt", not z.d["err"] and len(cs) >= len(z.d["elems"]) and all(w.model.pins_inside(c) for c in cs) and all(e["name"] in z.placed.text() for e in z.d["elems"]), (z.d["err"], [c["value"] for c in cs], z.placed.text()))
            if OUT and lang == "de": z.grab().save(f"{OUT}/{t}{x}.png"); z._formulas.grab().save(f"{OUT}/{t}{x}_f.png"); print("     ", [c["value"] for c in cs])
            w.act_undo.trigger(); ok(f"{lang} {t} {x}: rückgängig", len(w.model.components) == n0) if len(w.model.components) != n0 else None
    z.trim.setChecked(True); z.place_btn.click(); ok(f"{lang}: Trimmer", "–" in " ".join(c["value"] for c in w.model.components)); w.act_undo.trigger()
    z.coil.setCurrentIndex(0); ok(f"{lang}: Luftspule", all(not v.startswith("T-") for _n, _t, v in z._fp.parts))
    z.q_val.setValue(.1); ok(f"{lang}: Q zu klein gemeldet", "c0392b" in z.result.text() and not z.place_btn.isEnabled())
    z.reset_btn.click(); ok(f"{lang}: zurückgesetzt", z.sol.currentIndex() == 0 and z.topo.currentData() == "l" and z.power.value() == 5 and z.band.currentData() == "40 m")
    z.f0.setValue(7.05); a = z.band.currentData(); z.f0.setValue(9); ok(f"{lang}: Bandvorwahl", a == "40 m" and z.band.currentData() == ""); z.band.setCurrentIndex(z.band.findData("20 m")); ok(f"{lang}: Band stellt f", near(z.f0.value(), 14.175))
    z.coil.setCurrentIndex(z.coil.findData("T-37")); z.power.setValue(500); ok(f"{lang}: Kernwarnung", ("Gauß" if lang == "de" else "gauss") in z.result.text(), z.result.text())
    z.view.setCurrentIndex(0); z.swr_plot.hover_x = 300; z.swr_plot.repaint(); ok(f"{lang}: Ablesen", len(z.swr_plot.readout(300)[1]) == 3)
    app.processEvents(); ok(f"{lang}: Fenster nicht gewachsen", z.height() <= 860, z.height())
    if OUT: z.grab().save(f"{OUT}/{lang}_warn.png"); w.show_manual("matching"); w._manual.resize(1000, 900); app.processEvents(); w._manual.grab().save(f"{OUT}/{lang}_manual.png"); w._manual.hide()
    z.to_toroid.click(); ok(f"{lang}: an Ringkernrechner", near(w._toroid.l_val.value(), next(e for e in z.d["elems"] if e["kind"] == "L")["value"] * 1e6, .01)); z.to_air.click(); ok(f"{lang}: an Luftspulenrechner", near(w._aircoil.l_val.value(), next(e for e in z.d["elems"] if e["kind"] == "L")["value"] * 1e6, .01))
    z.load[1].setValue(50); z.load[2].setValue(0); ok(f"{lang}: passt schon", not z.place_btn.isEnabled() and z.tree.topLevelItemCount() == 0 and not z.to_air.isEnabled())
    if OUT: z.grab().save(f"{OUT}/{lang}_fits.png")
    z.close()
L.MatchDialog().recalc(); ok("keine Fehler", not errs); os._exit(0)
