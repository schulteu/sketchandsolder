"""Rechner NE612-Mischer: Vergleich mit einer unabhängigen Knotenrechnung der symmetrischen Schaltung, alle Bänder, Spiegelfrequenz, Differenzverstärker,
Dialog, Ablegen, Druck, Formeln, Merken, DE/EN. Aufruf: python3 t352.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, re, itertools, math, faulthandler
faulthandler.dump_traceback_later(200, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt352"); shutil.rmtree("/tmp/cfgt352", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import numpy as np
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
from PySide6.QtPrintSupport import QPrinter
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a)); OUT = sys.argv[3] if len(sys.argv) > 3 else None
app = QApplication([]); L.init_library(); L.QMessageBox.warning = staticmethod(lambda *a, **k: errs.append(a[2]))


class Net:
    """Kleine Knotenrechnung mit Zusatzgleichungen: Bauteile einzeln, Knoten "0" ist Masse. Kennt keine Vereinfachungen des Programms."""
    def __init__(self, f): self.jw, self.n, self.y, self.ex = 2j * math.pi * f, {}, [], []
    def k(self, a): return None if a == "0" else self.n.setdefault(a, len(self.n))
    def adm(self, a, b, y): self.y.append((self.k(a), self.k(b), y))
    def r(self, a, b, r): self.adm(a, b, 1 / r)
    def c(self, a, b, c): self.adm(a, b, self.jw * c)
    def coils(self, w1, w2, l1, l2, m): self.ex.append(("coil", [self.k(x) for x in (*w1, *w2)], (l1, l2, m)))
    def opamp(self, p, q, o): self.ex.append(("op", [self.k(x) for x in (p, q, o)], None))
    def solve(self, inj):
        """inj: Knoten → eingespeister Strom. Rückgabe: Knoten → Spannung."""
        n, extra = len(self.n), sum(2 if e[0] == "coil" else 1 for e in self.ex); A, b = np.zeros((n + extra,) * 2, complex), np.zeros(n + extra, complex)
        for a, c, y in self.y:
            for p, q, s in ((a, a, 1), (c, c, 1), (a, c, -1), (c, a, -1)):
                if p is not None and q is not None: A[p, q] += s * y
        i = n
        for kind, t, v in self.ex:
            if kind == "op":
                A[t[2], i] = 1
                if t[0] is not None: A[i, t[0]] = 1
                A[i, t[1]] = -1; i += 1; continue
            for j in (0, 1):
                for x, s in ((t[2 * j], 1), (t[2 * j + 1], -1)):
                    if x is not None: A[x, i + j] += s; A[i + j, x] += s
                A[i + j, i + j] -= self.jw * v[j]; A[i + j, i + 1 - j] -= self.jw * v[2]
            i += 2
        for x, cur in inj.items(): b[self.n[x]] += cur
        s = np.linalg.solve(A, b); return {k: s[j] for k, j in self.n.items()}


def loss(d, f, ce=1e-5):
    """Dämpfung in dB des echten Aufbaus mit einzelnen Eingängen (je 1,5 kΩ ∥ 3 pF) statt der Ersatzwerte zwischen den Pins, dazu Gleichtaktanteil.
    ce: Kondensator von Pin 2 nach Masse beim kapazitiven Teiler."""
    n, rs, w0 = Net(f), d["rs"], 2 * math.pi * d["f0"]; q = d["coil"]; n.r("ant", "0", rs); cic = d["c_ic"] * (1 if d["kind"] == "div" else 2)
    for p in ("p1", "p2"): n.r(p, "0", 1500); n.c(p, "0", cic)
    rp = lambda c: d["qu"] * w0 * c["l"]
    if d["kind"] == "div":
        n.c("ant", "0", d["cb"]); n.c("ant", "p1", d["ca"]); n.c("p1", "p2", d["c1"]); n.c("p2", "0", ce); n.coils(("p1", "p2"), ("x", "0"), q["l"], 1e-6, 0); n.r("x", "0", 1); n.r("p1", "p2", rp(q))
    else:
        a, b = ("a", "b") if d["kind"] == "bpf" else ("p1", "p2"); l2 = q["l"] * (q["n2"] / q["n1"]) ** 2
        n.coils((a, b), ("ant", "0"), q["l"], l2, .99999 * math.sqrt(q["l"] * l2)); n.r(a, b, rp(q)); n.c(a, b, d["c1"])
        if d["kind"] == "bpf": n.c("a", "p1", d["cleg"]); n.c("b", "p2", d["cleg"]); n.coils(("p1", "p2"), ("x", "0"), d["coil2"]["l"], 1e-6, 0); n.r("x", "0", 1); n.r("p1", "p2", rp(d["coil2"])); n.c("p1", "p2", d["c2"])
    v = n.solve({"ant": 1.0}); p = (abs(v["p1"]) ** 2 + (abs(v["p2"]) ** 2 if d["kind"] != "div" else 0)) / 1500
    return -10 * math.log10(p / (rs / 4)), abs(v["p1"] + v["p2"]) / abs(v["p1"] - v["p2"])


ok("Impedanzen: 3 kΩ und 1,5 pF symmetrisch, 1,5 kΩ und 3 pF unsymmetrisch", (lambda a, b: (a["r"], a["c_ic"], b["r"], b["c_ic"]) == (3000, 1.5e-12, 1500, 3e-12))(*(L.mx_design(k, 50, 7e6, 7.2e6, 4e5, 200, "T-50") for k in ("bpf", "div"))))
bad, cm, worst, count = [], 0, 0, 0
for (nm, a, b), kind, rs in itertools.product(L.ZV_BANDS, ("bpf", "tank", "div", "trafo"), (50, 200)):
    a, b = a * 1e3, b * 1e3; bw = L.mx_auto_bw(a, b); d = L.mx_design(kind, rs, a, b, bw, 200, "T-50"); count += 1
    if d is None: bad.append((nm, kind, rs, "kein Entwurf")); continue
    if kind == "trafo": bad += [(nm, rs, d["coil"])] * (2 * math.pi * a * d["coil"]["l"] < 4 * 3000 * .999 or not .8 < rs * (d["coil"]["n1"] / d["coil"]["n2"]) ** 2 / 3000 < 1.25); continue
    for f in (.8 * a, a, d["f0"], b, 1.2 * b):
        x, g = loss(d, f); worst = max(worst, abs(x - L.mx_solve(d, f)[0])); cm = max(cm, g if kind != "div" and f == d["f0"] else 0)
    if kind == "div" and (y := min(loss(dict(d, c1=d["c1"] + k * 1e-12), d["f0"], 100e-9)[0] for k in range(-40, 41)) - L.mx_solve(d, d["f0"])[0]) > .05: bad.append((nm, "CE 100 nF nicht abgleichbar", y))
    f1, f2 = L.mx_band(d); l0, swr = L.mx_solve(d, d["f0"])
    if not (.7 < (f2 - f1) / bw < 1.6 and f1 < a and f2 > b and l0 < 2.5 and swr < 2 and min(d["c1"], d.get("c2", 1)) >= 6e-12): bad.append((nm, kind, rs, (f2 - f1) / bw, l0, swr, d["c1"]))
ok(f"{count} Entwürfe von 160 bis 10 m brauchbar", not bad, bad[:5]); ok("Dämpfung wie in der unabhängigen Knotenrechnung (0,1 dB)", worst < .1, worst); ok("Symmetrische Eingänge: Gleichtakt unter 2 %", cm < .02, cm)
z = L.mx_design("tank", 50, 9e6, 9e6, 4.5e5, 200, "T-50", 0.0); g = L.mx_solve(z, 9e6); ok("9 MHz auf 50 Ω: Bandbreite, Anpassung", abs((lambda r: r[1] - r[0])(L.mx_band(z)) - 4.5e5) < 1e5 and g[0] < 1.5 and g[1] < 1.3, (g, L.mx_band(z)))
ok("Grenzen der Bandbreite gemeldet", L.mx_design("bpf", 50, 14e6, 14.35e6, 5e4, 200, "T-50")["limit"] == "narrow" and L.mx_design("tank", 50, 28e6, 29.7e6, 15e6, 200, "T-50")["limit"] == "wide")
ok("Oszillator und Spiegel", L.mx_lo(7e6, 7.2e6, 9e6, True) == ((16e6, 16.2e6), (25e6, 25.2e6)) and L.mx_lo(14e6, 14.35e6, 9e6, False) == ((5e6, 5.35e6), (3.65e6, 4e6)) and L.mx_lo(7e6, 7.2e6, 9e6, False) == ((1.8e6, 2e6), (10.8e6, 11e6)))
bad = []
for lo, hi, db in itertools.product((50, 300, 600), (800, 3000, 20000), (10, 20, 30, 40)):
    o = L.mx_op(lo, hi, db); g = {}
    for f in (lo, math.sqrt(lo * hi), hi):
        n = Net(f); H = 1.0                                # Stromquellen 1/1500 A an 1,5 kΩ ergeben 1 V Leerlaufspannung zwischen Pin 4 und 5
        n.r("p5", "0", 1500); n.r("p4", "0", 1500); n.c("p4", "p5", o["c3"])
        for p, x, m in (("p5", "x5", "m"), ("p4", "x4", "p")): n.c(p, x, o["c4"]); n.r(x, m, o["r1"])
        n.r("m", "out", o["r3"]); n.c("m", "out", o["c6"]); n.r("p", "0", o["r3"]); n.c("p", "0", o["c6"]); n.opamp("p", "m", "out")
        v = n.solve({"p4": H / 3000, "p5": -H / 3000}); g[f] = abs(v["out"]); c = abs(n.solve({"p4": H / 1500, "p5": H / 1500})["out"])
        if abs(g[f] / L.mx_op_gain(o, f) - 1) > 1e-6 or c > 1e-9: bad.append((lo, hi, db, f, g[f], L.mx_op_gain(o, f), c))
    top = max(L.mx_op_gain(o, lo * (hi / lo) ** (k / 50)) for k in range(51)); e = [20 * math.log10(top / g[f]) for f in (lo, hi)]
    if hi / lo >= 9 and not (abs(20 * math.log10(top) - db) < 1.5 and all(1.8 < x < 4.5 for x in e)): bad.append((lo, hi, db, 20 * math.log10(top), e))
ok("Differenzverstärker wie Knotenrechnung, Gleichtakt null, Verstärkung und Grenzen", not bad, bad[:4])
sel = lambda cb, x: cb.setCurrentIndex(cb.findData(x))
for lang in ("de", "en"):
    L.QSettings(*L.SETTINGS).clear(); L.set_lang(lang); w = L.MainWindow(); w.show(); w.model.reset(80, 60, 210, 160); w.open_mixer(); d = w._mixer; app.processEvents(); D = lang == "de"; txt = d.result.text()
    ok(f"{lang}: Vorgabe 40 m, Bandfilter, 9 MHz", "16 MHz" in txt and "25 MHz" in txt and txt.count("✓") == 2 and not d.gain.isVisible() and d.fif.isVisible(), txt)
    for a, b in itertools.product((k for k, _t in L.MX_IN), (k for k, _t in L.MX_OUT)):
        sel(d.kin, a); sel(d.kout, b); app.processEvents(); txt += d.result.text(); fp = d.circuit_parts(); names = [p[0] for p in fp.parts]
        want = {"IC1", "CB1", "CLO"} | {"bpf": {"L1", "L2", "C1", "C2", "Ck1", "Ck2"}, "tank": {"L1", "C1"}, "trafo": {"TR1"}, "div": {"L1", "C1", "Ca", "Cb", "CE"}}[a] | {"tank": {"L3", "C3"}, "trafo": {"TR2"}, "op": {"IC2", *(f"C{i}" for i in range(3, 10)), *(f"R{i}" for i in range(1, 7)), "CB2"}}[b]
        ok(f"{lang}: {a}/{b}: alle Bauteile", set(names) == want and not fp.missing and all(k in d.sketch.vals or k in ("IC1", "IC2", "CB2") for k in want), (set(names) ^ want, fp.missing))
        d.show_formulas(); t = d._formulas.text.toPlainText(); txt += t; ok(f"{lang}: {a}/{b}: Rechenweg", len(t) > 400)
        if OUT: os.makedirs(OUT, exist_ok=True); d.grab().save(f"{OUT}/mischer_{a}_{b}_{lang}.png")
        if (a, b) in (("bpf", "tank"), ("div", "op")):
            w.model.reset(120, 90, 310, 240); d.place_all(); ok(f"{lang}: {a}/{b}: auf die Platine gelegt", len(w.model.components) == len(fp.parts) and "IC1 = " in d.result.text(), d.result.text())
            f = f"{OUT or '/tmp/cfgt352'}/plan_{b}_{lang}.pdf"; p = QPrinter(QPrinter.HighResolution); p.setOutputFormat(QPrinter.PdfFormat); p.setPageOrientation(L.QPageLayout.Landscape); p.setOutputFileName(f); L.paint_schematic(p, d); del p; ok(f"{lang}: {a}/{b}: Schaltplan gedruckt", os.path.getsize(f) > 5000)
            if OUT:
                import pymupdf; pymupdf.open(f)[0].get_pixmap(dpi=100).save(f"{OUT}/plan_{b}_{lang}.png")
    d.ub.setValue(9); txt += d.result.text(); ok(f"{lang}: NE5532 an 9 V gesperrt", "✗" in d.result.text() and not d.place_btn.isEnabled() and d.circuit_parts() is None); sel(d.op, "LM358"); ok(f"{lang}: LM358 an 9 V geht", d.place_btn.isEnabled())
    d.gain.setValue(40); d.nf_hi.setValue(20000); txt += d.result.text(); ok(f"{lang}: LM358 zu langsam gemeldet", ("langsam" if D else "slow") in d.result.text())
    q = L.MixerDialog(); ok(f"{lang}: Eingaben gemerkt", q.op.currentData() == "LM358" and q.kout.currentData() == "op" and not q.place_btn.isEnabled()); q.close()
    sel(d.band, "20 m"); ok(f"{lang}: Band trägt Frequenzen ein", d.limits() == (14e6, 14.35e6)); d.hi.setValue(13); ok(f"{lang}: Frequenz von Hand, Reihenfolge egal", d.band.currentData() == "" and d.limits() == (13e6, 14e6))
    sel(d.kout, "tank"); ln = 0
    for k, lo, hi, bw, fi, sd, rl, qu, c in itertools.product(("bpf", "tank", "div", "trafo"), (.1, 200), (.1, 30, 200), (0, 1, 20000), (.1, 100), (True, False), (10, 3000), (30, 500), ("T-130",)):
        ln += 1
        if ln % 5: continue
        L.apply_tool_state(d._state_widgets(), {"kin": k, "lo": lo, "hi": hi, "bw": bw, "fif": fi, "side": sd, "rl": rl, "qu": qu, "core": c, "ra": 1000 if ln % 2 else 10, "kout": "trafo" if ln % 3 else "tank"}); d.recalc(); txt += d.result.text(); d.circuit_parts(); d._update_formulas()
    app.processEvents(); d.grab(); ok(f"{lang}: Randwerte ohne Fehler", not errs, errs[:2])
    d.reset_btn.click(); ok(f"{lang}: Zurücksetzen", d.limits() == (7e6, 7.2e6) and d.kin.currentData() == "bpf" and d.result.text().count("✓") == 2); d.help_btn.click(); ok(f"{lang}: Hilfe", w._manual.current == "mixer")
    if lang == "en":
        rest = re.sub("<[^>]*>", "", txt) + str([c.itemText(i) for c in d.findChildren(L.QComboBox) for i in range(c.count())] + [x.text() for x in d.findChildren(L.QLabel)] + [x.toolTip() for x in d.findChildren(L.QWidget)] + list(d.sketch.vals.values()))
        pat = "[äöüß]|Wdg|Windung|Eingang|Ausgang|Spule|Kreis|gewählt|Dämpf|Verst"; ok("en: kein deutscher Rest", not re.search(pat, rest), re.findall(".{20}(?:" + pat + ").{20}", rest)[:4])
    w.confirm_discard = lambda *a, **k: True; w.close()
ok("keine Programmfehler", not errs, errs[:2]); os._exit(0)
