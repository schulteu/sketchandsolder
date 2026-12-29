"""Schwingkreis und HF-Übertrager am Kollektor im Rechner für Verstärkerstufen: Knotenrechnung, Entwurf, Stabilität, Fenster, Ablegen, DE/EN. Aufruf: python3 t343.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, math, itertools, re, faulthandler
faulthandler.dump_traceback_later(170, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt343"); shutil.rmtree("/tmp/cfgt343", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a)); OUT = sys.argv[3] if len(sys.argv) > 3 else None
app = QApplication([]); L.init_library(); L.QMessageBox.information = staticmethod(lambda *a, **k: None); near = lambda a, b, t: abs(a - b) <= t * abs(b); DEVS = (*L.OSC_BJT, *L.OSC_FET)
par = lambda *z: 1 / sum(1 / x for x in z)
# Knotenrechnung gegen das T-Ersatzbild des Übertragers: Stromquelle gm am Kollektor, ohne Rückwirkung
d = dict(fet=False, gm=.1, beta=1e9, be=0, ce=0, bc=0, go=1e-4, ueff=.026); worst = 0
for load, f, n1, n2 in itertools.product(("tank", "trafo"), (1e5, 1e6, 7e6, 50e6), (10, 24), (3, 10)):
    c = L.amp_coil(load, n1, n2, 3e-6, 100, 7e6); v = dict(rs=1e-3, rl=50, cl=30e-12, r1=1e9, r2=1e9, rc=0, re1=0, re2=1e-6, c1=1, c2=0, ce=0, cb=0, **c); v["ct"] = 150e-12
    s = 2j * math.pi * f; k, a = L.AMP_K[load], n1 / n2; zl = par(50, 1 / (s * 30e-12)) * a * a / k ** 2      # Last auf die Kollektorseite: Streuung (1 − k²)·L1, Haupt-L k²·L1
    zs, zh = s * 3e-6 * (1 - k * k), s * 3e-6 * k * k; zh2 = par(zh, zl * k ** 4); zk = par(zs + zh2, 1 / (c["gp"] + 1e-4 + s * 150e-12))
    want = -.1 * zk * zh2 / (zs + zh2) / a / k; got = L.amp_solve("ce", v, d, f); worst = max(worst, abs(got[1] / got[0] / want - 1))
ok("Knotenrechnung wie Ersatzbild mit Streuung und Hauptinduktivität", worst < 1e-3, worst)
bad, n, none = [], 0, []
for load, typ, name, (f, ub, rs, rl), g in itertools.product(("tank", "trafo"), ("ce", "cb"), DEVS, ((455e3, 9, 50, 1e3), (7.1e6, 12, 50, 50), (28.5e6, 13.8, 200, 200), (144e6, 12, 50, 50)), (0, 8)):
    v, x = L.amp_design(typ, name, dict(ub=ub, ic=0, gain=g, rs=rs, rl=rl, cl=0, f=f, flo=0, c1=0, load=load)); n += 1; key = (load, typ, name, f, g)
    if v.get("coil_err"): none.append(key); continue
    dc = L.amp_dc(typ, name, v, ub); dev = L.amp_device(name, dc["ic"]); r = L.amp_eval(typ, v, dev, f); pts, lo, hi, _neg = L.amp_sweep(typ, v, dev, f)
    if dc["err"] or dc["vc"] != ub or not near(dc["ic"], L.amp_auto_ic(typ, name, rs, rl, load), .25): bad.append((key, "Arbeitspunkt", dc))
    if v["core"] in L.AMP_FERRITE: al, di = L.AMP_FERRITE[v["core"]][3], L.AMP_FERRITE[v["core"]][1]
    else: c, m = v["core"].rsplit("-", 1); al, di = L.amidon_al(c, int(m)), L.AMIDON_CORES[c][1]
    if not near(v["l1"], al * 1e-9 * v["n1"] ** 2, 1e-9) or not L.amp_turns_fit(di, v["n1"] + v["n2"]): bad.append((key, "Wicklung", v))
    if load == "tank":
        top = max(pts, key=lambda q: q[1])
        amp = lambda k: abs(L.amp_solve(typ, dict(v, ct=v["ct"] * k), dev, f)[1])
        if v["ct"] > 1e-12 and amp(1) < max(amp(.97), amp(1.03)): bad.append((key, "CT nicht am Maximum"))
        calm = typ == "cb" and f < 1e8 or f < 1e7           # bei Emitterschaltung und hoher Frequenz verschiebt die Rückwirkung das Maximum
        if calm and not near(top[0], f, .03): bad.append((key, "Resonanz", top, v["ct"]))
        if calm and (not lo or not hi or not lo < f < hi or (hi - lo) / f > (.2 if typ == "cb" else .3)): bad.append((key, "Bandbreite", lo, hi))
    elif not lo or lo > f / 4 or v["l1"] * dc["ic"] / v["n1"] / L.AMP_FERRITE[v["core"]][4] > .12: bad.append((key, "Übertrager", lo, hi))
    if typ == "ce" and g and not v["max"] and v["re1"] and v["re2"] and f < 2e7 and not near(abs(r["av"]), g, .15): bad.append((key, "Verstärkung", abs(r["av"])))
ok(f"{n} Entwürfe, {len(none)} ohne passende Wicklung", not bad and len(none) < n / 10, (bad[:6], none[:8]))
v, _x = L.amp_design("ce", "BC547B", dict(ub=9, ic=0, gain=10, rs=50, rl=50, cl=0, f=1e3, flo=0, c1=0, load="trafo")); ok("1 kHz: keine Wicklung statt Unsinn", v.get("coil_err"))
v, _x = L.amp_design("ce", "BC547B", dict(ub=12, ic=0, gain=0, rs=1000, rl=50, cl=0, f=3.6e6, flo=0, c1=0, load="trafo", nt=12)); dev = L.amp_device("BC547B", 5e-3)
ok("1:12 gewickelt an 1 kΩ Quelle: schwingt (an unabhängiger Polrechnung geprüft), an 50 Ω nicht, ohne Rückwirkung nicht", not L.amp_stable("ce", v, dev, 3.6e6) and L.amp_stable("ce", dict(v, rs=50), dev, 3.6e6) and L.amp_stable("ce", v, dict(dev, bc=1e-16), 3.6e6))
dc = dict(ic=.05, vce=14, ve=1); ok("Spannung: 2N5109 an 15 V gewarnt, nicht gesperrt", any("20 V" in t for t in L.semi_check("2N5109", L.amp_device("2N5109", .05), .05, 14, 15, 7e6, 0, 27)[1]) and not L.semi_check("2N5109", L.amp_device("2N5109", .05), .05, 14, 15, 7e6, 0, 27)[0])
for lang in ("de", "en"):
    L.QSettings(*L.SETTINGS).clear(); L.set_lang(lang); w = L.MainWindow(); w.show(); w.model.resize(60, 45) if hasattr(w.model, "resize") else None; w.open_amp(); d = w._amp
    sel = lambda cb, x: cb.setCurrentIndex(cb.findData(x)); rows = lambda: {d.tree.topLevelItem(i).text(0): d.tree.topLevelItem(i).text(2) for i in range(d.tree.topLevelItemCount())}; txt = ""
    power = lambda: float(re.search(r"([\d.,]+) mW\.", d.result.text().split("Aussteuerung" if lang == "de" else "Signal level")[1])[1].replace(",", "."))
    ok(f"{lang}: Vorgabe Arbeitswiderstand", d.load.currentData() == "r" and "RC" in rows() and not d.nt.isVisible() and d.load.isVisible())
    sel(d.dev, "2N5109"); d.ub.setValue(12); d.ic.setValue(50); d.rl.setValue(50); p0 = power()
    for typ, load, name in itertools.product(("ce", "cb"), ("tank", "trafo"), ("2N5109", "J310")):
        sel(d.typ, typ); sel(d.load, load); sel(d.dev, name); d.ic.setValue(50 if name == "2N5109" else 0); app.processEvents(); r = rows(); nm = "L1" if load == "tank" else "TR1"; txt += d.result.text() + str(r) + str([d.tree.topLevelItem(i).text(3) for i in range(d.tree.topLevelItemCount())])
        ok(f"{lang}: {typ} {load} {name} Teile", nm in r and ("CT" in r) == (load == "tank") and not {"RC", "RD", "C2"} & set(r) and all(r.values()) and not d._fp.missing and d.place_btn.isEnabled(), (r, d._fp.missing))
        if name == "2N5109": ok(f"{lang}: {typ} {load} mindestens die vierfache Leistung an 50 Ω", power() > 4 * p0, (power(), p0))
        if OUT: d.grab().save(f"{OUT}/coil_{lang}_{typ}_{load}_{name}.png")
        w.model.components.clear(); d.place_all(); cs = w.model.components; cs = list(cs.values()) if isinstance(cs, dict) else list(cs)
        ok(f"{lang}: {typ} {load} {name} auf der Platine, Ringkern mit zwei Wicklungen", len(cs) == len(d._fp.parts) and any(p[1][2] == ("ringkern_amidon" if load == "tank" else "ringkern_ferrit_amidon") and p[1][3]["windings"] == 2 for p in d._fp.parts) and nm + " = " in d.placed.text(), d.placed.text())
        a, ct = abs(d._r["av"]), d.v["ct"]; sel(d.mode, "check"); ok(f"{lang}: {typ} {load} {name} nachrechnen ergibt dasselbe", near(abs(d._r["av"]), a, 1e-3) and rows() == r, (a, d._r and abs(d._r["av"]), r, rows()))
        if load == "tank":
            d.ct.setValue(ct * 1.5e12); t = d.result.text(); ok(f"{lang}: {typ} {name} verstimmter Kreis gemeldet", ("CT auf etwa" if lang == "de" else "Change CT") in t, t); txt += t
        d.n2.setValue(0); ok(f"{lang}: {typ} {load} fehlende Windungen", d._r is None and not d.place_btn.isEnabled()); sel(d.mode, "calc")
    sel(d.typ, "cc"); ok(f"{lang}: Folger ohne Spule", not d.load.isVisible() and d._r and "TR1" not in rows()); sel(d.typ, "ce"); sel(d.dev, "2N5109"); d.ub.setValue(18); d.ic.setValue(50); t = d.result.text(); txt += t; ok(f"{lang}: Spannung mit Spule gewarnt", "20 V" in t and d.place_btn.isEnabled(), t)
    d.f0.setValue(1000); ok(f"{lang}: 1 kHz verständlich abgelehnt", d._r is None and not d.place_btn.isEnabled() and "50 kHz" in d.result.text()); txt += d.result.text(); sel(d.mode, "check"); sel(d.mode, "calc")
    for typ, load, name, f, rs, rl, ub, ic, nt in itertools.product(("ce", "cb"), ("tank", "trafo"), ("BC547B", "J310"), (10, 1e5, 3e8), (1, 1e7), (1, 1e8), (3, 30), (0, 50), (0, 30)): L.apply_tool_state(d._state_widgets(), dict(typ=typ, load=load, dev=name, f0=f, rs=rs, rl=rl, ub=ub, ic=ic, nt=nt)); d.recalc()
    ok(f"{lang}: Randwerte ohne Fehler", not errs, errs[:1])
    d.reset_btn.click(); L.apply_tool_state(d._state_widgets(), dict(load="trafo", rs=1000, rl=50, ub=12, f0=3.6e6, gain=0, nt=12)); d.recalc(); t = d.result.text(); txt += t; ok(f"{lang}: Schwingen gemeldet", ("schwingt wahrscheinlich" if lang == "de" else "probably oscillate") in t, t)
    L.apply_tool_state(d._state_widgets(), dict(load="tank", rs=200, rl=200, ub=13.8, f0=28.5e6, gain=0, nt=0)); d.recalc(); t = d.result.text(); txt += t; ok(f"{lang}: Rückwirkung statt falschem CT gemeldet", ("Der Kreis ist abgestimmt" if lang == "de" else "The circuit is tuned, but") in t, t)
    if lang == "en": ok("en: kein deutscher Rest", not re.search("[äöüß]|Kreis|Windung|Wdg|Spule|Kollektor|Verlust", re.sub("<[^>]*>", "", txt)), re.findall(".{30}(?:[äöüß]|Kreis|Windung|Wdg|Spule|Kollektor|Verlust).{30}", txt)[:5])
    d.reset_btn.click(); ok(f"{lang}: Zurücksetzen auf Arbeitswiderstand", d.load.currentData() == "r" and "RC" in rows()); w.model.components.clear(); w.confirm_discard = lambda *a, **k: True; w.close()
ok("keine Programmfehler", not errs, errs[:2])
