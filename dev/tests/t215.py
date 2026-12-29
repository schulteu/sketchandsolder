"""Hochpass im Tiefpass-Rechner: Werte gegen Kettenmatrix, Dialog, Schaltbild, Platine, Handbuch, DE/EN. Aufruf: python3 t215.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, itertools, math, faulthandler
faulthandler.dump_traceback_later(110, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt215"); shutil.rmtree("/tmp/cfgt215", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a)); OUT = sys.argv[3] if len(sys.argv) > 3 else None
app = QApplication([]); L.init_library(); L.QMessageBox.information = staticmethod(lambda *a, **k: None)
def loss(ps, rl, hp, r, f):                              # Dämpfung dB gegen die verfügbare Leistung, aus der Kettenmatrix
    w = 2 * math.pi * f; a, b, c, d = 1, 0, 0, 1
    for p in ps:
        z = 1 / (1j * w * p["value"]) if p["kind"] == "C" else 1j * w * p["value"]
        if (p["kind"] == "C") != hp: a, c = a + b / z, c + d / z       # quer
        else: b, d = b + a * z, d + c * z                              # längs
    return -10 * math.log10(4 * r * rl / abs(a * rl + b + c * r * rl + d * r) ** 2)
bad = []; cnt = 0
for hp, kind, n, rip, t, r in itertools.product((False, True), ("butterworth", "chebyshev"), range(2, 12), (.05, 1), (True, False), (50, 300)):
    ps, rl = L.lp_design(kind, n, rip, 7e6, r, t, hp); cnt += 1; f3 = L.lp_f3db(kind, n, rip, 7e6, hp)
    for q in (.4, .8, 1, 1.3, 3):
        x = loss(ps, rl, hp, r, 7e6 * q); y = L.lp_atten(kind, n, rip, 7e6 * q, 7e6, hp)
        if abs(x - y) > 1e-4 * max(1, y): bad.append((hp, kind, n, t, q, x, y))
    if abs(loss(ps, rl, hp, r, f3) - 3.0103) > .01: bad.append((hp, kind, n, "f3", loss(ps, rl, hp, r, f3)))
    if sum(p["kind"] == "L" for p in ps) != (n + (t == hp)) // 2: bad.append(("Spulenzahl", hp, n, t))
ok(f"{cnt} Filter: Dämpfung wie Theorie", not bad, (len(bad), bad[:4]))
for lang in ("de", "en"):
    L.QSettings(*L.SETTINGS).clear();
    L.set_lang(lang); w = L.MainWindow(); w.resize(1200, 800); w.show(); w.open_lowpass(); z = w._lowpass; app.processEvents()
    names = lambda: [z.tree.topLevelItem(i).text(0) for i in range(z.tree.topLevelItemCount())]
    ok(lang + ": Start Tiefpass Pi", z.passtype.currentData() == "lp" and names() == ["C1", "L2", "C3", "L4", "C5"], names())
    if OUT: z.grab().save(f"{OUT}/{lang}_lp.png")
    z.passtype.setCurrentIndex(1); z.passtype.activated.emit(1); app.processEvents()
    ok(lang + ": Hochpass T mit 2 Spulen", names() == ["C1", "L2", "C3", "L4", "C5"] and [k for _n, k, _v in z.sketch.parts] == ["Cs", "Lp", "Cs", "Lp", "Cs"], z.sketch.parts)
    ok(lang + ": Texte", ("Längskondensator" if lang == "de" else "series C") in z.topo.currentText() and "1/2·f: 34" in z.result.text() and z.fc == 7.5e6, z.result.text())
    if OUT: z.grab().save(f"{OUT}/{lang}_hp_t.png")
    n0 = len(w.model.components); z.place_btn.click(); app.processEvents(); cs = w.model.components[n0:]; ok(lang + ": auf der Platine", len(cs) >= 5 and "L2 = L1" in z.result.text() and all(w.model.pins_inside(c) for c in cs), z.result.text()); print("     ", [c["value"] for c in cs]); w.act_undo.trigger(); ok(lang + ": Rückgängig", len(w.model.components) == n0)
    z.tree.setCurrentItem(z.tree.topLevelItem(1)); z.to_toroid.click(); ok(lang + ": Spule übergeben", abs(w._toroid.l_val.value() - z.parts[1]["value"] * 1e6) < .01)
    z.topo.setCurrentIndex(0); ok(lang + ": Hochpass Pi", names() == ["L1", "C2", "L3", "C4", "L5"] and [k for _n, k, _v in z.sketch.parts][:2] == ["Lp", "Cs"])
    z.order.setCurrentIndex(z.order.findData(11.0)); app.processEvents()
    if OUT: z.grab().save(f"{OUT}/{lang}_hp_pi.png")
    z2 = L.LowpassDialog(w); ok(lang + ": gemerkt", z2.passtype.currentData() == "hp" and z2.topo.currentData() == 1.0); z.reset_btn.click(); ok(lang + ": zurückgesetzt", z.passtype.currentData() == "lp" and names() == ["C1", "L2", "C3", "L4", "C5"] and ("C gegen" in z.topo.currentText() or "shunt C" in z.topo.currentText()))
    miss = []; [L.manual_html(t, w, miss) for _i, _s, _t, t in L.manual_topics()]; ok(lang + ": Handbuch", not miss, miss)
L.tool_state_save("tiefpass", {k: v for k, v in z._state_widgets().items() if k != "pass"}); ok("alte Einstellungen ohne Hochpass-Feld", L.LowpassDialog(w).passtype.currentData() == "lp")
ok("keine Fehler", not errs); os._exit(0)
