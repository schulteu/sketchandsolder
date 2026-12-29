"""Ringkernrechner mit Ferritkernen: Materialwahl nach Verwendung, Rechnung, Alternativen, Merken, Ablegen, Übergabe aus anderen Rechnern, DE/EN.
Aufruf: python3 t347.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, math, json, re, itertools, faulthandler
faulthandler.dump_traceback_later(120, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt347"); shutil.rmtree("/tmp/cfgt347", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a)); OUT = sys.argv[3] if len(sys.argv) > 3 else None
app = QApplication([]); L.init_library(); L.QMessageBox.warning = staticmethod(lambda *a, **k: errs.append(a[2]))
r = L.toroid_calc(20000, "FT37", 43, .3, True); ok("20 µH auf FT37-43: 8 Windungen, 22,4 µH", r["n"] == 8 and abs(r["l_real"] - 22400) < 1e-6, r)
ok("Mindestwert wird nie unterschritten, Resonanz rundet", all(L.toroid_calc(x, "FT50", 61, .3, True)["l_real"] >= x - 1e-6 for x in range(50, 90000, 777)) and L.toroid_calc(68 * 10.2 ** 2, "FT50", 61, .3)["n"] == 10 and L.toroid_calc(68 * 10.2 ** 2, "FT50", 61, .3, True)["n"] == 11)
ok("Material nach Verwendung", L.ferrite_for_freq(7, "wide")[0] == 43 and L.ferrite_for_freq(30, "wide")[0] == 61 and 43 not in L.ferrite_for_freq(7, "res") and set(L.ferrite_for_freq(7, "res")) == {61} and 43 in L.ferrite_for_freq(100, "choke") and not L.ferrite_for_freq(5000.1, "wide"), [L.ferrite_for_freq(f, "wide") for f in (7, 30)])
ok("Bereiche gültig, 75 ohne Angabe", all(x is None or 0 < x[0] < x[1] for v in L.FERRITE_MATERIALS.values() for x in v[1:]) and L.ferrite_range(75, "wide") is None)
ok("AL 43 aus der neueren Liste wie im Verstärker-Rechner", all(L.ferrite_al(k[:-3], 43) == v[3] for k, v in L.AMP_FERRITE.items()) and L.ferrite_al("FT140", 61) == 140 and L.ferrite_al("FT150", 43) is None)
ok("Eisenpulver rechnet wie bisher", L.toroid_calc(7200, "T-80", 6, .5)["n"] == 40 and L.toroid_alternatives(100000, 7, .5, "T-37", 2) and all(c.startswith("T-") for c, _m, _r in L.toroid_alternatives(100000, 7, .5, "T-37", 2)))
L.QSettings(*L.SETTINGS).setValue("tools/ringkern", json.dumps({"l": 33, "l_unit": 1e3, "f": 14, "core": "T-68", "wire": "0,35", "mat": 6, "mat_manual": True}))
sel = lambda cb, x: cb.setCurrentIndex(cb.findData(x)); d = L.ToroidDialog(); ok("Alte gemerkte Eingaben", (d.kind.currentData(), d.l_val.value(), d.core.currentData(), d.mat.currentData()) == ("iron", 33, "T-68", 6)); d.close()
for lang in ("de", "en"):
    L.QSettings(*L.SETTINGS).clear(); L.set_lang(lang); w = L.MainWindow(); w.resize(1200, 900); w.show(); w.model.reset(60, 40, 156, 105); w.open_toroid(); d = w._toroid; app.processEvents()
    ok(f"{lang}: Vorgabe Eisenpulver, Ferritfelder verborgen", not d.ferrite() and d.core.isVisible() and not d.core_fe.isVisible() and not d.use.isVisible() and d.mat.currentData() in L.AMIDON_MATERIALS); iron = d.result.text()
    sel(d.kind, "ferrite"); sel(d.wind, 1); app.processEvents(); txt = d.result.text(); ok(f"{lang}: Ferrit: FT50-43, Felder sichtbar", d.values()[2:4] == ("FT50", 43) and d.core_fe.isVisible() and d.use.isVisible() and not d.core.isVisible() and d.r["l_real"] >= 1e4 and "±20 %" in txt, d.values())
    ok(f"{lang}: Verlusthinweis über 1 MHz", ("steigen die Verluste" if lang == "de" else "the losses in mix 43") in txt, txt); ok(f"{lang}: Alternativen nur Ferrit und passend", d.alt.topLevelItemCount() > 2 and all(d.alt.topLevelItem(i).text(0).startswith("FT") for i in range(d.alt.topLevelItemCount())))
    if OUT: os.makedirs(OUT, exist_ok=True); d.grab().save(f"{OUT}/ferrit_{lang}.png")
    sel(d.use, "res"); ok(f"{lang}: Schwingkreis bei 7 MHz: Material 61", d.mat.currentData() == 61 and "c0392b" not in d.result.text().split("Drahtl")[0] or not d.r["fits"], d.result.text()); txt += d.result.text()
    sel(d.use, "wide"); d.f_val.setValue(30); ok(f"{lang}: 30 MHz: Material folgt", d.mat.currentData() == 61); sel(d.core_fe, "FT87"); ok(f"{lang}: FT87 nur in den Materialien des Herstellers", {d.mat.itemData(i) for i in range(d.mat.count())} == {31, 43, 61, 67, 75, 77} and d.r)
    sel(d.core_fe, "FT150"); ok(f"{lang}: FT150: 93, Hinweis bei 100 MHz", d.mat.currentData() == 93); d.f_val.setValue(100); txt += d.result.text(); ok(f"{lang}: kein passendes Material gemeldet", ("keinem passenden Material" if lang == "de" else "not available in a suitable mix") in d.result.text() and d.alt.topLevelItemCount() > 0, d.result.text())
    sel(d.core_fe, "FT50"); sel(d.mat, 75); d._mat_picked(0); txt += d.result.text(); ok(f"{lang}: Material 75 ohne Bereich", ("kein Frequenzbereich" if lang == "de" else "No frequency range") in d.result.text())
    for kind, use, f, l, core, wire in itertools.product(("iron", "ferrite"), ("wide", "res", "choke"), (.001, 1, 1000), (.001, 1e6), ("FT23", "FT193A", "FT240"), ("0.1", "2")):
        sel(d.kind, kind); sel(d.use, use); d.f_val.setValue(f); d.l_val.setValue(l); sel(d.core_fe, core); d.wire.setEditText(wire)
        if kind == "ferrite" and (d.r is None or not d.result.text()): errs.append((use, f, l, core))
        txt += d.result.text() + d.mat.currentText()
        for i in (0, d.alt.topLevelItemCount() - 1):
            if d.alt.topLevelItem(i):
                want = d.alt.topLevelItem(i).data(0, L.Qt.UserRole); d._take_alt(d.alt.topLevelItem(i))
                if tuple(d.values()[2:4]) != tuple(want) or not d.r["fits"]: errs.append(("Alternative", want, d.values()))
    ok(f"{lang}: Randwerte und Alternativen übernehmen", not errs, errs[:3])
    d.reset_btn.click(); ok(f"{lang}: Zurücksetzen", d.result.text() == iron and not d.core_fe.isVisible())
    for core in L.FERRITE_CORES:
        sel(d.kind, "ferrite"); sel(d.wind, 1); sel(d.core_fe, core); w.model.components.clear(); d.place(); v = w.view; e = v.template
        if e is None or e[2] != "ringkern_ferrit_amidon" or e[0] != "Ferritkern " + core or e[3]["windings"] != 1 or not v.tpl_value.startswith(f"{core}-") or not [x for x in L.specs_of(e[2], v.tpl_value, e[3])[1] if x[0].startswith("AL")]: errs.append((core, e, v.tpl_value))
    ok(f"{lang}: „Auf Platine setzen“ mit allen 16 Kernen, Kennwerte zum Material", not errs, errs[:2])
    sel(d.core_fe, "FT82"); sel(d.use, "choke"); d.f_val.setValue(50); sel(d.mat, 43); d._mat_picked(0); d.recalc(); q = L.ToroidDialog(); ok(f"{lang}: Eingaben gemerkt", q.values() == d.values() and q.use.currentData() == "choke" and q.ferrite(), (q.values(), d.values())); q.close()
    w.open_lc(); w._lc.send_toroid() if hasattr(w, "_lc") else None; t = w.toroid_for_coil(); ok(f"{lang}: Übergabe stellt auf Eisenpulver", t is d and not d.ferrite() and d.core.isVisible() and d.mat.currentData() in L.AMIDON_MATERIALS)
    if lang == "en":
        rest = re.sub("<[^>]*>", "", txt); ok("en: kein deutscher Rest", not re.search("[äöüß]|Windung|Wdg|Verlust|Bereich", rest), re.findall(".{20}(?:[äöüß]|Windung|Wdg|Verlust|Bereich).{20}", rest)[:4])
        ok("en: Listen übersetzt", [d.use.itemText(i) for i in range(3)] == ["Broadband transformer", "Resonant circuit", "Choke"] and "Ferrite" in d.kind.itemText(1) and "ferrite" in d.windowTitle())
    w.confirm_discard = lambda *a, **k: True; w.close()
ok("keine Programmfehler", not errs, errs[:2]); os._exit(0)
