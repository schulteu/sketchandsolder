"""Bandpass nach Zverev, „Alle Bauteile auf Platine legen“: Werte, Resonanz, Überlappung, Rückgängig, Speichern, DE/EN. Aufruf: python3 t211.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, itertools, json, faulthandler
faulthandler.dump_traceback_later(110, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt211"); shutil.rmtree("/tmp/cfgt211", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a)); OUT = sys.argv[3] if len(sys.argv) > 3 else None
app = QApplication([]); L.init_library(); L.QMessageBox.information = staticmethod(lambda *a, **k: None)
pf = lambda s: float(s.split()[0].replace(",", ".")) * {"pF": 1, "nF": 1e3}[s.split()[1]]
bad = []; cnt = 0; none = []
for (nm, a, b), cp, m, n, core in itertools.product(L.ZV_BANDS, "CL", ("link", "div", "cs", "none"), (2, 3, 5), ("T-50", "")):
    f0, bw, l = L.zv_preset(a, b); mat = L.materials_for_freq(f0 / 1e6)[0]; al = L.amidon_al(core, mat) if core else 0
    if core and not al: continue
    d = L.zv_design("butterworth", n, 0, f0, bw, l, 200, 50, cp, m, al, 10e-12 if m == "div" else 0)
    if d["err"]: continue
    v = L.zv_standard(d); fp = L.zv_parts(d, v, core, mat); parts, miss = fp.parts, fp.missing; cnt += 1; names = [p[0] for p in parts]
    if miss: none.append((nm, cp, m, n, miss, [round(c * 1e12, 1) for c in v["C"]]))
    if sum(x[0] == "L" and len(x) == 2 for x in names) != n or sum(len(x) == 3 and x[1:].isdigit() for x in names) != n - 1: bad.append((nm, cp, m, n, names))
    for i in range(n):                                   # Festwerte + Trimmer müssen den Sollwert einschließen
        vals = [x[2] for x in parts if x[0] == f"C{i + 1}"]; c = v["C"][i] * 1e12
        if not vals or miss: continue
        lo, hi = (float(x) for x in vals[-1].replace(" pF", "").replace(",", ".").split("–")); fx = sum(map(pf, vals[:-1]))
        if not fx + lo < c < fx + hi: bad.append((nm, i, c, vals))
ok(f"{cnt} Entwürfe: Anzahl und Trimmbereich", not bad and cnt > 300, (len(bad), bad[:4])); ok("überall ein Trimmer gefunden", not none, (len(none), none[:4]))
for lang in ("de", "en"):
    L.QSettings(*L.SETTINGS).clear(); L.set_lang(lang); w = L.MainWindow(); w.resize(1200, 800); w.show(); w.open_zverev(); z = w._zverev; app.processEvents()
    m = w.model; n0 = len(m.components); z.place_btn.click(); app.processEvents(); cs = m.components[n0:]; t = z.placed.text()
    ok(lang + ": 40 m gelegt", len(cs) == 11 and "L1 = L1" in t and "C12 = " in t, (len(cs), t, [(c["ref"], c["value"]) for c in cs]))
    ok(lang + ": Werte", [c["value"] for c in cs if c["ref"][0] == "L"] == (["T-50-2, 23 + 3 Wdg.", "T-50-2, 23 Wdg.", "T-50-2, 23 + 3 Wdg."] if lang == "de" else ["T-50-2, 23 + 3 turns", "T-50-2, 23 turns", "T-50-2, 23 + 3 turns"]), [c["value"] for c in cs])
    pins = [tuple(p) for c in cs for p in L.comp_pins(c)] if hasattr(L, "comp_pins") else []
    ok(lang + ": keine doppelten Löcher", len(pins) == len(set(pins)) and all(m.pins_inside(c) for c in cs))
    bx = [L.comp_bbox(c) for c in cs]; ok(lang + ": Gehäuse ganz auf der Platine", all(b[0] >= -.6 and b[1] >= -.6 and b[2] <= m.cols - .4 and b[3] <= m.rows - .4 for b in bx), bx)
    if OUT: w.view.fitInView(w.view.sceneRect(), L.Qt.KeepAspectRatio); app.processEvents(); w.grab().save(f"{OUT}/{lang}_platine.png"); z.grab().save(f"{OUT}/{lang}_dialog.png")
    w.act_undo.trigger(); ok(lang + ": ein Schritt Rückgängig", len(w.model.components) == n0, len(w.model.components)); w.act_redo.trigger() if hasattr(w, "act_redo") else None
    z.l_val.setValue(z.l_val.value() + .1); ok(lang + ": Zuordnung nach Änderung leer", z.placed.text() == "")
    z.core.setCurrentIndex(0); z.place_all(); ok(lang + ": Luftspulen", ("Luftspulen" if lang == "de" else "air coils") in z.placed.text(), z.placed.text())
    z.order.setCurrentIndex(6); [z.place_all() for _ in range(4)]; ok(lang + ": kein Platz wird gemeldet", ("Platz" if lang == "de" else "fitted") in z.placed.text(), z.placed.text())
    z.bw.setValue(5000); ok(lang + ": Knopf aus ohne Entwurf", not z.place_btn.isEnabled()); z.close(); w.model.components[:] = []; w.close() if False else None
ok("keine Fehler", not errs); os._exit(0)
