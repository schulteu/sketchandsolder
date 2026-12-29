"""Grenzwerte des Halbleiters in Verstärker- und Oszillator-Rechner: Transitfrequenz, Strom, Spannung, Verlustleistung, DE/EN. Aufruf: python3 t341.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, math, itertools, json, re, faulthandler
faulthandler.dump_traceback_later(110, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt341"); shutil.rmtree("/tmp/cfgt341", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a)); OUT = sys.argv[3] if len(sys.argv) > 3 else None
app = QApplication([]); L.init_library(); L.QMessageBox.information = staticmethod(lambda *a, **k: None); DEVS = (*L.OSC_BJT, *L.OSC_FET)
# Tabelle gegen die Kennwerte der Bibliothek
lib = {}
for p in os.listdir(os.path.join(sys.argv[1], "library")):
    if p.endswith(".json"):
        d = json.load(open(os.path.join(sys.argv[1], "library", p), encoding="utf-8"))
        for c in (d if isinstance(d, list) else d.get("components", d.get("parts", []))):
            if c.get("specs"): lib[c["name"]] = c["specs"]
bad = []
for n in DEVS:
    sp = next(v for k, v in lib.items() if k.startswith((L.OSC_FET.get(n) or L.OSC_BJT[n])[0])); u, i, pw = L.OSC_MAX[n]
    get = lambda *names: next((abs(float(x["max"].replace("−", "-"))) * {"mA": 1e-3, "mW": 1e-3}.get(x["unit"], 1) for x in sp if x["name"] in names and "max" in x and x.get("cond") in (None, "BC547", "25 °C Umgebung", "bis 75 °C Umgebung")), None)
    got = (get("Spannung UCEO", "Drain-Source-Spannung") or get("Gate-Source-Spannung"), get("Kollektorstrom", "Drainstrom"), get("Verlustleistung"))
    if got[0] != u or got[1] != i or got[2] and abs(got[2] - pw) > 1e-9: bad.append((n, got, (u, i, pw)))
ok("Grenzwerte wie in der Bibliothek", not bad, bad)
bad = []
for typ, n, rs, rl, ic in itertools.product(("ce", "cc", "cb"), DEVS, (50, 1000), (50, 1000, 1e5), (0, .5e-3, 5e-3)):
    v, _x = L.amp_design(typ, n, dict(ub=12, ic=ic, gain=10, rs=rs, rl=rl, cl=0, f=7.1e6, flo=0, c1=0)); dc = L.amp_dc(typ, n, v, 12)
    if dc["err"]: continue
    d = L.amp_device(n, dc["ic"]); ft = L.semi_ft(d); hi = L.amp_sweep(typ, v, d, 7.1e6)[2]
    if not hi <= ft * 1.0001 or d["ft"] and ft > d["ft"]: bad.append((typ, n, hi, ft))
ok("obere Grenzfrequenz nie über der Transitfrequenz", not bad, bad[:5])
ft = [L.semi_ft(L.osc_device("BC547B", i)) for i in (.1e-3, 1e-3, 10e-3, 50e-3)]; ok("BC547B: fT wächst mit dem Strom bis zum Datenblattwert 300 MHz", ft[0] < 50e6 < ft[1] < ft[2] <= 300e6 and ft[3] == 300e6, ft)
for lang in ("de", "en"):
    L.QSettings(*L.SETTINGS).clear(); L.set_lang(lang); w = L.MainWindow(); w.show(); w.open_amp(); d = w._amp; sel = lambda cb, x: cb.setCurrentIndex(cb.findData(x)); STOP = "Grenzwert überschritten" if lang == "de" else "Limit exceeded"; txt = ""
    def state(stop, word=""):
        global txt
        txt += d.result.text(); return (STOP in d.result.text()) == stop and d.place_btn.isEnabled() != stop and word in d.result.text()
    sel(d.typ, "cc"); app.processEvents(); ok(f"{lang}: Folger mit BC547B endet an der Transitfrequenz", state(False, "280 MHz") and d.plot.ft < 3e8 and d._sweep[2] <= d.plot.ft, d.result.text())
    if OUT: d.grab().save(f"{OUT}/limit_{lang}_cc.png")
    g = d.plot._geo; ok(f"{lang}: über fT nichts abzulesen", d.plot.readout(g[0] + g[2] - 2) is None and d.plot.readout(g[0] + g[2] / 2))
    d.f0.setValue(200e6); ok(f"{lang}: nahe fT nur Hinweis", state(False) and "#c0392b" in d.result.text()); d.f0.setValue(290e6); ok(f"{lang}: über fT gesperrt", state(True, "290 MHz")); d.f0.setValue(7.1e6)
    d.ic.setValue(120); ok(f"{lang}: Kollektorstrom", state(True, "100 mA"), d.result.text()); d.ic.setValue(70); ok(f"{lang}: Aussteuerung über Dauerstrom", state(False, "100 mA") or state(True, "500 mW"), d.result.text())
    d.ub.setValue(30); d.ic.setValue(40); ok(f"{lang}: Verlustleistung", state(True, "500 mW"), d.result.text())
    if OUT: d.grab().save(f"{OUT}/limit_{lang}_p.png")
    d.ic.setValue(28); ok(f"{lang}: Verlustleistung knapp", state(False, "500 mW"), d.result.text())
    d.ic.setValue(2); sel(d.dev, "MPSH10"); ok(f"{lang}: Spannung MPSH10", state(True, "25 V")); sel(d.dev, "J310"); ok(f"{lang}: Spannung J310", state(True, "25 V")); d.ub.setValue(24); ok(f"{lang}: Spannung knapp", state(False, "25 V"))
    d.ub.setValue(12); sel(d.dev, "BF245B"); d.ic.setValue(9.4); ok(f"{lang}: JFET an IDSS", state(False, "10 mA"), d.result.text()); sel(d.dev, "MPF102"); d.f0.setValue(100e6); ok(f"{lang}: JFET über gerechneter fT nur Hinweis", state(False, "100 MHz"))
    d.reset_btn.click(); sel(d.typ, "cc"); sel(d.mode, "check"); d.re2.setValue(10); ok(f"{lang}: nachrechnen mit zu kleinem RE", state(True), d.result.text())
    for n in DEVS: sel(d.typ, "cc"); sel(d.mode, "calc"); sel(d.dev, n); ok(f"{lang}: {n} in der Bibliothek gefunden", d._fp and not d._fp.missing, d._fp and d._fp.missing)
    d.reset_btn.click(); w.open_osc(); d = o = w._osc; ok(f"{lang}: Oszillator in Ordnung", state(False))
    o.ub.setValue(24); sel(o.dev, "MPSH10"); ok(f"{lang}: Oszillator Spannung knapp", state(False, "25 V"), o.result.text()); o.ub.setValue(9); o.ic.setValue(30); ok(f"{lang}: Oszillator Strom", state(False, "50 mA"), o.result.text())
    sel(o.dev, "J310"); o.ub.setValue(24); o.ic.setValue(20); ok(f"{lang}: Oszillator Verlustleistung", state(True, "350 mW"), o.result.text())
    if OUT: o.grab().save(f"{OUT}/limit_{lang}_osc.png")
    o.reset_btn.click(); sel(o.typ, "clapp"); o.ic.setValue(.2); o.f0.setValue(60); ok(f"{lang}: Oszillator nahe oder über fT gemeldet", not o._r or o._limits[0] or o._limits[1] or o.d["err"], o.result.text()); txt += o.result.text()
    if lang == "en": ok("en: kein deutscher Rest", not re.search("[äöüß]|Grenz|Strom|Versorgung|Transitf", re.sub("<[^>]*>", "", txt)), txt[:900])
    w.confirm_discard = lambda *a, **k: True; w.close()
ok("keine Programmfehler", not errs, errs)
