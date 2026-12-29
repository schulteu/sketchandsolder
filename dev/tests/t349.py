"""Leistungsprüfung beim Übertrager im Ringkernrechner: Verlustmodell gegen Messwerte, Flussdichte, Betriebsart, Stapel, Vorschläge, Ablegen, Merken, DE/EN.
Aufruf: python3 t349.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, math, re, itertools, faulthandler
faulthandler.dump_traceback_later(120, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt349"); shutil.rmtree("/tmp/cfgt349", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a)); OUT = sys.argv[3] if len(sys.argv) > 3 else None
app = QApplication([]); L.init_library(); L.QMessageBox.warning = staticmethod(lambda *a, **k: errs.append(a[2]))
da, di, h = L.core_dims("FT240"); area = (da - di) / 2 * h * 1e-6; vol = math.pi / 4 * (da ** 2 - di ** 2) * h / 1000
# Messwerte bei 1,8 MHz (ludens.cl, ferriteloss.html): Flussdichte mT → Verlust mW/cm³; Drahtwiderstand hier vernachlässigbar (dicker Draht, 1 Windung hochohmig)
for mat, pts in ((43, ((6, 50), (10.5, 200), (20.5, 1000))), (61, ((8.5, 50), (13, 200), (21.7, 1000)))):
    for b, want in pts:
        u = 2 * math.pi * 1.8e6 * 100 * area * b * 1e-3 / math.sqrt(2); q = L.trafo_loss("FT240", mat, 100, 100, 1e6, 1e6, 1, 1, (u * u / 1e6, 1, 1.8, 1.8))
        ok(f"Material {mat}, {b} mT: {want} mW/cm³ gemessen", abs(q["b"] - b) < 1e-6 and .7 < q["loss"] * 1000 / vol / want < 1.35, (q, q["loss"] * 1000 / vol))
q = L.trafo_loss("FT240", 43, 2, 14, 50, 2450, 1, 1, (120, 1, 7, 7)); ok("FT240-43 mit 2:14, 7 MHz, 120 W Dauerträger wird zu heiß (Bericht G4AON)", not q["ok"], q)
hot = lambda *p, st=1, n=(3, 21): L.trafo_loss("FT140", 43, *n, 50, 2450, .8, st, p); a = hot(100, .2, 3.5, 30)
ok("Mehr Leistung, höheres Mittel: heißer", hot(200, .2, 3.5, 30)["dt"] > a["dt"] < hot(100, 1, 3.5, 30)["dt"]); ok("Stapel und mehr Windungen: kühler", hot(100, .2, 3.5, 30, st=2)["dt"] < a["dt"] > hot(100, .2, 3.5, 30, n=(5, 35))["dt"])
ok("Bandrand ungünstiger als Teilband", a["loss"] >= hot(100, .2, 7, 14)["loss"] and 3.5 <= a["f"] <= 30); ok("Material ohne Verlustdaten: None", L.trafo_loss("FT140", 63, 3, 21, 50, 2450, .8, 1, (100, .2, 3.5, 30)) is None)
ok("Übertrager liegt an vertauschten Seiten gleich", all(abs(L.trafo_loss("FT140", 43, 3, 6, 50, 200, .8, 1, (100, 1, 7, 7))[k] - L.trafo_loss("FT140", 43, 6, 3, 200, 50, .8, 1, (100, 1, 7, 7))[k]) < 1e-9 for k in ("dt", "b", "loss")))
bad = [m for m, p in L.FERRITE_MU.items() if m not in L.FERRITE_MATERIALS or m not in L.FERRITE_HYST or [x[0] for x in p] != sorted(x[0] for x in p) or any(x[2] <= 0 for x in p)]; ok("Tabellen FERRITE_MU vollständig", not bad, bad)
ok("Ohne Leistung unverändert", L.toroid_trafo("FT50", 43, 200, 50, 3.5, .3)["heat"] is None and L.toroid_trafo("FT50", 43, 200, 50, 3.5, .3)["n1"] == 10); r1, r2 = (L.toroid_trafo("FT114", 43, 50, 450, 3.5, .5, k) for k in (1, 2)); ok("Zwei Kerne: AL doppelt, längerer Draht", r2["al"] == 2 * r1["al"] and r2["wire1"] / r2["n1"] > r1["wire1"] / r1["n1"] - 20)
bad = []
for m, z, (p, du) in itertools.product((43, 61, 77), (200, 450, 2450), ((5, .2), (100, .2), (100, 1), (750, .5))):
    pw = (p, du, 3.5, 30); f = lambda c, mm, k: L.toroid_trafo(c, mm, 50, z, 3.5, .8, k, pw); rows = L.trafo_cores([m], m, f)
    for c, mm, r in rows:
        lo = L.trafo_loss(c, mm, r["n1"], r["n2"], 50, z, .8, r["stack"], pw)
        if not (lo["ok"] and lo["dt"] == r["heat"]["dt"] and r["fits"] and lo["b"] <= 100) or (r["stack"] > 1 and (x := f(c, mm, r["stack"] - 1))["fits"] and x["heat"]["dt"] <= 40): bad.append((m, z, p, c))
    if len(rows) > 8 or (p == 100 and not rows): bad.append((m, z, p, len(rows)))
ok("Vorschläge halten die Leistung aus, kein unnötiger Stapel", not bad, bad[:4])
sel = lambda cb, x: cb.setCurrentIndex(cb.findData(x))
for lang in ("de", "en"):
    L.QSettings(*L.SETTINGS).clear(); L.set_lang(lang); w = L.MainWindow(); w.resize(1200, 900); w.show(); w.model.reset(60, 40, 156, 105); w.open_toroid(); d = w._toroid; new = (d.power, d.mode, d.stack); D = lang == "de"
    ok(f"{lang}: Eisenpulver ohne neue Felder", not any(x.isVisible() for x in new) and d.alt.isColumnHidden(7)); sel(d.kind, "ferrite"); app.processEvents(); t0 = d.result.text(); ok(f"{lang}: Vorgabe „nicht prüfen“", all(x.isVisible() for x in new) and d.power.text() == ("nicht prüfen" if D else "do not check") and "mT" not in t0 and d.alt.isColumnHidden(7))
    d.r1.setValue(50); d.r2.setValue(2450); d.f_val.setValue(3.5); d.f_hi.setValue(30); sel(d.core_fe, "FT50"); d.wire.setEditText("0.5"); d.power.setValue(100); app.processEvents(); txt = d.result.text(); red = [x for x in re.findall("<span style='color:#c0392b'>(.*?)</span>", txt)]
    ok(f"{lang}: 100 W auf FT50 reicht nicht, Vorschlag genannt", any(("reicht nicht" if D else "not sufficient") in x for x in red) and ("Ausreichend: <b>" if D else "Sufficient: <b>") in txt and "700 V" in txt and "100 V" in txt, txt); ok(f"{lang}: 1:49 mit Hinweis auf 100 pF, nicht rot", "100 pF" in txt and not any("100 pF" in x for x in red))
    n = d.alt.topLevelItemCount(); ok(f"{lang}: Tabelle mit Erwärmung bis 40 K", n >= 3 and not d.alt.isColumnHidden(7) and all(int(d.alt.topLevelItem(i).text(7).split()[0]) <= 40 for i in range(n)), n)
    if OUT: os.makedirs(OUT, exist_ok=True); d.resize(740, 780); app.processEvents(); d.grab().save(f"{OUT}/leistung_{lang}.png")
    sel(d.core_fe, "FT240"); txt += d.result.text(); ok(f"{lang}: FT240-43 reicht für SSB", d.r["heat"]["ok"] and ("Der Kern reicht aus" if D else "The core is sufficient") in d.result.text(), d.result.text())
    if OUT: app.processEvents(); d.grab().save(f"{OUT}/leistung_ok_{lang}.png")
    t1 = d.r["heat"]["dt"]; sel(d.mode, "fm"); ok(f"{lang}: Dauerträger heißer als SSB", d.r["heat"]["dt"] > t1); sel(d.stack, 2); txt += d.result.text(); ok(f"{lang}: Stapel im Ergebnis", d.r["stack"] == 2 and "2× FT240-43" in d.result.text())
    w.model.components.clear(); d.place(); v = w.view; e = v.template; c = v.make_comp(e, 20, 20, 0, value=v.tpl_value)
    ok(f"{lang}: Ablegen mit Stapel im Wert, Kennwerte bleiben", v.tpl_value.startswith(f"2× FT240-43, {d.r['n1']} + {d.r['n2']} ") and [x[2] for x in L.specs_of(c["type"], c["value"], c["p"])[1]][-1] == "1075", v.tpl_value)
    q = L.ToroidDialog(); ok(f"{lang}: Eingaben gemerkt", q.power.value() == 100 and q.mode.currentData() == "fm" and q.stack.currentData() == 2 and q.result.text() == d.result.text()); q.close()
    d.f_hi.setValue(7); sel(d.core_fe, "FT50"); sel(d.stack, 1); it = next((x for i in range(d.alt.topLevelItemCount()) if (x := d.alt.topLevelItem(i)).data(0, L.Qt.UserRole + 1) > 1), d.alt.topLevelItem(0)); want = (*it.data(0, L.Qt.UserRole), it.data(0, L.Qt.UserRole + 1)); d._take_alt(it); ok(f"{lang}: Vorschlag {want} übernehmen", (*d.values()[2:4], d.stack.currentData()) == want and d.r["heat"]["ok"] and d.r["fits"])
    sel(d.mat, 63); txt += d.result.text(); ok(f"{lang}: Material 63: nicht prüfbar", ("keine Verlustdaten" if D else "no loss data") in d.result.text())
    for m, a, b, lo, hi, core, p in itertools.product((43, 63, 77), (.1, 1e5), (.1, 1e5), (.001, 1000), (.001, 1000), ("FT23", "FT240"), (.1, 5000)): sel(d.mat, m); d.r1.setValue(a); d.r2.setValue(b); d.f_val.setValue(lo); d.f_hi.setValue(hi); sel(d.core_fe, core); d.power.setValue(p); txt += d.result.text()
    ok(f"{lang}: Randwerte ohne Fehler", not errs, errs[:2]); sel(d.use, "choke"); ok(f"{lang}: Drossel ohne Leistung und Stapel", not any(x.isVisible() for x in new) and d.alt.isColumnHidden(7) and "stack" not in d.r)
    if lang == "en": rest = re.sub("<[^>]*>", "", txt) + str([d.mode.itemText(i) for i in range(5)] + [d.stack.itemText(i) for i in range(3)] + [d.alt.headerItem().text(7)]); ok("en: kein deutscher Rest", not re.search("[äöüß]|Kern|Wdg|Wicklung|Verlust|Leistung|Mittel", rest), re.findall(".{20}(?:[äöüß]|Kern|Wdg|Wicklung|Verlust|Leistung|Mittel).{20}", rest)[:4])
    w.confirm_discard = lambda *a, **k: True; w.close()
ok("keine Programmfehler", not errs, errs[:2]); os._exit(0)
