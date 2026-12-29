"""„Alle Bauteile auf Platine legen“ bei DTC, LC-Bandfilter und Tiefpass: Werte ergeben wieder das Filter, DE/EN. Aufruf: python3 t212.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, itertools, math, re, faulthandler
faulthandler.dump_traceback_later(110, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt212"); shutil.rmtree("/tmp/cfgt212", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a)); OUT = sys.argv[3] if len(sys.argv) > 3 else None
app = QApplication([]); L.init_library(); L.QMessageBox.information = staticmethod(lambda *a, **k: None)
num = lambda s: float(s.replace(",", "."))
def pf(s): a, u = s.split(); return num(a) * {"pF": 1, "nF": 1e3, "µF": 1e6}[u]
def caps(fp, nm): return [v for n, _t, v in fp.parts if n == nm]
def tuned(fp, nm, c):                                    # Festwerte + Trimmer schließen c (pF) ein
    v = caps(fp, nm); lo, hi = map(num, v[-1].replace(" pF", "").split("–")); fx = sum(map(pf, v[:-1])); return fx + lo < c < fx + hi
def ring_l(v):                                          # "T-50-2, 23 Wdg." → L in H
    m = re.match(r"(T-\d+)-(\w+), (\d+)", v); mat = next(k for k in L.AMIDON_MATERIALS if str(k) == m[2]); return L.amidon_al(m[1], mat) * int(m[3]) ** 2 * 1e-9
bad = []; n1 = 0
for f, b in ((1.9, 100), (3.65, 200), (7.1, 200), (14.2, 400), (28.5, 1200)):
    for l in (1.0, 3.0):
        mat = L.materials_for_freq(f)[0]; d = L.dtc_design(f * 1e6, b * 1e3, l * 1e-6, 200, "T-50", mat)
        if d["err"] in ("core", "bw_small"): continue
        fp = L.dtc_parts(d, "T-50", mat); n1 += 1
        if fp.missing and d["c0"] > 4.5e-9: continue     # so große Kreis-C gleicht kein Trimmer (max. 65 pF) aus, wird gemeldet
        c12 = pf(caps(fp, "C12")[0])
        if fp.missing or not all(tuned(fp, k, d["c0"] * 1e12 - c12) for k in ("C1", "C2")) or f"{d['N']} + {d['n']} " not in caps(fp, "L1")[0]: bad.append((f, l, fp.parts, fp.missing))
ok(f"DTC: {n1} Entwürfe", not bad and n1 >= 8, bad[:2])
bad = []; n2 = 0; miss = 0
for topo, f, n, zr, core in itertools.product(("parallel", "serie"), (1.9, 7.1, 14.2, 28.5), (2, 3, 5), (1, 20, 60), ("T-50", "T-37", "")):
    d = L.bf_design("chebyshev", n, .1, f * 1e6, f * 5e4, 50, zr, topo)
    if d["err"]: continue
    e = lambda c: L.e12_near(c * 1e12) * 1e-12; r = {"Ck": [e(x) for x in d["Ck"]]}
    if d["Cs"]: r["Cs"], r["Cp"] = e(d["Cs"]), e(d["Cp"])
    r["C"] = L.bf_absorb(topo, d["C0"], r["Ck"], cp=r.get("Cp") if topo == "parallel" else None, cs=r.get("Cs") if topo == "serie" else None)
    if not all(c > 0 for c in r["C"]): continue
    fp = L.bf_parts(d, r, core); n2 += 1; w = 2 * math.pi * f * 1e6
    if fp.missing: miss += 1; continue
    for i in range(n):
        v = caps(fp, f"L{i+1}")[0]; lr = ring_l(v) if v[0] == "T" else d["L"][i]
        x = r["C"][i] + 1 / (w * w * lr) - 1 / (w * w * d["L"][i]) if topo == "parallel" else 1 / (1 / r["C"][i] + w * w * (lr - d["L"][i]))
        if not tuned(fp, f"C{i+1}", x * 1e12): bad.append((topo, f, n, zr, core, i, x * 1e12, caps(fp, f"C{i+1}"), v))
    if len({p[0] for p in fp.parts}) != 3 * n - 1 + 2 * bool(d["Cs"]): bad.append((topo, n, [p[0] for p in fp.parts]))
ok(f"LC-Bandfilter: {n2} Entwürfe, {miss} ohne Trimmer gemeldet", not bad and n2 > 80 and miss < n2 / 4, (len(bad), bad[:3]))
bad = []; noted = 0
for kind, n, f, t, core in itertools.product(("butterworth", "chebyshev"), (3, 5, 7), (.1, 2, 7.5, 30, 60), (True, False), ("T-50", "T-37", "")):
    ps, _ = L.lp_design(kind, n, .1, f * 1e6, 50, t); fp = L.lp_parts(ps, core, f * 1e6); noted += bool(fp.notes)
    if fp.missing or len({p[0] for p in fp.parts}) != n: bad.append((f, core, fp.missing))
    for p in ps:
        v = caps(fp, f"{p['kind']}{p['pos']}")
        if p["kind"] == "C" and abs(sum(map(pf, v)) * 1e-12 / p["value"] - 1) > .03: bad.append((f, v, p["value"]))
        if p["kind"] == "L" and v[0][0] == "T" and abs(ring_l(v[0]) / p["value"] - 1) > .03 and not any(x.startswith(f"L{p['pos']}:") for x in fp.notes): bad.append((f, v, p["value"]))
ok(f"Tiefpass: 180 Entwürfe, {noted} mit Rundungshinweis", not bad, (len(bad), bad[:4]))
for lang in ("de", "en"):
    L.QSettings(*L.SETTINGS).clear(); L.set_lang(lang); w = L.MainWindow(); w.resize(1200, 800); w.show()
    for op, at, cnt in (("open_dtc", "_dtc", 7), ("open_bandfilter", "_bandfilter", 13), ("open_lowpass", "_lowpass", 5)):
        getattr(w, op)(); z = getattr(w, at); app.processEvents(); n0 = len(w.model.components); base = z.result.text(); z.place_btn.click(); app.processEvents(); cs = w.model.components[n0:]; t = z.result.text()
        ok(f"{lang} {at}: gelegt", len(cs) >= cnt and t.startswith(base) and ("Auf der Platine" if lang == "de" else "On the board") in t and all(w.model.pins_inside(c) for c in cs), (len(cs), t))
        if OUT: z.grab().save(f"{OUT}/{lang}{at}.png"); print("     ", [c["value"] for c in cs])
        w.act_undo.trigger(); ok(f"{lang} {at}: Rückgängig", len(w.model.components) == n0); fv = z.f0 if hasattr(z, "f0") else z.f_val; fv.setValue(fv.value() * 1.1); ok(f"{lang} {at}: Zuordnung weg", L.T("Auf der Platine (Schaltbild = Bezeichner): {p}", p="") not in z.result.text())
        if at != "_dtc": z.coil.setCurrentIndex(0); z2 = type(z)(w); ok(f"{lang} {at}: Luftspulen gemerkt", z2.coil.currentData() == ""); z.place_all(); w.act_undo.trigger(); z.reset_btn.click(); ok(f"{lang} {at}: zurückgesetzt", z.coil.currentData() == "T-50")
        if at == "_dtc": z.bw.setValue(1); ok(f"{lang} {at}: Knopf aus", not z.place_btn.isEnabled())
        z.close()
ok("keine Fehler", not errs); os._exit(0)
