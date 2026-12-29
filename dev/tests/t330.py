"""Oszillator-Rechner: Frequenz und Anschwinggrenze gegen eine unabhängige Knotenrechnung, bekannte Formeln, Dialog, Platine, DE/EN. Aufruf: python3 t330.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, math, cmath, itertools, re, faulthandler
faulthandler.dump_traceback_later(170, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt330"); shutil.rmtree("/tmp/cfgt330", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a)); OUT = sys.argv[3] if len(sys.argv) > 3 else None
app = QApplication([]); L.init_library(); L.QMessageBox.information = staticmethod(lambda *a, **k: None)
near = lambda a, b, t: abs(a / b - 1) < t

def det(m):
    """Determinante einer kleinen komplexen Matrix."""
    return m[0][0] if len(m) == 1 else sum((-1) ** j * m[0][j] * det([r[:j] + r[j + 1:] for r in m[1:]]) for j in range(len(m)))

def exact(typ, v, dev, g, f, mode, u, k=0.999):
    """Unabhängige Kontrolle: vollständige Knotenmatrix mit C als Bezug, det(Y) = 0 (Newton). Hartley mit zwei gekoppelten Spulenteilen.
    mode "gm": kleinste Steilheit gesucht; mode "loss": größter Verlust (1/Q bzw. ESR) bei der vorhandenen Steilheit. u: Startwert.
    Rückgabe: (f Hz, gesuchte Größe)."""
    def D(f, z):
        s = 2j * math.pi * f; N = {"T": 0, "B": 1, "E": 2} if typ in ("colpitts", "hartley") else {"B": 0, "E": 1}
        gm, loss = (z, v["esr"] if typ == "pierce" else 1 / v["q"]) if mode == "gm" else (dev["gm"], z); rs = 0 if typ == "pierce" else abs(s) * v["l"] * loss; gp = 0
        if mode == "loss" and typ in ("colpitts", "hartley"): gp, rs = loss / (2 * math.pi * v["f"] * v["l"]), 0      # Verlust als Leitwert parallel zur Spule
        Y = [[0j] * len(N) for _ in N]
        def y(a, b, val):
            for p, q in ((a, b), (b, a)):
                if p in N:
                    Y[N[p]][N[p]] += val
                    if q in N: Y[N[p]][N[q]] -= val
        y("B", "E", s * dev["be"] + g["be"] + dev["gm"] / dev["beta"]); y("E", "C", s * dev["ce"] + g["ec"]); y("B", "C", s * dev["bc"] + g["bc"])
        if typ != "hartley": y("B", "E", s * v["c1"]); y("E", "C", s * v["c2"])
        if typ == "colpitts": y("T", "B", s * v["ck"]); y("T", "C", s * (v["cp"] + v["cs"]) + gp + 1 / (s * v["l"] + rs))
        elif typ == "clapp": y("B", "C", s * v["cs"] + 1 / (s * v["l"] + rs + 1 / (s * v["cp"])))
        elif typ == "pierce":                              # Quarz als Reihenkreis Lm, Cm = 15 fF, ESR neben C0
            c = v["cq"] + v["cs"] + dev["bc"] + 1 / (1 / (v["c1"] + dev["be"]) + 1 / (v["c2"] + dev["ce"])); cm = 15e-15; lm = (1 / c + 1 / cm) / (2 * math.pi * v["f"]) ** 2
            y("B", "C", s * (v["cs"] + v["cq"]) + 1 / (s * lm + 1 / (s * cm) + loss))
        else:
            n1, n2 = 1 - v["tap"], v["tap"]; a = v["l"] / (n1 * n1 + n2 * n2 + 2 * k * n1 * n2)
            m = [[s * a * n1 * n1 + rs * n1, s * a * k * n1 * n2], [s * a * k * n1 * n2, s * a * n2 * n2 + rs * n2]]; dt = m[0][0] * m[1][1] - m[0][1] ** 2
            i = [[m[1][1] / dt, -m[0][1] / dt], [-m[0][1] / dt, m[0][0] / dt]]
            y("T", "E", i[0][0] - i[0][1]); y("T", "C", i[0][1] + gp + s * (v["cp"] + v["cs"])); y("E", "C", i[1][1] - i[0][1]); y("T", "B", s * v["ck"])
        b, e = N["B"], N["E"]; Y[e][b] -= gm; Y[e][e] += gm
        return det(Y)
    x = f
    for _ in range(200):
        d0 = D(x, u); hx, hu = x * (1e-9 if typ == "pierce" else 1e-6), abs(u) * 1e-4
        a, b = (D(x + hx, u) - d0) / hx, (D(x, u + hu) - d0) / hu; dt = a.real * b.imag - a.imag * b.real
        dx, du = (d0.real * b.imag - d0.imag * b.real) / dt, (a.real * d0.imag - a.imag * d0.real) / dt
        lim = x * (1e-5 if typ == "pierce" else .02); x -= max(-lim, min(lim, dx)); u -= du
        if abs(dx) < 1e-10 * x and abs(du) < 1e-8 * abs(u): break
    return x, u

worst, bad, cnt = {}, [], 0
for typ, dev_n, f0 in itertools.product(("colpitts", "clapp", "hartley", "pierce"), ("BC547B", "2N3904", "MPSH10", "J310", "BF245B"), (1.83e6, 3.6e6, 7.1e6, 14.2e6, 28.5e6)):
    i = 5e-3 if dev_n in L.OSC_FET else .5e-3 if typ == "pierce" else 1e-3; dev = L.osc_device(dev_n, i)
    v = L.osc_design(typ, f0, dict(l=0, ratio=1, c1=0, cp=0, ck=0, cs=5e-12, q=150, tap=.2, cl=30e-12, cq=5e-12, esr=40), dev)
    if v["err"]: bad.append((typ, dev_n, f0, v["err"])); continue
    _p, g = L.osc_bias(typ, dev_n, 9, i, f0); r = L.osc_eval(typ, v, dev, g); cnt += 1; w = worst.setdefault(typ, [0, 0, 0])
    if not near(r["f"], f0, 1e-9) or r["gain"] <= 1 and not (typ == "pierce" and f0 > 2e7): bad.append(("Sollfrequenz oder Reserve", typ, dev_n, f0, r["f"], r["gain"]))
    fx, lx = exact(typ, v, dev, g, r["f"], "loss", r["gain"] * (v["esr"] if typ == "pierce" else 1 / v["q"])); rx = lx / (v["esr"] if typ == "pierce" else 1 / v["q"])
    if near(fx, r["f"], .05): w[1] = max(w[1], abs(rx / r["gain"] - 1))
    elif rx < r["gain"]: bad.append(("Reserve zu günstig", typ, dev_n, f0, rx, r["gain"]))       # stark übersteuert: beim Anlauf andere Frequenz, die Anzeige liegt auf der sicheren Seite
    if r["gain"] <= 1: continue                                        # Pierce mit JFET und CL = 30 pF bei 28,5 MHz: zu wenig Steilheit
    lo, hi = dev["gm"] * 1e-6, dev["gm"]                               # kleinste Steilheit aus osc_eval durch Halbieren (Basiswiderstand rπ bleibt)
    gain = lambda gm: L.osc_eval(typ, v, dict(dev, gm=gm, beta=dev["beta"] * gm / dev["gm"]), g)["gain"]
    for _ in range(60): m = math.sqrt(lo * hi); lo, hi = (lo, m) if gain(m) > 1 else (m, hi)
    fx, gx = exact(typ, v, dev, g, r["f"], "gm", hi); w[0] = max(w[0], abs(fx / r["f"] - 1)); w[2] = max(w[2], abs(gx / hi - 1))
print("      größte Abweichung zur Knotenrechnung (f, Reserve, kleinste Steilheit):", {k: tuple(round(100 * x, 3) for x in w) for k, w in worst.items()}, "%")
ok(f"{cnt} Entwürfe gelöst, auf Sollfrequenz, schwingen an", not bad and cnt == 100, bad)
for j, (n, tol) in enumerate((("Frequenz", .01), ("Reserve", .25), ("kleinste Steilheit", .1))): ok(f"{n} wie Knotenrechnung ({tol:.0%})", all(w[j] < tol for w in worst.values()), worst)
nul = dict(fet=True, gm=1e-2, beta=math.inf, be=0, ce=0, bc=0, ft=None); g0 = dict(bc=0, be=0, ec=0); base = dict(cs=0, q=100, tap=.25, cq=5e-12, esr=40, f=8e6, ck=1, cp=0)
# Lehrbuchformeln ohne Transistor: C1 ∥ C2 in Reihe, L1 + L2 + 2M = L, gm = Rs·ω²·C1·C2, gm = 4·ESR·ω²·(C0 + CL)²
r = L.osc_eval("colpitts", dict(base, l=1e-6, c1=100e-12, c2=300e-12), nul, g0); w = 2 * math.pi * r["f"]
ok("Colpitts: 1 µH, 100 pF, 300 pF gibt 18,378 MHz", near(r["f"], 18.3776e6, 1e-4), r["f"]); ok("Colpitts: gm > Rs·ω²·C1·C2", near(L.osc_eval("colpitts", dict(base, l=1e-6, c1=100e-12, c2=300e-12), dict(nul, gm=w * 1e-6 / 100 * w * w * 3e-20), g0)["gain"], 1, 1e-2))
r = L.osc_eval("clapp", dict(base, l=10e-6, c1=1e-9, c2=1e-9, cp=50e-12), nul, g0); ok("Clapp: C0 = 50 pF, C1 = C2 = 1 nF gibt 45,45 pF", near(r["ct"], 45.4545e-12, 1e-5)); w = 2 * math.pi * r["f"]
ok("Clapp: gm > Rs·ω²·C1·C2", near(L.osc_eval("clapp", dict(base, l=10e-6, c1=1e-9, c2=1e-9, cp=50e-12), dict(nul, gm=w * 1e-5 / 100 * w * w * 1e-18), g0)["gain"], 1, 1e-2))
r = L.osc_eval("pierce", dict(base, c1=30e-12, c2=30e-12), nul, g0); ok("Pierce: gm > 4·ESR·ω²·(C0 + CL)²", near(L.osc_eval("pierce", dict(base, c1=30e-12, c2=30e-12), dict(nul, gm=4 * 40 * (2 * math.pi * 8e6 * 20e-12) ** 2), g0)["gain"], 1, 1e-2) and near(r["ct"], 15e-12, 1e-9))
r = L.osc_eval("hartley", dict(base, l=4e-6, cp=100e-12), nul, g0); ok("Hartley: ganze Spule zählt", near(r["f"], L.lc_f(4e-6, 100e-12), 1e-9))
ok("unlösbar: Spule zu groß", L.osc_design("colpitts", 100e6, dict(l=1e-6, ratio=1, c1=0, cp=0, ck=0, cs=5e-12, q=150, tap=.2), L.osc_device("BC547B", 2e-3))["err"] == "small")
for lang in ("de", "en"):
    L.QSettings(*L.SETTINGS).clear(); L.set_lang(lang); w = L.MainWindow(); w.resize(1300, 850); w.show(); w.model.resize(60, 45) if hasattr(w.model, "resize") else None
    w.open_osc(); d = w._osc; sel = lambda cb, x: cb.setCurrentIndex(cb.findData(x)); rows = lambda: {d.tree.topLevelItem(i).text(0): d.tree.topLevelItem(i).text(2) for i in range(d.tree.topLevelItemCount())}
    app.processEvents(); ok(f"{lang}: Fenster offen, nicht modal, Hilfe", d.isVisible() and not d.isModal() and d.help_topic == "oscillator")
    for typ, dev_n in itertools.product(("colpitts", "clapp", "hartley", "pierce"), ("BC547B", "J310")):
        sel(d.typ, typ); sel(d.dev, dev_n); app.processEvents(); r = rows(); n0 = len(w.model.components)
        want = {"colpitts": {"L", "C1", "C2", "Cp", "CK"}, "clapp": {"L", "C1", "C2", "C0"}, "hartley": {"L", "Cp", "CK"}, "pierce": {"Q", "C1", "C2"}}[typ] | {"T", "CB1"}
        bjt = {"pierce": {"RC", "RB"}, "hartley": {"R1", "R2", "RE", "CE"}}.get(typ, {"R1", "R2", "RE"}); fet = {"RG", "RS"} | ({"CB2"} if typ in ("hartley", "pierce") else set()) | ({"Dr"} if typ != "hartley" else set())
        ok(f"{lang}: {typ} {dev_n} Teile", set(r) == want | (bjt if dev_n == "BC547B" else fet) and all(r.values()) and not d._fp.missing, (r, d._fp.missing))
        ok(f"{lang}: {typ} {dev_n} mit Normwerten auf Frequenz, schwingt an", near(d._r[1]["f"], 7.1e6, 1e-6) and d._r[1]["gain"] > (5 if typ == "pierce" else 3) and (typ != "pierce" or near(d._r[1]["ct"], 30e-12, .08)), d._r[1])
        if OUT: d.grab().save(f"{OUT}/osc_{lang}_{typ}_{dev_n}.png")
        if typ == "hartley": ok(f"{lang}: Anzapfung als zwei Wicklungen", " + " in r["L"], r["L"])
        w.model.components.clear(); d.place_all(); ok(f"{lang}: {typ} {dev_n} auf der Platine", len(w.model.components) == len(d._fp.parts) and d.placed.text(), (len(w.model.components), len(d._fp.parts), d.placed.text()))
    for typ in ("colpitts", "clapp", "hartley"):                       # Umschalten auf „nachrechnen“ übernimmt die Normwerte und die Frequenz
        sel(d.typ, typ); sel(d.mode, "check"); ok(f"{lang}: {typ} nachrechnen trifft", near(d._r[1]["f"], 7.1e6, 2e-3), d._r[1]["f"])
        f1 = d._r[1]["f"]; d.cp.setValue(d.cp.value() + 20); ok(f"{lang}: {typ} mehr C, tiefere Frequenz", d._r[1]["f"] < f1 * .999); sel(d.mode, "calc"); ok(f"{lang}: {typ} zurück auf automatisch", d.l_val.value() == 0 and near(d._r[1]["f"], 7.1e6, 1e-6))
    sel(d.typ, "colpitts"); d.trim.setChecked(False); ok(f"{lang}: ohne Trimmer wird die Abweichung genannt", abs(d._r[1]["f"] / 7.1e6 - 1) < .06 and (("Abweichung" if lang == "de" else "deviation") in d.result.text()), d.result.text())
    d.l_val.setValue(500); ok(f"{lang}: unlösbar gemeldet, Setzen gesperrt", not d.place_btn.isEnabled() and "#c0392b" in d.result.text() and d.tree.topLevelItemCount() == 0)
    d.reset_btn.click(); ok(f"{lang}: Zurücksetzen", d.place_btn.isEnabled() and d.dev.currentData() == "BC547B" and d.ic.value() == 1)
    d.send_coil("toroid"); ok(f"{lang}: Spule an Ringkernrechner", near(w._toroid.l_val.value(), d.d["l"] * 1e6, 1e-3) and near(w._toroid.f_val.value(), 7.1, 1e-3)); d.send_coil("air"); ok(f"{lang}: Spule an Luftspulenrechner", near(w._aircoil.l_val.value(), d.d["l"] * 1e6, 1e-3))
    for f, typ, dev_n in itertools.product((.05, .5, 50, 144.5, 200), ("colpitts", "clapp", "hartley", "pierce"), (*L.OSC_BJT, *L.OSC_FET)): sel(d.typ, typ); sel(d.dev, dev_n); d.f0.setValue(f); app.processEvents() if f == 200 else None
    ok(f"{lang}: Randwerte ohne Fehler, kein deutscher Rest", not errs and not (lang == "en" and re.search("[äöüß]|Spule|Quarz", re.sub("<[^>]*>", "", d.result.text()))), d.result.text())
    d.reset_btn.click(); d.f0.setValue(3.6); d.close(); w.model.components.clear(); w.confirm_discard = lambda *a, **k: True; w.close(); w2 = L.OscDialog(None); ok(f"{lang}: Eingaben gemerkt", w2.f0.value() == 3.6 and not w2.place_btn.isEnabled())
ok("keine Programmfehler", not errs, errs)
