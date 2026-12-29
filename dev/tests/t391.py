"""Ringkernrechner bifilar/trifilar: Rechnung, Platzprüfung, Schaltungen, Anzeige, Ablegen, Merken, Übergabe, DE/EN. Aufruf: python3 t391.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, math, re, itertools, faulthandler
faulthandler.dump_traceback_later(200, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt391"); shutil.rmtree("/tmp/cfgt391", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a)); OUT = sys.argv[3] if len(sys.argv) > 3 else None
app = QApplication([]); L.init_library(); L.QMessageBox.warning = staticmethod(lambda *a, **k: errs.append(a[2]))
bad = []
for core, mat, k, d, l in itertools.product(("T-37", "T-50", "T-200", "FT23", "FT50", "FT240"), (2, 43), (2, 3), (.2, .5, 1), (500, 9000)):
    r = L.toroid_multi(l, core, mat, d, k, True)
    if r is None: continue
    di = L.core_dims(core)[1]; do = L.wire_outer(d); room = math.pi * (di - do) * .75 / do if do < di / 2 else 0; n = next(n for n in range(1, 9999) if L.core_al(core, mat) * n * n >= l * (1 - 1e-9))
    if r["n"] != n or r["n_max"] != int(room) // k or r["fits"] != (k * n <= int(room)) or abs(r["l_real"] - L.core_al(core, mat) * n * n) > 1e-6: bad.append((core, mat, k, d, l, r))
    if L.toroid_max_turns(core, r["d_max"] * .999, 90) < k * n: bad.append(("d_max", core, k, n, r["d_max"]))
ok("Windungen, Platz auf 270° und größter Draht gegen Durchprobieren", not bad, bad[:2])
def net(join, cid, V):
    """Spannungen aller Anschlüsse aus den Verbindungen: Jeder Draht führt von a nach e die gleiche Spannung V, Bezug ist 1a = 0."""
    v = {"1a": 0.0, "1e": V}
    for a, b in re.findall(r"(\d[ae]) mit (\d[ae])", join): v[b] = v[a]; v[b[0] + "e"] = v[b] + V
    return v
for cid, k, name, x, q, join, conn in L.MULTI_CIRCUITS:                # Übersetzung und Regel X_L ≥ 4·R aus der Verdrahtung nachrechnen
    v = net(join, cid, 1.0); d = lambda a, b: abs(v[a] - v[b])           # Spannung an R und am übersetzten Widerstand in Vielfachen der Spannung je Draht
    ra, rb = {"cur": lambda: (1, 1), "unun4": lambda: (d("1e", "1a"), d("2e", "1a")), "bal4": lambda: (d("2e", "1e"), d("1a", "2e")), "volt": lambda: (d("3e", "1e"), d("1a", "2e")),
              "unun9": lambda: (d("1e", "1a"), d("3e", "1a")), "pp": lambda: (1, d("1a", "2e"))}[cid]()
    ok(f"{name}: Übersetzung und X_L-Regel stimmen mit der Verdrahtung", abs((rb / ra) ** 2 - q) < 1e-9 and abs(x - 4 / ra ** 2) < 1e-9 and join.count("mit") <= k - 1, (ra, rb, q, x))
sel = lambda cb, x: cb.setCurrentIndex(cb.findData(x))
for lang in ("de", "en"):
    L.QSettings(*L.SETTINGS).clear(); L.set_lang(lang); w = L.MainWindow(); w.resize(1200, 900); w.show(); w.model.reset(60, 40, 156, 105); w.open_toroid(); d = w._toroid; v = w.view; txt = ""
    extra = (d.circ[2], d.circ[3], d.r_multi); ok(f"{lang}: Vorgabe wie bisher, ein Draht", d.multi.currentData() == 1 and not any(x.isVisible() for x in extra) and "strands" not in d.r)
    sel(d.kind, "ferrite"); sel(d.multi, 2); d.f_val.setValue(3.5); app.processEvents(); t = d.result.text(); lab = lambda x: d.form.labelForField(x).text()
    ok(f"{lang}: Felder bifilar", d.circ[2].isVisible() and not d.circ[3].isVisible() and d.r_multi.isVisible() and d.f_hi.isVisible() and not d.wind.isVisible() and not d.l_val.isVisible() and lab(d.f_val) == ("Niedrigste Frequenz" if lang == "de" else "Lowest frequency"))
    sel(d.circ[2], "bal4"); t = d.result.text(); ok(f"{lang}: Balun 1:4 an 50 Ω ab 3,5 MHz: 2 × 5 auf FT50-43", d.r["n"] == 5 and d.values()[2:4] == ("FT50", 43) and "2 × 5" in t and "200 Ω" in t and ("1e mit 2a" if lang == "de" else "1e to 2a") in t and d.r["fits"], t)
    if OUT: os.makedirs(OUT, exist_ok=True); d.resize(760, 800); app.processEvents(); d.grab().save(f"{OUT}/bifilar_{lang}.png")
    ok(f"{lang}: Alternativen bifilar, alle passen", d.alt.topLevelItemCount() > 2 and all(d.alt.topLevelItem(i).text(3).startswith("2 × ") for i in range(d.alt.topLevelItemCount())))
    for core_cb, kind, name, tid, k, spec in ((d.core_fe, "ferrite", "FT37", "ringkern_ferrit_amidon_multifilar", 3, "350"), (d.core, "iron", "T-50", "ringkern_amidon_multifilar", 2, None), (d.core, "iron", "T-200", "ringkern_amidon_multifilar", 3, None)):
        sel(d.kind, kind); sel(d.multi, k); sel(core_cb, name); d.f_val.setValue(7); d.place(); e = v.template; c = v.make_comp(e, 20, 20, 0, value=v.tpl_value)
        ok(f"{lang}: Ablegen {name}, {k} Drähte", e[2] == tid and e[3]["strands"] == k and len(L.comp_pins(c)) == 2 * k and re.match(rf"{name}-\d+, {k} × {d.r['n']} ", v.tpl_value) and L.specs_of(c["type"], c["value"], c["p"])[1] and (spec is None or [x[2] for x in L.specs_of(c["type"], c["value"], c["p"])[1]][-1] == spec), (e, v.tpl_value))
        txt += d.result.text() + v.tpl_value
    if OUT: sel(d.core, "T-50"); d.resize(760, 800); app.processEvents(); d.grab().save(f"{OUT}/trifilar_iron_{lang}.png")
    q = L.ToroidDialog(); ok(f"{lang}: Eingaben gemerkt", q.multi.currentData() == 3 and q.values() == d.values() and q.result.text() == d.result.text()); q.close()
    sel(d.circ[3], "l"); app.processEvents(); ok(f"{lang}: Induktivität je Draht", d.circuit() is None and d.l_val.isVisible() and not d.r_multi.isVisible() and lab(d.l_row) == ("Induktivität je Draht" if lang == "de" else "Inductance per wire")); txt += d.result.text()
    for kind, k, r, f, wire in itertools.product(("iron", "ferrite"), (2, 3), (.1, 1e5), (.001, 1000), ("0.02", "5")):
        sel(d.kind, kind); sel(d.multi, k); d.r_multi.setValue(r); d.f_val.setValue(f); d.wire.setEditText(wire)
        for i in range(d.circ[k].count()): d.circ[k].setCurrentIndex(i); txt += d.result.text()
    ok(f"{lang}: Randwerte ohne Fehler", not errs, errs[:2])
    d.wire.setEditText("0.5"); w.toroid_for_coil(); ok(f"{lang}: Übergabe anderer Rechner: Eisenpulver, ein Draht", d.multi.currentData() == 1 and not d.ferrite() and d.l_val.isVisible() and lab(d.l_row) == ("Induktivität" if lang == "de" else "Inductance"))
    sel(d.multi, 3); d.reset_btn.click(); ok(f"{lang}: Zurücksetzen", d.multi.currentData() == 1 and not d.circ[3].isVisible() and "strands" not in d.r)
    if lang == "en": rest = re.sub("<[^>]*>", "", txt) + str([cb.itemText(i) for cb in (d.multi, *d.circ.values()) for i in range(cb.count())]) + str([lab(x) for x in (d.multi, *extra)]); ok("en: kein deutscher Rest", not re.search("[äöüß]|Windung|Wdg|Draht| mit |Masse", rest), re.findall(".{20}(?:[äöüß]|Windung|Wdg|Draht| mit |Masse).{20}", rest)[:4])
    w.confirm_discard = lambda *a, **k: True; w.close()
ok("keine Programmfehler", not errs, errs[:2]); os._exit(0)
