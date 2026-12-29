"""Rechner Mantelwellensperre: Impedanzmodell gegen Messwerte, Erwärmung, Vorschläge, Material 31, Dialog, Ablegen, Druck, Merken, DE/EN.
Aufruf: python3 t350.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, re, itertools, faulthandler
faulthandler.dump_traceback_later(120, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt350"); shutil.rmtree("/tmp/cfgt350", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
from PySide6.QtPrintSupport import QPrinter
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a)); OUT = sys.argv[3] if len(sys.argv) > 3 else None
app = QApplication([]); L.init_library(); L.QMessageBox.warning = staticmethod(lambda *a, **k: errs.append(a[2]))
z = lambda n, f, c="FT240", m=31, s=1: L.choke_z(c, m, n, s, f)
# K9YC, Choke Cookbook 2018, RG-400 auf FT240-31: MHz, Windungen von–bis, Rs kΩ von–bis
for f, a, b, lo, hi in ((1.9, 16, 18, 6, 10), (3.65, 13, 17, 5, 8), (7.1, 13, 15, 5, 6.5), (10.1, 12, 15, 5, 6.5), (14.2, 11, 14, 4.2, 5.5), (21.2, 10, 13, 3.8, 5), (28.8, 9, 11, 3.5, 4.4)):
    rs = [z(n, f).real / 1000 for n in range(a, b + 1)]; mean = sum(rs) / len(rs); ok(f"{f} MHz: Rs wie K9YC, höchstens 40 % daneben", lo * .6 <= mean <= hi * 1.4, mean)
pk = max((abs(z(18, f / 100)), f / 100) for f in range(110, 3000, 5)); ok("18 Windungen: Resonanz und Höchstwert wie IN3OTD (4 MHz, gut 10 kΩ)", 3.2 < pk[1] < 4.8 and 9e3 < pk[0] < 13e3, pk)
h = L.choke_heat("FT240", 31, 12, 1, 1, 4.7 * (1500 * 50) ** .5, 7.1, 7.1, 1, 1500); ok("Windom nach N6BV: 326 W in 5 kΩ bei 1500 W", 270 < h["loss"] < 380 and not h["ok"], h)
heat = lambda v, s=1, k=1, n=12: L.choke_heat("FT240", 31, n, k, s, v, 3.5, 30, .2, 100)["dt"]
ok("Mehr Spannung heißer, zwei Sperren kühler", heat(300) > heat(100) and heat(300, 2) < heat(300)); ok("Verlust höchstens die Sendeleistung", L.choke_heat("FT37", 61, 1, 1, 1, 5000, 1.8, 30, 1, 100)["loss"] <= 100)
ok("Eine Windung fast ohne Kapazität: Rs + jX aus µ", abs(z(1, 1).real - 2e-10 * 6.2832e6 * 12.7 * 463 * .5385) < .05, z(1, 1))
bad = []
for cb, (lo, hi) in itertools.product(("RG-58", "RG-174", "RG-213"), ((1.81, 29.7), (7, 7.2), (50, 52))):
    for c, m, k in itertools.product(L.FERRITE_CORES, L.CHOKE_MATS, (1, 3)):
        r = L.choke_calc(c, m, k, cb, lo, hi)
        if r and not (1 <= r["n"] <= r["n_max"] and r["fits"] and r["rs"] >= .96 * max(L.choke_calc(c, m, k, cb, lo, hi, n)["rs"] for n in range(1, r["n_max"] + 1)) and lo <= r["f"] <= hi + 1e-9): bad.append((cb, c, m, k))
    for want, volt in ((1000, 35), (5000, 332)):
        done, rows = L.choke_options(cb, lo, hi, want, volt, .2, 100)
        if len(rows) > 8 or done and any(r["rs"] * s < want or not q["ok"] or not r["fits"] for *_a, s, r, q in rows) or any(m == 77 and hi > 10 for _c, m, *_r in rows): bad.append((cb, lo, want))
ok("Automatik findet das Beste, Vorschläge halten das Ziel ein", not bad, bad[:5]); ok("Kern oder Kabel passt nicht: None", L.choke_calc("FT140", 31, 1, "RG-58", 7, 7) is None and L.choke_calc("FT37", 31, 1, "RG-213", 7, 7) is None)
ok("Material 31 überall: Kennwerte, Drossel im Ringkernrechner", any(r["typ"] == "2060" for r in L.ferrite_specs("FT240-31", {})[1]) and 31 in L.ferrite_for_freq(5, "choke") and 31 not in L.ferrite_for_freq(5, "wide") and L.toroid_trafo("FT240", 31, 50, 200, 3.5, .8, 1, (100, .2, 3.5, 30))["heat"]["dt"] > 0)
sel = lambda cb, x: cb.setCurrentIndex(cb.findData(x))
for lang in ("de", "en"):
    L.QSettings(*L.SETTINGS).clear(); L.set_lang(lang); w = L.MainWindow(); w.show(); w.model.reset(80, 60, 210, 160); w.open_choke(); d = w._choke; app.processEvents(); D = lang == "de"; txt = d.result.text()
    ok(f"{lang}: Erwärmung unter 1 K sichtbar", "< 1 K" in d.result.text() and "<br>" in d.result.text()); ok(f"{lang}: Vorgabe FT240-31, 80–10 m", d.r["n"] == 11 and "FT240-31" in txt and ("11 Windungen" if D else "11 turns") in txt and d.band.currentData() == "80-10" and d.alt.topLevelItemCount() >= 3, txt)
    if OUT: os.makedirs(OUT, exist_ok=True); d.grab().save(f"{OUT}/sperre_{lang}.png")
    it = next(d.alt.topLevelItem(i) for i in range(8) if d.alt.topLevelItem(i).data(0, L.Qt.UserRole) == ("FT240", 31, 1, 2)); d._take_alt(it); txt += d.result.text()
    ok(f"{lang}: Vorschlag übernehmen, Ziel erreicht", d.series.currentData() == 2 and "✓" in d.result.text().split("<br>")[1], d.result.text()); fp = d.circuit_parts(); ok(f"{lang}: zwei Kerne mit zwei Wicklungen", [p[0] for p in fp.parts] == ["L1", "L2"] and all(p[1][3]["windings"] == 2 and p[1][3]["da"] == 610 and p[2].startswith("FT240-31, 11 ") for p in fp.parts), fp.parts)
    d.place_all(); ok(f"{lang}: auf die Platine gelegt", len(w.model.components) == 2 and "L1 = " in d.result.text(), d.result.text()); d.place_all(); ok(f"{lang}: zweimal legen, Zuordnung nur einmal im Text", d.result.text().count("L1 = ") == 1)
    if OUT: d.grab().save(f"{OUT}/sperre_zwei_{lang}.png")
    f = f"{OUT or '/tmp/cfgt350'}/plan_{lang}.pdf"; p = QPrinter(QPrinter.HighResolution); p.setOutputFormat(QPrinter.PdfFormat); p.setOutputFileName(f); L.paint_schematic(p, d); del p; ok(f"{lang}: Schaltplan gedruckt", os.path.getsize(f) > 5000)
    if OUT:
        import pymupdf; pymupdf.open(f)[0].get_pixmap(dpi=90).save(f"{OUT}/plan_{lang}.png")
    q = L.ChokeDialog(); ok(f"{lang}: Eingaben gemerkt", q.series.currentData() == 2 and q.r == d.r and not q.place_btn.isEnabled()); q.close()
    sel(d.band, "40 m"); ok(f"{lang}: Band trägt Frequenzen ein", d.limits() == (7.0, 7.2)); d.hi.setValue(5); ok(f"{lang}: Frequenz von Hand, Reihenfolge egal", d.band.currentData() == "" and d.limits() == (5.0, 7.0))
    d.turns.setValue(30); txt += d.result.text(); ok(f"{lang}: zu viele Windungen gesperrt", ("✗ Passt nicht" if D else "✗ Does not fit") in d.result.text() and not d.place_btn.isEnabled() and not d.print_btn.isEnabled() and d.circuit_parts() is None)
    d.turns.setValue(0); sel(d.core, "FT140"); txt += d.result.text(); ok(f"{lang}: Kern in Material 31 nicht lieferbar", d.r is None and "FT140" in d.result.text()); sel(d.core, "FT37"); sel(d.cable, "RG-213"); txt += d.result.text(); ok(f"{lang}: Kabel zu dick", "RG-213" in d.result.text() and d.r is None)
    sel(d.core, "FT240"); sel(d.cable, "RG-174"); d.power.setValue(1000); sel(d.mode, "fm"); sel(d.load, "strong"); sel(d.series, 1); txt += d.result.text(); ok(f"{lang}: 1 kW am Windom: Kern zu heiß, Kabel überlastet", ("zu heiß" if D else "too hot") in d.result.text() and ("Dauerleistung" if D else "continuous power") in d.result.text(), d.result.text())
    if OUT: d.grab().save(f"{OUT}/sperre_heiss_{lang}.png")
    for m, c, cb, b, p, s in itertools.product(L.CHOKE_MATS, ("FT23", "FT240"), ("RG-174", "RG-213"), ("160-10", "10 m"), (1, 5000), ((1, "sym"), (3, "strong"))): s, ld = s; L.apply_tool_state(d._state_widgets(), {"mat": m, "core": c, "cable": cb, "power": p, "series": s, "load": ld}); sel(d.band, b); d.recalc(); txt += d.result.text() + d.alt_head.text(); app.processEvents()
    d.lo.setValue(60); d.hi.setValue(60); d.want.setValue(50); txt += d.result.text() + d.alt_head.text(); d.lo.setValue(.5); app.processEvents(); d.grab(); ok(f"{lang}: Randwerte ohne Fehler", not errs, errs[:2])
    d.reset_btn.click(); ok(f"{lang}: Zurücksetzen", d.r["n"] == 11 and d.limits() == (3.5, 29.7)); d.help_btn.click(); ok(f"{lang}: Hilfe", w._manual.current == "choke")
    if lang == "en":
        rest = re.sub("<[^>]*>", "", txt) + str([c.itemText(i) for c in d.findChildren(L.QComboBox) for i in range(c.count())] + [x.text() for x in d.findChildren(L.QLabel)] + [x.toolTip() for x in d.findChildren(L.QWidget)] + [d.alt.headerItem().text(i) for i in range(6)])
        ok("en: kein deutscher Rest", not re.search("[äöüß]|Kern|Wdg|Windung|Sperre|Kabel|Leistung|Mittel", rest), re.findall(".{20}(?:[äöüß]|Kern|Wdg|Windung|Sperre|Kabel|Leistung|Mittel).{20}", rest)[:4])
    w.confirm_discard = lambda *a, **k: True; w.close()
ok("keine Programmfehler", not errs, errs[:2]); os._exit(0)
