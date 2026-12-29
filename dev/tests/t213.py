"""„Alle Bauteile auf Platine legen“ im Diplexer-Rechner: Werte ergeben wieder den Systemwiderstand, DE/EN. Aufruf: python3 t213.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, itertools, re, faulthandler
faulthandler.dump_traceback_later(110, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt213"); shutil.rmtree("/tmp/cfgt213", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a)); OUT = sys.argv[3] if len(sys.argv) > 3 else None
app = QApplication([]); L.init_library(); L.QMessageBox.information = staticmethod(lambda *a, **k: None)
def num(s): a, u = s.split(); return float(a.replace(",", ".")) * {"pF": 1e-12, "nF": 1e-9, "µF": 1e-6, "Ω": 1, "kΩ": 1e3}[u]
def ring_l(v): m = re.match(r"(T-\d+)-(\w+), (\d+)", v); mat = next(k for k in L.AMIDON_MATERIALS if str(k) == m[2]); return L.amidon_al(m[1], mat) * int(m[3]) ** 2 * 1e-9
ok("50 Ω = 100 ∥ 100", L.e12_parallel_r(50) == [100, 100], L.e12_parallel_r(50)); ok("75 Ω = 150 ∥ 150", L.e12_parallel_r(75) == [150, 150]); ok("ein Wert", L.e12_parallel_r(470) == [470])
ok("alle Widerstände auf 1,3 %", all(abs(1 / sum(1 / x for x in L.e12_parallel_r(r)) / r - 1) <= .013 for r in [1.03 ** k for k in range(312)]))
bad = []; cnt = big = noted = 0
for var, (a, b), n, r, core in itertools.product(("bp", "lphp"), ((9e6, 14e6), (9e6, 5e6), (.455e6, 7e6), (3e3, 7e6), (45e6, 60e6)), (3, 5, 7), (50, 200), ("T-50", "T-37", "")):
    if var == "bp" and a < 1e5: continue
    d = L.diplex_design(var, a, b, r, {3: 1, 5: 2, 7: 10}[n], n); fp = L.diplex_parts(d, r, core); cnt += 1; noted += bool(fp.notes); val = {}
    for nm, _t, v in fp.parts: val.setdefault(nm, []).append(v)
    want = {}
    for _b, _to, ps in d["branches"]:
        for nm, k, v in ps: want.update({"L2": v[0], "C2": v[1]} if k == "T" else {nm: v})
    if fp.missing or set(val) != set(want) | {"R"}: bad.append((var, a, fp.missing, set(val) ^ set(want)))
    if abs(1 / sum(1 / num(x) for x in val["R"]) / r - 1) > .01: bad.append(("R", r, val["R"]))
    for nm, w in want.items():
        have = sum(map(num, val[nm])) if nm[0] == "C" else ring_l(val[nm][0]) if val[nm][0][0] == "T" else w
        if abs(have / w - 1) > .035 and not any(x.startswith(nm + ":") for x in fp.notes): bad.append((var, a, b, n, r, core, nm, w, val[nm]))
ok(f"{cnt} Entwürfe, {noted} mit Rundungshinweis", not bad, (len(bad), bad[:4]))
for lang in ("de", "en"):
    L.QSettings(*L.SETTINGS).clear(); L.set_lang(lang); w = L.MainWindow(); w.resize(1200, 800); w.show(); w.open_diplex(); z = w._diplex; app.processEvents()
    for vi, cnt in ((0, 6), (1, 8), (2, 8)):
        z.variant.setCurrentIndex(vi)
        if vi == 2: z.f_unit.setCurrentIndex(0); z.f_if.setValue(3); z.f_bad.setValue(7000)
        n0 = len(w.model.components); base = z.result.text(); z.place_btn.click(); app.processEvents(); cs = w.model.components[n0:]; t = z.result.text()
        ok(f"{lang} {vi}: gelegt", len(cs) >= cnt and t.startswith(base) and ("Auf der Platine" if lang == "de" else "On the board") in t and "R = R1 + R2" in t and all(w.model.pins_inside(c) for c in cs), (len(cs), t)); print("     ", [c["value"] for c in cs])
        if OUT: z.grab().save(f"{OUT}/{lang}_diplex{vi}.png"); w.grab().save(f"{OUT}/{lang}_diplex{vi}_platine.png")
        w.act_undo.trigger(); ok(f"{lang} {vi}: Rückgängig", len(w.model.components) == n0); z.r_val.setValue(z.r_val.value() + 1); ok(f"{lang} {vi}: Zuordnung weg", "R1 + R2" not in z.result.text()); z.r_val.setValue(50)
    z.f_if.setValue(z.f_bad.value() + 1); ok(lang + ": Knopf aus ohne Entwurf", not z.place_btn.isEnabled()); z.f_if.setValue(3); ok(lang + ": Knopf wieder an", z.place_btn.isEnabled())
    z.coil.setCurrentIndex(0); ok(lang + ": Luftspulen gemerkt", type(z)(w).coil.currentData() == ""); z.reset_btn.click(); ok(lang + ": zurückgesetzt", z.coil.currentData() == "T-50"); z.close()
ok("keine Fehler", not errs); os._exit(0)
