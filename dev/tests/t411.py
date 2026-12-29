"""Rechner Dämpfungsglieder: Formeln gegen Tabellenwerte und Knotenanalyse, Normwerte in Reihe/parallel, Mindestdämpfung, Dialog, Ablegen, Druck, DE/EN.
Aufruf: python3 t411.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, math, itertools, ast, re, faulthandler
faulthandler.dump_traceback_later(110, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt411"); shutil.rmtree("/tmp/cfgt411", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
import pymupdf
from PySide6.QtWidgets import QApplication
from PySide6.QtPrintSupport import QPrinter
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a)); OUT = sys.argv[3] if len(sys.argv) > 3 else None
app = QApplication([]); L.init_library(); near = lambda a, b, t=.005: abs(a / b - 1) < t
# bekannte Tabellenwerte für 50 Ω: Dämpfung, T (längs, quer), Pi (quer, längs)
for db, t, pi in ((3, (8.55, 141.9), (292.4, 17.61)), (6, (16.61, 66.93), (150.5, 37.35)), (10, (25.97, 35.14), (96.25, 71.15)), (20, (40.91, 10.10), (61.11, 247.5))):
    a, b = L.att_exact("t", db, 50, 50), L.att_exact("pi", db, 50, 50)
    ok(f"{db} dB an 50 Ω", near(a[0], t[0]) and near(a[1], t[1]) and near(a[2], t[0]) and near(b[0], pi[0]) and near(b[1], pi[1]) and near(b[2], pi[0]), (a, b))
ok("Mindestdämpfung 50/75 = 5,72 dB, 50/50 = 0", near(L.att_min_db(50, 75), 5.719, .001) and L.att_min_db(75, 50) == L.att_min_db(50, 75) and L.att_min_db(50, 50) == 0)
a = L.att_design("t", None, 75, 50, "E24", math.inf); ok("50/75 kleinstmögliche: 43,3 und 86,6 Ω, ein Zweig entfällt", near(a["br"][0]["exact"], 43.3) and near(a["br"][1]["exact"], 86.6) and a["br"][2]["how"] == "none" and len(L.att_resistors(a)) == 2, a["br"])
# unabhängige Kontrolle: Knotenspannungen über Leitwertmatrix
def solve(m, v):
    m = [r[:] + [x] for r, x in zip(m, v)]; n = len(m)
    for i in range(n):
        k = max(range(i, n), key=lambda q: abs(m[q][i])); m[i], m[k] = m[k], m[i]
        for q in range(n):
            if q != i: f = m[q][i] / m[i][i]; m[q] = [x - f * y for x, y in zip(m[q], m[i])]
    return [m[i][n] / m[i][i] for i in range(n)]
def nodal(kind, rs, z1, z2):
    a, m, b = (max(r, 1e-7) for r in rs); br = [(0, None, z1), (1, None, z2)] + ([(0, 2, a), (2, None, m), (2, 1, b)] if kind == "t" else [(0, None, a), (0, 1, m), (1, None, b)])
    n = 3 if kind == "t" else 2; g = [[0.0] * n for _ in range(n)]
    for i, j, r in br:
        g[i][i] += 1 / r
        if j is not None: g[j][j] += 1 / r; g[i][j] -= 1 / r; g[j][i] -= 1 / r
    u = solve(g, [2 * math.sqrt(z1) / z1] + [0] * (n - 1)); ps = [(u[i] - (u[j] if j is not None else 0)) ** 2 / r for i, j, r in br[2:]]
    return -10 * math.log10(u[1] ** 2 / z2), u[0], ps
bad, worst, nd, npair = [], 0, 0, 0
for kind, db, (z1, z2), ser, tol in itertools.product(("t", "pi"), (None, *L.ATT_DB), ((50, 50), (50, 75), (75, 50), (600, 50), (1, 10000), (50, 51), (10000, 10000)), ("E12", "E24"), (.01, .03, math.inf)):
    d = L.att_design(kind, db, z1, z2, ser, tol)
    if (d["err"] == "low") != (z1 == z2 if db is None else db < L.att_min_db(z1, z2)): bad.append(("Grenze", kind, db, z1, z2)); continue
    if d["err"]: continue
    nd += 1; ideal = L.att_eval(kind, [b["exact"] for b in d["br"]], z1, z2)
    if abs(ideal["db"] - d["db"]) > .03 or max(ideal["swr1"], ideal["swr2"]) > 1.011: bad.append(("ideal", kind, db, z1, z2, ideal))
    v, u1, ps = nodal(kind, [b["r"] for b in d["br"]], z1, z2); e = d["real"]; zin = u1 * z1 / (2 * math.sqrt(z1) - u1)
    if abs(v - e["db"]) > 1e-5 or not near(zin, e["zin"], 1e-5) or any(abs(x - y) > 1e-5 for x, y in zip(ps, e["p"])): bad.append(("Knoten", kind, db, z1, z2, v, e, ps))
    parts = L.att_resistors(d); norm = {round(x, 6) for x in L.e_values(ser, .1, 1e7)}; refl = ((e["zin"] - z1) / (e["zin"] + z1)) ** 2
    if abs(sum(p[2] for p in parts) + 10 ** (-e["db"] / 10) + refl - 1) > 1e-9: bad.append(("Bilanz", kind, db, z1, z2))
    if any(round(p[1], 6) not in norm for p in parts): bad.append(("Normwert", parts))
    for b in d["br"]:
        npair += len(b["vals"]) == 2
        if b["how"] == "none": continue
        dev = lambda r: abs(r / b["exact"] - 1)
        if (tol == math.inf or dev(b["single"]) <= tol) != (b["how"] == "one") or dev(b["r"]) > dev(b["single"]) + 1e-9: bad.append(("Auswahl", b))
        if len(b["vals"]) == 2: worst = max(worst, dev(b["r"]))
        if b["how"] == "ser" and not near(sum(b["vals"]), b["r"], 1e-9) or b["how"] == "par" and not near(1 / sum(1 / x for x in b["vals"]), b["r"], 1e-9): bad.append(("Summe", b))
ok(f"{nd} Entwürfe, {npair} Paare, größte Abweichung eines Paars {worst * 100:.2f} %", not bad and worst < .02, (len(bad), bad[:3]))
# bestes Paar gegen vollständige Suche
vals = L.e_values("E24", .1, 1e7); bad = []
for r in (8.55, 17.61, 96.25, 141.9, 1234):
    for how, f in (("ser", lambda x, y: x + y), ("par", lambda x, y: x * y / (x + y))):
        b = L.att_combine(r, "E24", how); best = min(abs(f(x, y) / r - 1) for x in vals for y in vals if y <= x and x < 1000 * r)
        if abs(f(*b) / r - 1) > best + .00101: bad.append((r, how, b, best))
ok("Paare so gut wie die vollständige Suche", not bad, bad)
d = L.att_design("pi", 3, 50, 50, "E24", .03); ok("3 dB Pi: übliche Werte 300 / 18 / 300", [b["vals"] for b in d["br"]] == [[300], [18], [300]] and near(d["real"]["db"], 3, .02))
src = open(L.__file__, encoding="utf-8").read(); blk = src[src.index("ATT_DB = "):src.index("#  Werkzeugkasten > LM317-Rechner")].rsplit("# ---", 1)[0]
keys = {n.args[0].value for n in ast.walk(ast.parse(blk)) if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "T" and n.args and isinstance(n.args[0], ast.Constant)} | {x[1] for x in L.ATT_PARTS if not any(e[0] == x[1] for e in L.LIB)}
ok(f"{len(keys)} Texte übersetzt", not [k for k in keys if k not in L.EN], [k for k in keys if k not in L.EN]); ok("jede Bauform in der Bibliothek", all(any(e[0] == x[1] for e in L.LIB) for x in L.ATT_PARTS))
def pdf(d, name):
    f = f"{OUT or '/tmp/cfgt411'}/{name}.pdf"; p = QPrinter(QPrinter.HighResolution); p.setOutputFormat(QPrinter.PdfFormat); p.setOutputFileName(f); L.paint_schematic(p, d); del p
    doc = pymupdf.open(f); doc[0].get_pixmap(dpi=100).save(f[:-3] + "png") if OUT else None; return re.sub(r"\s", "", "".join(x.get_text() for x in doc)), len(doc)
sel = lambda c, v: c.setCurrentIndex(c.findData(v))
for lang in ("de", "en"):
    L.QSettings(*L.SETTINGS).clear(); L.set_lang(lang); w = L.MainWindow(); w.resize(1200, 800); w.show(); w.model.reset(80, 60, 210, 160); w.open_att(); z = w._att; app.processEvents()
    print("      Fenster", z.width(), z.height(), z.minimumSizeHint().width(), z.minimumSizeHint().height()); print("     ", z.result.text())
    if OUT: z.grab().save(f"{OUT}/{lang}_start.png")
    ok(f"{lang}: Start 50 Ω, Pi, 10 dB, Liste mit allen Werten", z.d["kind"] == "pi" and z.d["db"] == 10 and z.z1.value() == z.z2.value() == 50 and z.db.count() == len(L.ATT_DB) + 1 and z.tree.topLevelItemCount() == 3 and "1e8449" in z.result.text())
    for kind, db, (a, b), ser, tol in itertools.product(("t", "pi"), (1.0, 10.0, "min"), ((50, 50), (50, 75), (200, 50)), ("E12", "E24"), (1.0, 0.0)):
        sel(z.kind, kind); sel(z.db, db); z.z1.setValue(a); z.z2.setValue(b); sel(z.series, ser); sel(z.tol, tol); app.processEvents(); z.sketch.grab()
        low = a == b if db == "min" else db < L.att_min_db(a, b)
        if (z.circuit_parts() is None) != low or z.place_btn.isEnabled() == low or low != ("c0392b" in z.result.text()): ok(f"{lang} {kind} {db} {a}/{b}", False, z.result.text())
    ok(f"{lang}: zu kleine Dämpfungen grau", not z.db.model().item(z.db.findData(1.0)).isEnabled() and z.db.model().item(z.db.findData(15.0)).isEnabled() and z.db.model().item(z.db.findData("min")).isEnabled())
    z.reset_btn.click(); ok(f"{lang}: Zurücksetzen", z.d["kind"] == "pi" and z.d["db"] == 10 and z.z2.value() == 50 and not z.db.model().item(z.db.findData("min")).isEnabled())
    sel(z.tol, 1.0); hows = set()
    for kind, db, zz, ser in (("pi", 10.0, 50, "E24"), ("t", 10.0, 50, "E24"), ("t", 6.0, 50, "E12"), ("pi", 7.0, 50, "E12"), ("pi", 12.0, 75, "E12"), ("t", "min", 75, "E12"), ("t", 14.0, 75, "E24")):
        sel(z.kind, kind); sel(z.db, db); z.z2.setValue(zz); sel(z.series, ser); app.processEvents(); hows |= {(b["pos"], b["how"]) for b in z.d["br"]}
        n0 = len(w.model.components); z.place_btn.click(); cs = w.model.components[n0:]; want = L.att_resistors(z.d)
        ok(f"{lang} {kind} {db}/{zz} {ser}: gelegt", len(cs) == len(want) and all(near(L.parse_ohm(c["value"]), r[1], 1e-6) and c["tol"] == "1" for c, r in zip(cs, want)) and all(n + " = " in z.result.text() for n, *_ in want), [c["value"] for c in cs])
        t, pages = pdf(z, f"{lang}_{kind}_{db}_{zz}"); ok(f"{lang} {kind} {db}/{zz} {ser}: Druck mit Bezeichnern", pages == 1 and all(f"{n}{c['ref']}" in t.replace("=", "") for (n, *_), c in zip(want, cs)), t[:300])
        if OUT: z.grab().save(f"{OUT}/{lang}_{kind}_{db}_{zz}_{ser}.png")
        w.act_undo.trigger(); ok(f"{lang}: ein Schritt zurück", len(w.model.components) == n0)
    ok(f"{lang}: Reihe und parallel, längs und quer geprüft", hows >= {("ser", "ser"), ("ser", "par"), ("sh", "ser"), ("sh", "par")}, hows)
    z.reset_btn.click(); z.power.setValue(5); ok(f"{lang}: Überlastung gemeldet", "✗" in z.result.text() and "c0392b" in z.result.text(), z.result.text()); lim = re.search(r"(?:höchstens|at most) ([\d.,]+) (mW|W)", z.result.text())
    z.power.setValue(float(lim[1].replace(",", ".")) * (1e-3 if lim[2] == "mW" else 1) * .99); ok(f"{lang}: an der genannten Grenze in Ordnung", "✗" not in z.result.text(), z.result.text())
    z.power.setValue(0); ok(f"{lang}: ohne Leistung", z.tree.topLevelItem(0).text(6) == "–")
    for k, _n, _p in L.ATT_PARTS: sel(z.part, k); ok(f"{lang}: Bauform {k}", z.circuit_parts().parts and not z.circuit_parts().missing) if not z.circuit_parts().parts or z.circuit_parts().missing else None
    sel(z.db, 30.0); ok(f"{lang}: Hinweis über 20 dB", "20 dB" in z.result.text()); z.z1.setValue(60); q = L.AttDialog(); ok(f"{lang}: Eingaben gemerkt", q.z1.value() == 60 and q.db.currentData() == 30 and q.part.currentData() == "s1206" and not q.place_btn.isEnabled()); q.close()
    z.help_btn.click(); ok(f"{lang}: Hilfe", w._manual.current == "attenuator")
    if OUT: w._manual.resize(1000, 1000); app.processEvents(); w._manual.grab().save(f"{OUT}/{lang}_handbuch.png")
    w._manual.hide(); z.close(); w.hide()
ok("keine Fehler", not errs, errs); os._exit(0)
