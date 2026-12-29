"""Abstimmbereich im Oszillator-Rechner, Übergabe an die Drehko-Anpassung und Quarz mit Drehkondensator (VXO): unabhängige Knotenrechnung, bekannte
Ziehformel, Dialoge, Platine, DE/EN. Aufruf: python3 t331.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, math, itertools, re, faulthandler
faulthandler.dump_traceback_later(170, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt331"); shutil.rmtree("/tmp/cfgt331", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a)); OUT = sys.argv[3] if len(sys.argv) > 3 else None
app = QApplication([]); L.init_library(); L.QMessageBox.information = staticmethod(lambda *a, **k: None)
near = lambda a, b, t: abs(a / b - 1) < t
P = 1e-12

# --- Ziehformel gegen das Beispiel von ECS („Quartz Crystal Design Parameters“): C1 = 0,020 pF, C0 = 4,5 pF, von 20 auf 30 pF = 118,3 ppm, 8,40 ppm/pF bei 30 pF
q = dict(f=10e6, cl=30 * P, cq=4.5 * P, cm=.02 * P); fq = lambda c: L.osc_pull(q, 1 / (c * P))
ok("Quarz: 20 → 30 pF gibt 118,3 ppm", near((fq(20) - fq(30)) / 10, 118.3, 2e-3), (fq(20) - fq(30)) / 10); ok("Quarz: 8,40 ppm/pF bei 30 pF", near((fq(29.5) - fq(30.5)) / 10, 8.40, 2e-3))
ok("Quarz: bei CL genau auf der aufgedruckten Frequenz, Umkehrung stimmt", near(fq(30), 10e6, 1e-12) and all(near(1 / L.osc_load(q, fq(c)), c * P, 1e-6) for c in (5, 15, 80, -20)))

def vxo(v, dev, g, f0, ct, mode):
    """Unabhängig: Quarz als Lm-Cm-Rs mit C0, dazu LX (mit Verlust) und CT in Reihe zwischen B und C, Knotenmatrix B/E mit C als Bezug, det = 0.
    mode "gm": eingeschwungen, die Steilheit ist so weit gesunken, dass sie gerade den Verlust des Quarzes ausgleicht; mode "loss": größter Verlust bei
    voller Steilheit. Rückgabe: (Frequenz, Steilheit in S bzw. Quarzverlust in Ω)."""
    lm = 1 / ((2 * math.pi * v["f"]) ** 2) * (1 / v["cm"] + 1 / (v["cq"] + v["cl"]))
    def D(f, z):
        gm, rs = (z / 1000, v["esr"]) if mode == "gm" else (dev["gm"], z); s = 2j * math.pi * f; zq = 1 / (1 / (s * lm + 1 / (s * v["cm"]) + rs) + s * v["cq"])
        yb = 1 / (zq + s * v["lx"] + abs(s) * v["lx"] / v["q"] + 1 / (s * ct)) + s * (v["cs"] + dev["bc"]) + g["bc"]
        be = s * (v["c1"] + dev["be"]) + g["be"] + dev["gm"] / dev["beta"]; ec = s * (v["c2"] + dev["ce"]) + g["ec"]
        return (yb + be) * (be + ec + gm) - (-be) * (-be - gm)
    x, u = f0, 1.0 if mode == "gm" else 100.0
    for _ in range(300):
        d0 = D(x, u); hx, hu = x * 1e-9, abs(u) * 1e-4 + 1e-6; a, b = (D(x + hx, u) - d0) / hx, (D(x, u + hu) - d0) / hu; dt = a.real * b.imag - a.imag * b.real
        dx, du = (d0.real * b.imag - d0.imag * b.real) / dt, (a.real * d0.imag - a.imag * d0.real) / dt
        x -= max(-x * 2e-5, min(x * 2e-5, dx)); u -= max(-abs(u) - 1, min(abs(u) * .7, du))
        if abs(dx) < 1e-11 * x and abs(du) < 1e-6: break
    return x, u
wf = wg = 0; n = 0; bad = []
for name, f, (a, b), cl in itertools.product(("BC547B", "2N3904", "J310"), (3.6e6, 7.1e6, 14.06e6), ((.9997, 1), (.9999, 1.0001), (.9985, .9995)), (20 * P, 30 * P)):
    dev = L.osc_device(name, 5e-3 if name == "J310" else .5e-3); g = L.osc_bias("pierce", name, 9, 5e-3 if name == "J310" else .5e-3, f * a)[1]
    o = dict(f=f, l=0, lx=0, ratio=1, c1=0, cp=0, ck=0, cs=5 * P, q=150, tap=.2, cl=cl, cq=5 * P, esr=40, cm=15e-15); v = L.osc_range("pierce", f * a, f * b, o, dev, g)
    if v["err"]: bad.append((name, f, a, b, cl, v["err"])); continue
    for ct, ft in ((v["cp"], f * b), (v["cp2"], f * a)):
        r = L.osc_eval("pierce", dict(v, cp=ct), dev, g); fx, _gm = vxo(v, dev, g, ft, ct, "gm"); _fx, rx = vxo(v, dev, g, ft, ct, "loss"); n += 1
        if not near(r["f"], ft, 1e-7): bad.append(("Sollfrequenz", name, f, r["f"], ft))
        wf = max(wf, abs(fx - ft) / f); wg = max(wg, abs(rx / r["rneg"] - 1))
print(f"      VXO: größter Unterschied zur Knotenrechnung: Frequenz {wf * 1e6:.1f} ppm, ausgleichbarer Verlust {wg:.1%} ({n} Punkte)")
ok("VXO: alle Bereiche gelöst, Enden auf der Sollfrequenz", not bad and n == 108, bad); ok("VXO: Frequenz auf 30 ppm wie Knotenrechnung", wf < 30e-6, wf); ok("VXO: Schwingreserve auf 25 % wie Knotenrechnung", wg < .25, wg)
# --- Colpitts, Clapp, Hartley: Bereichsenden treffen, C-Bereich steigt, unlösbare Bereiche gemeldet
bad = []
for typ, name, (a, b) in itertools.product(("colpitts", "clapp", "hartley"), ("BC547B", "J310"), ((3.5e6, 3.8e6), (7e6, 7.2e6), (5e6, 5.5e6), (14e6, 14.35e6))):
    i = 5e-3 if name == "J310" else 1e-3; dev = L.osc_device(name, i); g = L.osc_bias(typ, name, 9, i, a)[1]
    v = L.osc_range(typ, a, b, dict(l=0, ratio=1, c1=0, cp=0, ck=0, cs=5 * P, q=150, tap=.2), dev, g)
    if v["err"] or not 0 < v["cp"] < v["cp2"] or not near(L.osc_eval(typ, v, dev, g)["f"], b, 1e-9) or not near(L.osc_eval(typ, dict(v, cp=v["cp2"]), dev, g)["f"], a, 1e-9): bad.append((typ, name, a, b, v))
ok("Colpitts, Clapp, Hartley: 24 Bereiche, beide Enden genau", not bad, bad)
o = dict(f=7.1e6, l=0, lx=0, ratio=1, c1=0, cp=0, ck=0, cs=5 * P, q=150, tap=.2, cl=30 * P, cq=5 * P, esr=40, cm=15e-15); dev = L.osc_device("BC547B", 1e-3); g = L.osc_bias("pierce", "BC547B", 9, 5e-4, 7e6)[1]
E = lambda typ, a, b, **k: L.osc_range(typ, a, b, dict(o, **k), dev, g)["err"]
ok("Fehler: vertauscht, Clapp zu weit, über Parallelresonanz, Ziehspule zu klein, zu weit gezogen", (E("colpitts", 7e6, 6e6), E("clapp", 3e6, 9e6, c1=100 * P), E("pierce", 7.099e6, 7.12e6), E("pierce", 7.09e6, 7.099e6, lx=1e-6), E("pierce", 7.05e6, 7.105e6)) == ("input", "wide", "high", "coil", "xwide"),
   (E("colpitts", 7e6, 6e6), E("clapp", 3e6, 9e6, c1=100 * P), E("pierce", 7.099e6, 7.12e6), E("pierce", 7.09e6, 7.099e6, lx=1e-6), E("pierce", 7.05e6, 7.105e6)))
for lang in ("de", "en"):
    L.QSettings(*L.SETTINGS).clear(); L.set_lang(lang); w = L.MainWindow(); w.resize(1300, 850); w.show(); w.model.resize(60, 45) if hasattr(w.model, "resize") else None
    w.open_osc(); d = w._osc; sel = lambda cb, x: cb.setCurrentIndex(cb.findData(x)); plain = lambda s: re.sub("<[^>]*>", "", s); vis = lambda x: x.isVisibleTo(d)
    ok(f"{lang}: Festfrequenz ist Vorgabe", not d.tune.isChecked() and vis(d.f0) and not vis(d.f_lo) and not d.to_trim.isVisibleTo(d) and d._lo is None)
    for typ, name in itertools.product(("colpitts", "clapp", "hartley", "pierce"), ("BC547B", "J310")):
        d.tune.setChecked(False); sel(d.typ, typ); sel(d.dev, name); d.tune.setChecked(True); app.processEvents(); app.processEvents(); a, b = d.f_lo.value() * 1e6, d.f_hi.value() * 1e6; v = d._real; key = {"clapp": "C0", "pierce": "CT"}.get(typ, "Cp")
        ok(f"{lang}: {typ} {name} Bereich vorgeschlagen und erreicht", a <= d.f0.value() * 1e6 <= b and near(d._r[1]["f"], b, 1e-6) and near(d._lo["f"], a, 1e-6) and vis(d.f_lo) and vis(d.f0) == (typ == "pierce") and vis(d.to_trim), (a, b, d._r[1]["f"], d._lo))
        ok(f"{lang}: {typ} {name} schwingt an, Drehko genannt, nicht mitgelegt", d._r[1]["gain"] > (5 if typ == "pierce" else 3) and key in plain(d.result.text()) and not any(x[0] == key for x in d._fp.parts), d._r[1]["gain"])
        if OUT: d.grab().save(f"{OUT}/range_{lang}_{typ}_{name}.png")
        w.model.components.clear(); d.place_all(); ok(f"{lang}: {typ} {name} Rest auf der Platine, Hinweis auf {key}", len(w.model.components) == len(d._fp.parts) and key in d.placed.text(), d.placed.text())
        d.to_trim.click(); app.processEvents(); t = w._trimmer
        ok(f"{lang}: {typ} {name} an Drehko-Anpassung", t.isVisible() and t._caps() and abs(t.ct_lo.value() - v["cp"] / P) < .051 and abs(t.ct_hi.value() - v["cp2"] / P) < .051 and key in plain(t.result.text()) and t.c0.value() == (3 if typ in ("clapp", "pierce") else 0) and not t.l_val.isVisibleTo(t))
        t.cv_min.setValue(8); t.cv_max.setValue(500); r = t.res
        if r["ok"]:                                        # unabhängig: Drehko mit Cp und Cs einsetzen und die Frequenz des Oszillators prüfen
            ends = [1 / (1 / ((c + r["cp"] + t.c0.value()) * P) + 1 / (r["cs"] * P)) for c in (8, 500)]; fs = [L.osc_eval(typ, dict(v, cp=c), d._dev, d._g)["f"] for c in ends]
            ok(f"{lang}: {typ} {name} Drehko 8–500 pF mit Cp und Cs überstreicht den Bereich", near(fs[0], b, 2e-3 if typ != "pierce" else 2e-6) and near(fs[1], a, 2e-3 if typ != "pierce" else 2e-6), (fs, a, b))
            ok(f"{lang}: {typ} Ergebnis nennt Frequenzen", "MHz" in plain(t.result.text()).split("Cs =")[1], t.result.text())
        else: ok(f"{lang}: {typ} {name} Drehko 8–500 pF nicht passend", False, (r, v["cp"], v["cp2"]))
        if OUT: t.grab().save(f"{OUT}/drehko_{lang}_{typ}_{name}.png")
    t.ct_hi.setValue(t.ct_hi.value() + 5); ok(f"{lang}: von Hand geändert, Zweck gelöscht", not t._purpose)
    for lo, hi, a, b in ((10, 12, 20, 200), (15, 500, 2, 40), (3, 10, 300, 600)): apply = [x.setValue(y) for x, y in ((t.cv_min, lo), (t.cv_max, hi), (t.ct_lo, a), (t.ct_hi, b))]; ok(f"{lang}: Kapazitätsbereich {a}–{b} pF mit {lo}–{hi} pF nicht lösbar gemeldet", not t.res["ok"] and "#c0392b" in t.result.text())
    t.ct_lo.setValue(50); t.ct_hi.setValue(20); ok(f"{lang}: vertauschte Werte gemeldet", t.res["err"] == "input"); sel(t.want, "freq"); ok(f"{lang}: Frequenzvorgabe wie bisher", t.l_val.isVisibleTo(t) and not t.ct_lo.isVisibleTo(t) and near(t.values()[4], 10e-6, 1e-9)); t.reset_btn.click(); ok(f"{lang}: Drehko zurückgesetzt", t.res["ok"] or t.res["err"], t.res)
    # Quarz mit fester Frequenz: Trimmer in C1 trifft CL genau
    d.tune.setChecked(False); sel(d.typ, "pierce"); sel(d.dev, "BC547B")
    ok(f"{lang}: Quarz fest, Trimmer in C1 trifft genau", near(d._r[1]["f"], 7.1e6, 1e-9) and d._real["c1_trim"][0] < d._real["c1"] < d._real["c1_trim"][1] and "Trimmer in C1" in plain(d.result.text()) or lang == "en" and "trimmer in C1" in plain(d.result.text()), d.result.text())
    d.trim.setChecked(False); f1 = d._r[1]["f"]; ok(f"{lang}: ohne Trimmer bleibt eine kleine Abweichung", 0 < abs(f1 / 7.1e6 - 1) < 5e-5, f1); d.trim.setChecked(True)
    sel(d.mode, "check"); f1 = d._r[1]["f"]; d.c1.setValue(d.c1.value() + 20); ok(f"{lang}: Quarz nachrechnen, mehr C1, tiefer", not vis(d.tune) and f1 * (1 - 1e-4) < d._r[1]["f"] < f1, (f1, d._r[1]["f"])); sel(d.mode, "calc")
    d.tune.setChecked(True); rows = lambda: {d.tree.topLevelItem(i).text(0) for i in range(d.tree.topLevelItemCount())}
    ok(f"{lang}: VXO mit Ziehspule", {"Q", "LX", "CT", "C1", "C2"} <= rows(), rows()); d.send_coil("toroid"); ok(f"{lang}: Ziehspule an Ringkernrechner", near(w._toroid.l_val.value(), d.d["lx"] * 1e6, 1e-3))
    d.f_lo.setValue(7.0998); d.f_hi.setValue(7.1006); ok(f"{lang}: VXO ohne Ziehspule, wenn nicht nötig", "CT" in rows() and "LX" not in rows() and not d.to_toroid.isVisibleTo(d), rows())
    d.f_hi.setValue(7.3); ok(f"{lang}: über Parallelresonanz gemeldet, Knöpfe gesperrt", "#c0392b" in d.result.text() and not d.to_trim.isEnabled() and not d.place_btn.isEnabled())
    d.f_hi.setValue(7.0); ok(f"{lang}: vertauscht gemeldet", d.d["err"] == "input")
    for typ, name, (a, b) in itertools.product(("colpitts", "clapp", "hartley", "pierce"), (*L.OSC_BJT, *L.OSC_FET), ((.05, .06), (3, 30), (7.05, 7.09), (144, 146), (199, 200))): sel(d.typ, typ); sel(d.dev, name); d.f_lo.setValue(a); d.f_hi.setValue(b)
    d.f0.setValue(7.1); d.f_lo.setValue(7.0979); d.f_hi.setValue(7.1); txt = d.result.text() + t.result.text() + t.lib_head.text() + " ".join(x.text() for x in d.findChildren(L.QLabel) + t.findChildren(L.QLabel))
    ok(f"{lang}: Randwerte ohne Fehler, kein deutscher Rest", not errs and not (lang == "en" and re.search("[äöüß]|Spule|Quarz|Drehko", re.sub("<[^>]*>", "", txt))), txt)
    d.reset_btn.click(); ok(f"{lang}: Zurücksetzen schaltet den Bereich aus", not d.tune.isChecked() and vis(d.f0)); d.tune.setChecked(True); d.f_lo.setValue(6.9); d.close(); w.model.components.clear(); w.confirm_discard = lambda *a, **k: True; w.close()
    w2 = L.OscDialog(None); ok(f"{lang}: Bereich gemerkt", w2.tune.isChecked() and w2.f_lo.value() == 6.9 and not w2.to_trim.isEnabled())
ok("keine Programmfehler", not errs, errs)
