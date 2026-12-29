"""Vertikaler Antennendraht: Rechenkern gegen Lehrbuchwerte und NEC-2, Dialog, Kurven, Klick, Übergabe an LC-Anpassglied, Formeln, DE/EN. Aufruf: python3 t260.py <Testkopie> new [Bildordner [de|en]]"""
import sys, os, shutil, math, ast, time, faulthandler
faulthandler.dump_traceback_later(170, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt260" + "".join(sys.argv[4:])); shutil.rmtree("/tmp/cfgt260" + "".join(sys.argv[4:]), ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
from PySide6.QtTest import QTest
from PySide6.QtCore import Qt, QPoint
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a)); OUT = sys.argv[3] if len(sys.argv) > 3 else None
app = QApplication([]); L.init_library(); near = lambda a, b, t: abs(a - b) <= t * abs(b)
F = L.AW_C / 20 * 1e6; S = lambda h, **k: L.aw_solve(h, .001, F, **k)["z"]           # λ = 20 m, Ø 2 mm
z = L.aw_mutual(1, 5, 1e-5, 2 * math.pi / 20)[0]; ok("Halbwellendipol 73,1 + j42,5 Ω (Lehrbuch)", near(z.real, 73.13, .002) and near(z.imag, 42.54, .01), z)
# NEC-2 (nec2c 1.3.1), Draht 2 mm über idealer Erde, 101 Segmente: Höhe m → Z
for h, r, x in ((1, .9, -1078.9), (5, 39.7, 22.7), (7, 159.2, 401.9), (15, 56.5, 25.2)): z = S(h); ok(f"NEC h = {h} m", abs(z - complex(r, x)) < .03 * abs(complex(r, x)) + .3, z)
z = S(9.5); ok("NEC nahe λ/2: Betrag auf 5 %", near(abs(z), abs(2429.9 - 108.1j), .05), z)
z = S(9.5, c=1); ok("NEC Gegengewicht 1 m: zwischen den beiden Segmentlagen", 2300 < z.real < 2650 and -760 < z.imag < -200, z)
for h in (1, 3, 5, 7, 9, 12, 15): a, b = S(h), S(h, fine=60); ok(f"Unterteilung egal, h = {h} m", abs(a - b) < .035 * abs(a), (a, b))
z0, z1 = S(5), S(5, rg=10); ok("Erdwiderstand addiert sich am Fußpunkt", near((z1 - z0).real, 10, .001) and abs((z1 - z0).imag) < .01); e = L.aw_solve(5, .001, F, rg=10); ok("Wirkungsgrad", near(e["eta"], 1 - 10 / e["z"].real, .015), e["eta"])
xs, zs = L.aw_along(9.7, .001, F, c=1); m = min(zs, key=lambda v: v.real); ok("frei: Mitte niederohmig, Ende hochohmig", 60 < m.real < 110 and zs[0].real > 2000, (m, zs[0])); ok("Fußpunkt gleich wie Einzelrechnung", near(abs(zs[0]), abs(S(9.7, c=1)), .06), (zs[0], S(9.7, c=1)))
xs, zs = L.aw_along(9.7, .001, F); ok("Speisepunkt oben = Einzelrechnung", all(abs(S(9.7, pos=xs[i] / 9.7) - zs[i]) < .1 * abs(zs[i]) for i in (5, 12, 20)), [(S(9.7, pos=xs[i] / 9.7), zs[i]) for i in (5, 12, 20)])
ok("NEC Speisung in 1/6 der Höhe: 484 + j1056", abs(S(9.7, pos=4 / 24) - (484 + 1056j)) < 60, S(9.7, pos=4 / 24))
# Radials: NEC-2 mit 0,1-m-Segmenten, R geteilt durch den Fehler des mittleren Gewinns (1,058 bei 45°, 0,964 bei 90°)
R = lambda h, c, n, w, H=0, g=None, **k: L.aw_solve(h, .001, k.pop("f", F), c=c, rad=(n, w, H, g), **k)["z"]
for w_, r, x in ((90, 20 * .964, -34.1), (45, 50.2 * 1.058, 1.2)): z = R(4.8, 4.8, 4, w_); ok(f"NEC 4 Radials {w_}°", near(z.real, r, .04) and abs(z.imag - x) < 2, z)
z = R(5, 5, 1, 45); ok("NEC 1 Radial 45°", abs(z - (70 + 38.5j)) < 3, z)
v = [R(4.8, 4.8, 4, w_).real for w_ in range(10, 91, 10)]; ok("flacherer Winkel senkt R stetig", all(a > b for a, b in zip(v, v[1:])), v)
AV = (13, .005)
for a, b in (((5, 5, 4, 90, 1, AV), 27.4 - 48.8j), ((5, 5, 4, 90, 1, (1e12, 0)), 30.4 - 45.4j), ((5, 5, 3, 60, 3, AV), 51.3 - 32.4j)): z = R(*a, f=14.175e6); ok(f"NEC über Boden {a}", abs(z - b) < .1 * abs(b), z)
z = R(10.2, 10.2, 4, 90, .3, AV, f=7.1e6); ok("NEC 30 cm über Boden: 36 − j18", abs(z - (36 - 18j)) < 4, z)
ok("sehr hoch = freier Raum", abs(R(4.8, 4.8, 4, 45, 200, AV) - R(4.8, 4.8, 4, 45)) < .7); ok("Bodenfaktor", L.aw_ground(None, 7e6) == 0 and abs(L.aw_ground((1e12, 0), 7e6) - 1) < 1e-9 and .8 < abs(L.aw_ground(AV, 7e6)) < 1)
for a in ((5, 1, 4, 45, 1.5, AV), (9, 3, 3, 60, 4, AV), (3, 7, 16, 85, 1, AV)): x, y = R(*a), R(*a, fine=60); ok(f"Unterteilung egal {a[:5]}", abs(x - y) < .035 * abs(x), (x, y))
zw, rm, za = L.aw_line(5, .001, F); ok("Näherung λ/4", near(rm, 36.6, .01) and near(zw, 492.6, .01), (zw, rm)); zw, rm, za = L.aw_line(10, .001, F); ok("Näherung λ/2", near(rm, 99.5, .02) and near(za.real, zw * zw / rm, .02), (rm, za))
src = open(L.__file__, encoding="utf-8").read(); blk = src[src.index("AW_C = "):src.index("#  Werkzeugkasten > LM317-Rechner")].rsplit("# ---", 1)[0]
keys = {n.args[0].value for n in ast.walk(ast.parse(blk)) if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "T" and n.args and isinstance(n.args[0], ast.Constant)} | {x[0] for x in L.AntennaDialog.EXAMPLES}
ok(f"{len(keys)} Texte übersetzt", not [k for k in keys if k not in L.EN], [k for k in keys if k not in L.EN])
for lang in ([sys.argv[4]] if len(sys.argv) > 4 else ("de", "en")):
    L.QSettings(*L.SETTINGS).clear(); L.set_lang(lang); w = L.MainWindow(); w.resize(1200, 800); w.show(); w.open_antenna(); z = w._antenna; app.processEvents(); z.show_formulas()
    print("      Fenster", z.width(), z.height(), z.minimumSizeHint().width(), z.minimumSizeHint().height())
    for x, ex in enumerate(z.EXAMPLES):
        z.set_example(ex)
        for v in range(z.view.count()):
            t = time.time(); z.view.setCurrentIndex(v); t = time.time() - t; z.plot.hover_x = 250; app.processEvents()
            ok(f"{lang} {x}/{v}", t < 3 and len(z.plot.xs) > 5 and all(len(s[3]) == len(z.plot.xs) for s in z.plot.series) and z.plot.readout(250) and z.match_btn.isEnabled(), t)
            if OUT: z.grab().save(f"{OUT}/{lang}{x}{v}.png")
        if OUT: z._formulas.grab().save(f"{OUT}/{lang}{x}_f.png")
        z.send_match(); d = w._match.d; ok(f"{lang} {x}: Übergabe", abs(d["zl"] - z.v["z"]) < .1 and d["zs"] == 50 and near(d["f0"], z.v["f"], 1e-9) and not d["err"] and w._match.power.value() == 100 and w._match.isVisible(), d["zl"])
        ok(f"{lang} {x}: gleiche Bauteile", w._match._sol_text(d["elems"]).split(" ")[0] in z.result.text() and near(d["elems"][0]["value"], z.v["elems"][0]["value"], .05))
    z.set_example(z.EXAMPLES[0]); z.view.setCurrentIndex(0); app.processEvents(); g = z.plot._geo
    QTest.mouseClick(z.plot, Qt.LeftButton, Qt.NoModifier, QPoint(int(g[0] + g[2] / 2), 100)); ok(f"{lang}: Klick setzt Länge", 21 < z.length.value() < 24.5, z.length.value())
    z.view.setCurrentIndex(3); app.processEvents(); QTest.mouseClick(z.plot, Qt.LeftButton, Qt.NoModifier, QPoint(int(g[0] + g[2] / 2), 100)); ok(f"{lang}: Klick setzt Speisepunkt", 40 < z.pos.value() < 55, z.pos.value())
    z.view.setCurrentIndex(1); app.processEvents(); QTest.mouseClick(z.plot, Qt.LeftButton, Qt.NoModifier, QPoint(int(g[0] + g[2] / 2), 100)); ok(f"{lang}: Klick setzt Frequenz", 14 < z.f0.value() < 17 and z.band.currentData() == "", z.f0.value())
    z.set_example(z.EXAMPLES[1]); z.view.setCurrentIndex(4); app.processEvents(); QTest.mouseClick(z.plot, Qt.LeftButton, Qt.NoModifier, QPoint(int(g[0] + g[2] / 2), 100)); ok(f"{lang}: Klick setzt Winkel", 48 < z.ang.value() < 52, z.ang.value())
    z.view.setCurrentIndex(5); app.processEvents(); QTest.mouseClick(z.plot, Qt.LeftButton, Qt.NoModifier, QPoint(int(g[0] + g[2] / 2), 100)); ok(f"{lang}: Klick setzt Höhe", 9 < z.hgt.value() < 13 and z.v, z.hgt.value())
    z.hgt.setValue(1); app.processEvents(); ok(f"{lang}: Radials im Boden gemeldet", "c0392b" in z.result.text() and not z.match_btn.isEnabled() and z.v is None)
    if OUT: z.grab().save(f"{OUT}/{lang}_boden.png")
    z.ang.setValue(90); ok(f"{lang}: waagerecht geht wieder", z.v is not None and z.view.currentData() == "hgt"); z.soil.setCurrentIndex(z.soil.findData("free")); ok(f"{lang}: freier Raum ohne Höhe", not z.hgt.isEnabled() and z.view.currentData() == "len")
    z.cnt.setValue(1); z.ang.setValue(0); z.cnt.setValue(3); ok(f"{lang}: mehrere Radials ab 10°", z.ang.value() == 10 and z.v["rad"][1] == 10); z.set_example(z.EXAMPLES[4]); ok(f"{lang}: am Boden gesperrt", not z.ang.isEnabled() and not z.cnt.isEnabled() and z.rg.isEnabled())
    z2 = L.AntennaDialog(w); ok(f"{lang}: Eingaben gemerkt", z2.length.value() == z.length.value() and z2.f0.value() == z.f0.value())
    z.length.setValue(12); z.reset_btn.click(); ok(f"{lang}: zurückgesetzt", z.length.value() == 10 and z.f0.value() == 7.1 and z.pos.value() == 0)
    z.length.setValue(300); z.f0.setValue(30); ok(f"{lang}: zu lang gemeldet", "c0392b" in z.result.text() and not z.match_btn.isEnabled()); app.processEvents()
    for h, f, dia, ref, c, pos in ((.3, .1, 50, 0, 1, 0), (300, 1.8, 50, 0, 1, 95), (.3, 150, .1, 1, .1, 95), (1, 14, 2, 1, 40, 0), (80, 14, 2, 1, .1, 30), (.3, 150, 50, 1, .1, 50)):
        z.soil.setCurrentIndex(z.soil.findData('free')); z.f0.setValue(f); z.dia.setValue(dia); z.ref.setCurrentIndex(ref); z.cp.setValue(c); z.pos.setValue(pos); z.length.setValue(h); t = time.time()
        for v in range(7): z.view.setCurrentIndex(v); app.processEvents()
        t = time.time() - t; ok(f"{lang}: Randfall {h, f, dia, ref, c, pos}", z.v is not None and z.v["z"].real > 0 and 0 <= z.v["eta"] <= 1, z.result.text()); print(f"      {t:.1f} s", z.v and z.v["z"])
    ok(f"{lang}: Fenster nicht gewachsen", z.height() <= 860 and z.width() <= 1200, (z.width(), z.height()))
    if OUT: w.show_manual("antenna"); w._manual.resize(1000, 1100); app.processEvents(); w._manual.grab().save(f"{OUT}/{lang}_manual.png"); w._manual.hide()
    z.close()
L.QSettings(*L.SETTINGS).setValue("tools/antenna", '{"band": "20 m", "f0": 14.175, "length": 10, "dia": 2, "ref": "cp", "rg": 10, "cp": 1, "pos": 0, "power": 100, "qu": 200, "view": "len"}'); z = L.AntennaDialog(); ok("Eingaben aus 25zh werden gelesen", z.v is not None and z.cp.value() == 1 and z.length.value() == 10)
L.AntennaDialog().recalc(); ok("keine Fehler", not errs); os._exit(0)
