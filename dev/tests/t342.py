"""2N5109 in Verstärker- und Oszillator-Rechner: Transitfrequenz, Vergleich mit den S-Parametern, Kühlkörper, Ablegen, DE/EN. Aufruf: python3 t342.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, re, faulthandler
faulthandler.dump_traceback_later(110, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt342"); shutil.rmtree("/tmp/cfgt342", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a)); OUT = sys.argv[3] if len(sys.argv) > 3 else None
app = QApplication([]); L.init_library(); L.QMessageBox.information = staticmethod(lambda *a, **k: None); N = "2N5109"
ft = [L.semi_ft(L.osc_device(N, i)) for i in (1e-3, 20e-3, 50e-3)]; ok("fT: bei 50 mA 1200 MHz wie im Datenblatt, darunter weniger", ft[0] < 4e8 < ft[1] < ft[2] and abs(ft[2] - 1.2e9) < 1e6, ft)
# Datenblatt, 15 V und 50 mA: |S21| = 6,77 bei 100 MHz und 3,56 bei 200 MHz. Ohne Basisbahnwiderstand darf das Modell höher liegen, aber höchstens etwa 3,5 dB.
v = dict(rs=50, rl=50, cl=0, r1=1e9, r2=1e9, rc=1e9, re1=0, re2=.001, c1=1, c2=1, ce=1, cb=0)
for f, s21 in ((1e8, 6.77), (2e8, 3.56)):
    m = 2 * abs(L.amp_solve("ce", v, L.amp_device(N, 50e-3), f)[1]); ok(f"S21 bei {f / 1e6:.0f} MHz", s21 < m < 1.5 * s21, m)
dev = L.amp_device(N, .1); chk = lambda p, ub=12: L.semi_check(N, dev, p / 10, 10, ub, 7e6)
L.set_lang("de"); ok("bis 1 W ohne Kühlkörper", not any("Kühlk" in t for t in chk(.99)[1]) and not chk(.99)[0]); ok("1,5 W: Kühlkörper bis 56 K/W, kein Sperren", not chk(1.5)[0] and "56 K/W" in chk(1.5)[1][0], chk(1.5))
ok("2,5 W: 14 K/W", "14 K/W" in chk(2.5)[1][0], chk(2.5)); ok("2,6 W gesperrt", chk(2.6)[0] and not any("K/W" in t for t in chk(2.6)[1]), chk(2.6)); ok("über 20 V gesperrt", chk(.1, 21)[0])
for lang in ("de", "en"):
    L.QSettings(*L.SETTINGS).clear(); L.set_lang(lang); w = L.MainWindow(); w.show(); w.open_amp(); d = w._amp; sel = lambda cb, x: cb.setCurrentIndex(cb.findData(x)); txt = ""
    sel(d.dev, N); d.ub.setValue(12)
    for typ in ("ce", "cc", "cb"):
        sel(d.typ, typ); ok(f"{lang}: {typ} automatisch", d._r and d.place_btn.isEnabled() and not d._fp.missing and (typ == "cb" or 17e-3 < d.dc["ic"] < 23e-3), d.dc); txt += d.result.text()
    sel(d.typ, "cc"); d.rl.setValue(50); d.ub.setValue(15); d.ic.setValue(200); t = d.result.text(); txt += t; ok(f"{lang}: Kühlkörper genannt, Ablegen möglich", "K/W" in t and d.place_btn.isEnabled(), t)
    if OUT: d.grab().save(f"{OUT}/n5109_{lang}.png")
    d.place_all(); ok(f"{lang}: auf Platine gelegt", "T = T1" in d.placed.text(), d.placed.text())
    d.ic.setValue(450); t = d.result.text(); txt += t; ok(f"{lang}: über 400 mA gesperrt", "400 mA" in t and not d.place_btn.isEnabled(), t)
    w.open_osc(); o = w._osc; sel(o.dev, N); o.ic.setValue(10)
    for typ in ("colpitts", "clapp", "hartley"): sel(o.typ, typ); ok(f"{lang}: Oszillator {typ}", o._r and not o._limits[0] and not o._fp.missing, o.result.text()); txt += o.result.text()
    if lang == "en": ok("en: kein deutscher Rest", not re.search("[äöüß]|Kühl|Strom", re.sub("<[^>]*>", "", txt)), txt[:900])
    w.confirm_discard = lambda *a, **k: True; w.close()
ok("keine Programmfehler", not errs, errs)
