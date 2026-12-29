"""Übertrager mit zwei Wicklungen im Ringkernrechner: Rechnung gegen Durchprobieren, Material fürs ganze Band, Anzeige, Ablegen, Merken, DE/EN.
Aufruf: python3 t348.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, math, re, itertools, faulthandler
faulthandler.dump_traceback_later(120, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt348"); shutil.rmtree("/tmp/cfgt348", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a)); OUT = sys.argv[3] if len(sys.argv) > 3 else None
app = QApplication([]); L.init_library(); L.QMessageBox.warning = staticmethod(lambda *a, **k: errs.append(a[2]))
r = L.toroid_trafo("FT50", 43, 200, 50, 3.5, .3); ok("200 auf 50 Ω, 3,5 MHz, FT50-43: 10 + 5", (r["n1"], r["n2"], r["swr"]) == (10, 5, 1) and abs(r["x1"] - 2 * math.pi * 3.5e6 * 440e-9 * 100) < 1e-6, r)
bad = []
for core, r1, r2, f in itertools.product(("FT23", "FT50", "FT114"), (12.5, 50, 200, 450, 3000), (12.5, 50, 200, 450, 3000), (.5, 3.5, 14)):
    r = L.toroid_trafo(core, 43, r1, r2, f, .3); al = L.ferrite_al(core, 43) * 1e-9; w = 2e6 * math.pi * f; need = lambda R: next(n for n in range(1, 9999) if w * al * n * n >= 4 * R * (1 - 1e-9)); a0, b0 = need(r1), need(r2)
    small = min(a0, b0); cost = lambda a, b: abs(math.log(b and r2 * (a / b) ** 2 / r1)) + .03 * ((b if r1 >= r2 else a) - (b0 if r1 >= r2 else a0))
    hi = small * int(1 + max(r1, r2) / min(r1, r2)) + 40; lim = lambda n0: range(n0, n0 + 13)
    best = min(cost(a, b) for a, b in (((a, b) for b in lim(b0) for a in {max(a0, math.floor(b * math.sqrt(r1 / r2)) + k) for k in (-1, 0, 1, 2)}) if r1 >= r2 else ((a, b) for a in lim(a0) for b in {max(b0, math.floor(a * math.sqrt(r2 / r1)) + k) for k in (-1, 0, 1, 2)})))
    if r["n1"] < a0 or r["n2"] < b0 or abs(cost(r["n1"], r["n2"]) - best) > 1e-9 or r["swr"] > 1.35: bad.append((core, r1, r2, f, r["n1"], r["n2"], a0, b0, best, r["swr"]))
    q = L.toroid_trafo(core, 43, r2, r1, f, .3)
    if (q["n1"], q["n2"]) != (r["n2"], r["n1"]): bad.append(("nicht symmetrisch", core, r1, r2, f))
ok("Bestes Windungspaar, beide X_L ≥ 4·R, symmetrisch", not bad, bad[:3])
sel = lambda cb, x: cb.setCurrentIndex(cb.findData(x))
for lang in ("de", "en"):
    L.QSettings(*L.SETTINGS).clear(); L.set_lang(lang); w = L.MainWindow(); w.resize(1200, 900); w.show(); w.model.reset(60, 40, 156, 105); w.open_toroid(); d = w._toroid; two = (d.wind, d.r1, d.r2, d.f_hi)
    ok(f"{lang}: Eisenpulver ohne neue Felder", not any(x.isVisible() for x in two) and d.l_val.isVisible() and d.band() == (7, 7))
    sel(d.kind, "ferrite"); d.f_val.setValue(3.5); app.processEvents(); txt = d.result.text(); lab = d.form.labelForField(d.f_val).text()
    ok(f"{lang}: Felder für zwei Wicklungen", all(x.isVisible() for x in two) and not d.l_val.isVisible() and lab == ("Niedrigste Frequenz" if lang == "de" else "Lowest frequency"), lab)
    ok(f"{lang}: 10 + 5 auf FT50-43", (d.r["n1"], d.r["n2"]) == (10, 5) and d.values()[2:4] == ("FT50", 43) and "<b>200 Ω</b>" in txt and "SWR 1" in txt, txt); ok(f"{lang}: Alternativen mit zwei Wicklungen", d.alt.topLevelItemCount() > 2 and all(" + " in d.alt.topLevelItem(i).text(3) for i in range(d.alt.topLevelItemCount())))
    if OUT: os.makedirs(OUT, exist_ok=True); d.resize(720, 760); app.processEvents(); d.grab().save(f"{OUT}/trafo_{lang}.png")
    d.f_val.setValue(20); d.f_hi.setValue(150); ok(f"{lang}: 20 bis 150 MHz: nur 61", d._band_mats() == [61] and d.mat.currentData() == 61, d._band_mats()); d.f_val.setValue(150); d.f_hi.setValue(20); ok(f"{lang}: Reihenfolge der Frequenzen egal", d.band() == (20, 150) and abs(d.r["x1"] / d.r["l1"] - 2 * math.pi * 20e-3) < 1e-9)
    d.f_val.setValue(1); d.f_hi.setValue(150); txt += d.result.text(); ok(f"{lang}: 1 bis 150 MHz: kein Material", not d._band_mats() and "1–150 MHz" in d.result.text() and "c0392b" in d.result.text(), d.result.text())
    d.f_val.setValue(3.5); d.f_hi.setValue(30); d.r1.setValue(2450); txt += d.result.text(); ok(f"{lang}: 49:1 schmalbandig gemeldet", ("schmalbandig" if lang == "de" else "narrowband") in d.result.text())
    d.r1.setValue(50); d.r2.setValue(200); sel(d.core_fe, "FT37"); w.model.components.clear(); d.place(); v = w.view; e = v.template
    ok(f"{lang}: Ablegen mit zwei Wicklungen", e[0] == "Ferritkern FT37 (2 Wicklungen, Übertrager)" and e[3]["windings"] == 2 and re.match(rf"FT37-43, {d.r['n1']} \+ {d.r['n2']} ", v.tpl_value) and d.r["n1"] * 2 == d.r["n2"], (e, v.tpl_value))
    c = v.make_comp(e, 20, 20, 0, value=v.tpl_value); ok(f"{lang}: vier Anschlüsse, Kennwerte zu Material 43", len(L.comp_pins(c)) == 4 and [x[2] for x in L.specs_of(c["type"], c["value"], c["p"])[1]][-1] == "350")
    want = d.alt.topLevelItem(0).data(0, L.Qt.UserRole); d._take_alt(d.alt.topLevelItem(0)); ok(f"{lang}: Alternative übernehmen", tuple(d.values()[2:4]) == tuple(want) and d.r["fits"])
    q = L.ToroidDialog(); ok(f"{lang}: Eingaben gemerkt", q.two() and q.r1.value() == 50 and q.r2.value() == 200 and q.values() == d.values() and q.result.text() == d.result.text()); q.close()
    for a, b, lo, hi, core, wire in itertools.product((.1, 1e5), (.1, 1e5), (.001, 1000), (.001, 1000), ("FT23", "FT240"), ("0.02", "5")): d.r1.setValue(a); d.r2.setValue(b); d.f_val.setValue(lo); d.f_hi.setValue(hi); sel(d.core_fe, core); d.wire.setEditText(wire); txt += d.result.text()
    ok(f"{lang}: Randwerte ohne Fehler", not errs, errs[:2]); sel(d.use, "choke"); ok(f"{lang}: Drossel: eine Wicklung, Induktivität", not d.two() and d.l_val.isVisible() and not d.wind.isVisible() and "n1" not in d.r)
    t = w.toroid_for_coil(); ok(f"{lang}: Übergabe: Eisenpulver, eine Wicklung", not d.two() and d.l_val.isVisible() and d.form.labelForField(d.f_val).text() == ("Betriebsfrequenz" if lang == "de" else "Operating frequency"))
    if lang == "en": rest = re.sub("<[^>]*>", "", txt) + str([d.wind.itemText(i) for i in (0, 1)]) + str([d.form.labelForField(x).text() for x in two]); ok("en: kein deutscher Rest", not re.search("[äöüß]|Windung|Wdg|Wicklung|Verlust|Bereich", rest), re.findall(".{20}(?:[äöüß]|Windung|Wdg|Wicklung|Verlust|Bereich).{20}", rest)[:4])
    w.confirm_discard = lambda *a, **k: True; w.close()
ok("keine Programmfehler", not errs, errs[:2]); os._exit(0)
