"""Verstärkerstufen: Knotenrechnung und Arbeitspunkt gegen unabhängige Rechnung, bekannte Formeln, Dialog, Einheiten, Puffer am Oszillator, Platine, DE/EN. Aufruf: python3 t340.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, math, itertools, re, faulthandler
faulthandler.dump_traceback_later(170, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt340"); shutil.rmtree("/tmp/cfgt340", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a)); OUT = sys.argv[3] if len(sys.argv) > 3 else None
app = QApplication([]); L.init_library(); L.QMessageBox.information = staticmethod(lambda *a, **k: None)
near = lambda a, b, t: abs(a / b - 1) < t
par = lambda *r: 1 / sum(1 / x for x in r)
DEVS = (*L.OSC_BJT, *L.OSC_FET)

def fix(typ, v, d, f):
    """Unabhängige Kontrolle: Kettenrechnung ohne Matrix. Unbekannt sind nur die Spannungen an B, E und C; sie folgen aus drei Stromsummen
    (Cramersche Regel), Eingang und Ausgang sind als Ersatzquelle bzw. Ersatzleitwert eingerechnet. Rückgabe: (Vaus/Vein, Vaus/Vquelle)."""
    s = 2j * math.pi * f; z1 = v["rs"] + 1 / (s * v["c1"]); yl = 1 / v["rl"] + s * v["cl"]; yo = 1 / (1 / (s * v["c2"]) + 1 / yl); div = 1 / (s * v["c2"]) + 1 / yl
    ybe, ybc, yce, gm = d["gm"] / d["beta"] + s * d["be"], s * d["bc"], d["go"] + s * d["ce"], d["gm"]
    zn = 1 / (1 / v["re2"] + s * v["ce"]) if v["re2"] else 0; ye = 1 / (v["re1"] + zn)
    yb = 1 / v["r1"] + 1 / v["r2"] + (s * v["cb"] if typ == "cb" else 0); yk = 1 / v["rc"] if v["rc"] else 0
    if typ == "cb" and d["fet"]: yb = 1e12
    gb, ge = (0, 1 / z1) if typ == "cb" else (1 / z1, 0); ye += yo if typ == "cc" else 0; yk = 1e12 if typ == "cc" else yk + yo
    A = [[yb + gb + ybe + ybc, -ybe, -ybc], [-ybe - gm, ye + ge + ybe + yce + gm, -yce], [-ybc + gm, -yce - gm, yk + ybc + yce]]; r = [gb, ge, 0]
    det = lambda m: m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1]) - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0]) + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0])
    b, e, c = (det([[r[i] if j == k else A[i][j] for j in range(3)] for i in range(3)]) / det(A) for k in range(3))
    vin = e if typ == "cb" else b; vx = 1 - (1 - vin) / z1 * v["rs"]; vo = (e if typ == "cc" else c) / div / yl
    return vo / vx, vo

worst, dcw, bad, n = 0, 0, [], 0
for typ, name, (f, ub, rs, rl, cl, gain) in itertools.product(("ce", "cc", "cb"), DEVS, ((1e3, 12, 600, 10e3, 0, 10), (7.1e6, 9, 50, 1e3, 0, 10), (7.1e6, 12, 50, 50, 100e-12, 0), (28.5e6, 13.8, 200, 470, 5e-12, 3), (144e6, 12, 50, 200, 0, 2), (1e3, 24, 10e3, 100e3, 1e-9, 1.5))):
    v, x = L.amp_design(typ, name, dict(ub=ub, ic=0, gain=gain, rs=rs, rl=rl, cl=cl, f=f, flo=0, c1=0)); dc = L.amp_dc(typ, name, v, ub); n += 1
    if dc["err"]: bad.append((typ, name, f, ub, dc)); continue
    want = L.amp_auto_ic(typ, name, rs, rl)
    if not near(dc["ic"], want, .25): bad.append(("Strom", typ, name, f, dc["ic"], want))
    lo, hi = 0.0, 1.0                                      # Arbeitspunkt durch Halbieren der Emitterspannung aus der Kennlinie
    re_ = v["re1"] + v["re2"]
    for _ in range(200):
        i = (lo + hi) / 2
        if name in L.OSC_FET: g = L.OSC_FET[name][5] * max(0, 1 - i * re_ / L.OSC_FET[name][6]) ** 2
        else: be = L.OSC_BJT[name][5]; ve = i * re_ * (be + 1) / be; g = be * ((ub - ve - .65) / v["r1"] - (ve + .65) / v["r2"])      # IB aus dem Teiler, IE = (β + 1)·IB
        lo, hi = (i, hi) if g > i else (lo, i)
    dcw = max(dcw, abs(dc["ic"] / i - 1))
    d = L.amp_device(name, dc["ic"])
    for ff in (f / 30, f, f * 20): r, q = L.amp_eval(typ, v, d, ff), fix(typ, v, d, ff); worst = max(worst, abs(r["av"] / q[0] - 1), abs(r["aq"] / q[1] - 1))
    pts, a, b, _neg = L.amp_sweep(typ, v, d, f)
    if f < 1e8 and (a is None or a > f / 10 * 1.05): bad.append(("untere Grenze", typ, name, f, a))
    if typ == "ce" and gain and not v["max"] and f < 2e7 and not near(abs(L.amp_eval(typ, v, d, f)["av"]), gain, .15): bad.append(("Verstärkung", name, f, gain, abs(L.amp_eval(typ, v, d, f)["av"])))
    e = L.amp_eval(typ, v, d, f)                           # Ausgangsimpedanz gegen Leerlauf- und Lastspannung
    vo = lambda rl_: L.amp_solve(typ, dict(v, rl=rl_, cl=0), d, f)[1]; zo = (vo(1e9) / vo(100.0) - 1) * 100 / (1 - vo(1e9) / vo(100.0) * 100 / 1e9)
    if abs(zo - e["zout"] - 1 / (2j * math.pi * f * v["c2"])) > 1e-3 * abs(zo): bad.append(("Raus", typ, name, f, zo, e["zout"]))
ok(f"{n} Entwürfe: Strom, untere Grenzfrequenz, Verstärkung, Ausgangsimpedanz", not bad and n == 18 * len(DEVS), bad[:12])
ok("Knotenrechnung wie unabhängige Rechnung", worst < 1e-6, worst); ok("Arbeitspunkt wie unabhängige Rechnung", dcw < 1e-6, dcw)
# Lehrbuchwerte bei 1 kHz mit sehr großen Kondensatoren
d = dict(fet=False, gm=1 / 26, beta=200, be=0, ce=0, bc=0, go=0, ueff=.026); big = dict(r1=1e9, r2=1e9, c1=1, c2=1, ce=1, cb=1, rs=1e-3, rl=1e9, cl=0, re1=0, rc=2600, re2=1000)
e = L.amp_eval("ce", big, d, 1e3); ok("Emitterschaltung: RC/re = 100, Phase 180°, Rein = β·re", near(e["av"].real, -100, 1e-3) and near(e["zin"].real, 5200, 1e-3) and near(e["zout"].real, 2600, 1e-3), e)
e = L.amp_eval("ce", dict(big, re1=234, re2=766), d, 1e3); ok("mit RE1 = 234 Ω: 9,98-fach", near(e["av"].real, -2600 / (234 + 26 * (200 / 201) + 234 / 200), 1e-3), e["av"])
e = L.amp_eval("cc", dict(big, ce=0, rs=2010), d, 1e3); ok("Folger: Raus = re + Rs/β", near(e["zout"].real, par(1000, (5200 + 2010) / 201), 1e-3) and near(e["av"].real, 201e3 / 206200, 1e-3), e)
e = L.amp_eval("cb", dict(big, ce=0), d, 1e3); ok("Basisschaltung: 100-fach, Rein = re, keine Phasendrehung", near(e["av"].real, 100, 1e-3) and near(e["zin"].real, par(1000, 5200 / 201), 1e-3), e)
q = dict(big, ce=0, rs=50, rl=50, rc=50); ok("Leistungsverstärkung: 50 Ω an 50 Ω", near(L.amp_eval("cb", q, d, 1e3)["gt"], 20 * math.log10(2 * abs(L.amp_eval("cb", q, d, 1e3)["aq"])), 1e-9))
ok("Kondensator aufrunden", [L.fmt_c(L.amp_cap_up(x)) for x in (1e-12, 5e-12, 1e-9, 1.1e-9, 0.7e-6, 3e-6, 245e-6)] == [L.fmt_c(x) for x in (4.7e-12, 6.8e-12, 1e-9, 1.5e-9, 1e-6, 4.7e-6, 470e-6)])
for lang in ("de", "en"):
    L.QSettings(*L.SETTINGS).clear(); L.set_lang(lang); w = L.MainWindow(); w.resize(1300, 850); w.show(); w.model.resize(60, 45) if hasattr(w.model, "resize") else None
    w.open_amp(); d = w._amp; sel = lambda cb, x: cb.setCurrentIndex(cb.findData(x)); rows = lambda: {d.tree.topLevelItem(i).text(0): d.tree.topLevelItem(i).text(2) for i in range(d.tree.topLevelItemCount())}
    app.processEvents(); ok(f"{lang}: Fenster offen, nicht modal, Hilfe", d.isVisible() and not d.isModal() and d.help_topic == "amplifier")
    for typ, name in itertools.product(("ce", "cc", "cb"), ("BC547B", "J310")):
        fet = name == "J310"; sel(d.typ, typ); sel(d.dev, name); d.gain.setValue(1.2 if fet else 10); app.processEvents(); r = rows()
        want = {"T", "C1", "C2", "C3"} | (set() if fet else {"R1", "R2"}) | ({"RG"} if fet and typ != "cb" else set()) | ({"RD" if fet else "RC"} if typ != "cc" else set()) | ({"CB"} if typ == "cb" and not fet else set())
        want |= {"RS1", "RS2", "CS"} if fet and typ == "ce" else {"RE1", "RE2", "CE"} if typ == "ce" else {"RS" if fet else "RE"}
        ok(f"{lang}: {typ} {name} Teile", set(r) == want and all(r.values()) and not d._fp.missing, (sorted(r), sorted(want), d._fp.missing))
        if OUT: d.grab().save(f"{OUT}/amp_{lang}_{typ}_{name}.png")
        w.model.components.clear(); d.place_all(); ok(f"{lang}: {typ} {name} auf der Platine", len(w.model.components) == len(d._fp.parts) == len(want) and d.placed.text(), (len(w.model.components), len(d._fp.parts)))
        a = abs(d._r["av"]); sel(d.mode, "check"); ok(f"{lang}: {typ} {name} nachrechnen ergibt dasselbe", near(abs(d._r["av"]), a, 1e-6) and rows() == r, (a, d._r and abs(d._r["av"])))
        if OUT and lang == "de" and typ == "ce": d.grab().save(f"{OUT}/amp_check_{name}.png")
        sel(d.mode, "calc"); ok(f"{lang}: {typ} {name} zurück", rows() == r and d.c1.value() == 0)
    d.reset_btn.click(); app.processEvents()
    def typed(sp, text): d.activateWindow(); sp.setFocus(); sp.selectAll(); sp.lineEdit().insert(text); QTest.keyClick(sp, Qt.Key_Return); return sp.value()
    got = [typed(d.rl, "4,7k"), typed(d.rl, "4.7k"), typed(d.rl, "2"), typed(d.rl, "330 Ω"), typed(d.rl, "1M"), typed(d.f0, "3,65 MHz"), typed(d.f0, "14"), typed(d.f0, "800 Hz"), typed(d.f0, "10kHz"), typed(d.cl, "22n"), typed(d.cl, "100 pF"), typed(d.c1, "0,1µ"), typed(d.c1, "0")]
    ok(f"{lang}: Einheiten eintippen, Enter setzt nichts zurück", got == [4700, 4700, 2000, 330, 1e6, 3.65e6, 14e6, 800, 1e4, 22000, 100, 1e5, 0], got); typed(d.rl, "4,7k"); typed(d.rl, "xyz"); ok(f"{lang}: Unsinn bleibt ohne Wirkung", d.rl.value() == 4700, d.rl.value())
    d.rl.stepBy(1); a = d.rl.value(); d.rl.stepBy(-2); ok(f"{lang}: Pfeiltasten in der E12-Reihe", (a, d.rl.value()) == (5600, 3900), (a, d.rl.value()))
    d.reset_btn.click(); sel(d.mode, "check"); d.r2.setValue(100); t1 = d.result.text(); d.r2.setValue(1e6); t2 = d.result.text(); ok(f"{lang}: sperrt, gesättigt gemeldet, Setzen gesperrt", "#c0392b" in t1 and "#c0392b" in t2 and t1 != t2 and not d.place_btn.isEnabled() and not d.plot.pts); d.r2.setValue(0); ok(f"{lang}: fehlender Wert", "#c0392b" in d.result.text() and not errs)
    d.reset_btn.click(); d.rl.setValue(50); d.gain.setValue(100); ok(f"{lang}: zu viel Verstärkung verlangt", "#c0392b" in d.result.text() and d.place_btn.isEnabled()); d.reset_btn.click()
    d.f0.setValue(1000); d.ub.setValue(12); d.rl.setValue(10000); r = rows(); ok(f"{lang}: NF-Stufe mit Elkos", "µF" in r["CE"] and "µF" in r["C3"] and sum(p[1][2] == "elko" for p in d._fp.parts) >= 2 and ("Elkos" if lang == "de" else "electrolytic") in d.result.text(), r)
    if OUT: d.grab().save(f"{OUT}/amp_{lang}_nf.png")
    app.processEvents(); g = d.plot._geo; d.plot.grab(); x, y = d.plot.readout(g[0] + g[2] / 2); ok(f"{lang}: Kurve ablesen", d.plot.pts[0][0] < x < d.plot.pts[-1][0] and near(20 * math.log10(abs(L.amp_solve("ce", d.v, d._dev, x)[1])), y, .02), (x, y))
    # Puffer am Oszillator
    w.open_osc(); o = w._osc
    for typ, name in itertools.product(("colpitts", "clapp", "hartley", "pierce"), ("BC547B", "J310")):
        sel(o.typ, typ); sel(o.dev, name); o.to_amp.click(); app.processEvents(); f1, f2, g1, g0, f0, f10 = d._pulling("cc", d.v, d._dev, d.f0.value())
        fo = o._r[1]["f"]; y = 1 / L.amp_eval("cc", d.v, d._dev, fo)["zx"]; od = dict(o._dev, ce=o._dev["ce"] + y.imag / (2 * math.pi * fo)); want = L.osc_eval(typ, o._real, od, dict(o._g, ec=o._g["ec"] + y.real))
        ok(f"{lang}: Puffer am {typ} {name}", d.isVisible() and d.typ.currentData() == "cc" and d.dev.currentData() == "J310" and near(f1, want["f"], 1e-9) and near(f0, fo, 1e-9) and f1 < f0 and abs(f1 - f2) < abs(f1 - f0) and abs(f1 - f10) < abs(f1 - f2) and g1 > 3 and f"{typ.capitalize()}" in d.result.text(), (f1 - f0, f1 - f2, g1, g0))
    if OUT: d.grab().save(f"{OUT}/amp_{lang}_puffer.png")
    sel(o.typ, "colpitts"); o.to_amp.click(); a = abs(d._pulling("cc", d.v, d._dev, d.f0.value())[0] - fo); d.c1.setValue(1000); f1, f2 = d._pulling("cc", d.v, d._dev, d.f0.value())[:2]; ok(f"{lang}: großes C1 wirkt stärker zurück", abs(f1 - f2) > 1e-5 * f1 and "#c0392b" in d.result.text())
    d.f0.setValue(14e6); ok(f"{lang}: andere Frequenz als der Oszillator gemeldet", "#c0392b" in d.result.text()); d.unlink_btn.click(); ok(f"{lang}: Verbindung gelöst", d.osc is None and "Colpitts" not in d.result.text() and not d.unlink_btn.isVisible())
    for typ, name, f, rs, rl, ub, ic in itertools.product(("ce", "cc", "cb"), DEVS, (10, 3e8), (1, 1e7), (1, 1e8), (3, 30), (0, 50)):
        L.apply_tool_state(d._state_widgets(), dict(typ=typ, dev=name, f0=f, rs=rs, rl=rl, ub=ub, ic=ic)); d.recalc()
    ok(f"{lang}: Randwerte ohne Fehler", not errs)
    if lang == "en":
        d.reset_btn.click(); txt = ""
        for typ, name in itertools.product(("ce", "cc", "cb"), ("BC547B", "J310")): sel(d.typ, typ); sel(d.dev, name); app.processEvents(); txt += d.result.text() + d.use.text() + d.typ.currentText() + str(d.sketch.vals) + str([d.tree.topLevelItem(i).text(3) for i in range(d.tree.topLevelItemCount())])
        ok("en: kein deutscher Rest", not re.search("[äöüß]|Schaltung|schaltung|Eingang|Stufe", re.sub("<[^>]*>", "", txt)), txt)
    d.reset_btn.click(); d.rl.setValue(470); d.close(); w.model.components.clear(); w.confirm_discard = lambda *a, **k: True; w.close(); w2 = L.AmpDialog(None); ok(f"{lang}: Eingaben gemerkt, ohne Hauptfenster", w2.rl.value() == 470 and not w2.place_btn.isEnabled())
ok("keine Programmfehler", not errs, errs)
