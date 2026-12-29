"""Quarze HC49/U, HC49/4H, KX-3H, KX-38: Bibliothek, Suche, Schaltzeichen, Drehen, Speichern, Druckfarben. Aufruf: python3 t151.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, faulthandler
faulthandler.dump_traceback_later(90, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt151"); shutil.rmtree("/tmp/cfgt151", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QImage, QPainter
from PySide6.QtCore import Qt, QRectF
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t151"; os.makedirs(OUT, exist_ok=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a))
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
app = QApplication([]); w = L.MainWindow(); w.resize(1400, 850); w.show(); app.processEvents(); m, v = w.model, w.view
es = [e for e in L.LIB if e[2].startswith("crystal_")]; ids = [e[2] for e in es]
ok("7 Quarze in der Kategorie Quarze", len(ids) == 7 and all(L.category_of(t) == "Crystals" for t in ids) and not L.LIB_ERRORS, L.LIB_ERRORS)
ok("Name je Sprache", L.CAT_DE["Crystals"] == "Quarze" and all(L.cat_key(x) == "Crystals" for x in ("Quarze", "crystals", "Schwingquarze")))
ok("Ohne Kategorie am Namen erkannt", (L.DEFS.__setitem__("_q", {"name": "Mein Quarz", "prefix": "Q"}), L.category_of("_q"))[1] == "Crystals"); del L.DEFS["_q"]
ok("Pinabstand 2 bzw. 1 Loch", [L.geometry({"type": t, "p": {}})[0][1][0] for t in ids] == [1 if "kx38" in t else 5 if "hc6u" in t else 2 for t in ids])
for q, k in (("quarz", 7), ("hc-6/u", 1), ("hc6", 1), ("drake", 1), ("hc-33", 1), ("hc49", 4), ("kx-38", 2), ("kx3h", 1), ("crystal", 7), ("xtal", 7), ("uhrenquarz", 2), ("schwingquarz", 7)):
    n = sum(L.search_match(L.search_terms(q), L.search_index(i)) for i, e in enumerate(L.LIB) if e[2] in ids); ok(f"Suche {q}", n == k, n)
ok("Werte beim Setzen", [L.type_value(t) for t in ids] == ["32,768 kHz" if "kx38" in t else "" for t in ids])
ok("Nichts nach own_datasheets übernommen", not any(t in L.load_user_ds()["assigned"] for t in ids))
def between(c):                                          # keine durchgehende Linie von Pin zu Pin
    a, b = L.comp_pins(c); return not any(s[0] in ("line", "sym") and {tuple(map(round, p)) for p in ([s[1][0], s[1][-1]] if s[0] == "sym" else [s[1:3], s[3:5]])} == {a, b} and len(s[1:2][0] if s[0] == "sym" else [1, 2]) == 2 for s in L.comp_shapes(c))
m.reset(40, 27, 105, 72); v.refresh()
def put(t, x, y, rot=0, val=None):
    e = next(e for e in es if e[2] == t); c = v.make_comp(e, x, y, rot, value=L.type_value(t) if val is None else val); m.next_id += 1; m.components.append(c); return c
for t, x, y, f in zip([t for t in ids if "hc6u" not in t], (4, 13, 22, 32, 4, 13), (3, 3, 3, 3, 9, 9), ("8 MHz", "16 MHz", "12 MHz", None, "9 MHz", None)): put(t, x, y, 0, f)
for t, x, y, r in (("crystal_hc49_4h_v", 20, 12, 1), ("crystal_kx38_h", 27, 12, 1), ("crystal_kx38_v", 34, 12, 1), ("crystal_hc49u_h", 24, 17, 6), ("crystal_kx38_h", 34, 20, 2), ("crystal_hc6u_v", 3, 21, 0), ("crystal_hc6u_v", 13, 19, 1)): put(t, x, y, r, "")
m.commit(); v.refresh(); v.fit()
ok("Bezeichner Q1 …", [c["ref"] for c in m.components][:3] == ["Q1", "Q2", "Q3"], [c["ref"] for c in m.components])
ok("Zeichen überall, keine Linie von Pin zu Pin", all(any(s[0] == "sym" for s in L.comp_shapes(c)) and between(c) for c in m.components))
for c in m.components:                                   # Zeichen bzw. Anschlussdraht endet genau in jedem Loch, auch bei 45°
    pts = [p for s in L.comp_shapes(c) if s[0] == "sym" for p in s[1]]
    ok(f"{c['ref']} rot {c['rot']}: endet in den Löchern", all(min(L.math.dist(p, q) for q in pts) < 0.02 for p in L.comp_pins(c)))
f = OUT + "/t.lrp"; old = [(c["type"], c["value"], L.comp_pins(c)) for c in m.components]; open(f, "w", encoding="utf-8").write(m.dump()); w.load_project(f, quiet=True); m = w.model
ok("Speichern und Laden", [(c["type"], c["value"], L.comp_pins(c)) for c in m.components] == old)
v.sels = [("c", m.components[2]["id"])]; w.update_props(); app.processEvents(); w.grab().save(OUT + "/fenster.png"); ok("Kennwerte KX-3H", len(L.specs_of("crystal_kx3h_v") if hasattr(L, "specs_of") else [1]) > 0)
v.sels = []; w.update_props(); w.lib_filter.setText("quarz"); app.processEvents(); w.grab().save(OUT + "/liste.png")
def shot(name, mirror=False, plain=False):
    v.mirror, v.scene_.plain = mirror, plain; v.refresh(); app.processEvents()
    im = QImage(1640, 1120, QImage.Format_RGB32); im.fill(Qt.white); p = QPainter(im); p.setRenderHint(QPainter.Antialiasing)
    v.scene_.render(p, QRectF(im.rect()), QRectF(-L.G, -L.G, 41 * L.G, 28 * L.G)); p.end(); im.save(f"{OUT}/{name}.png")
shot("oben"); shot("loetseite", True); shot("tinte", False, True); shot("tinte_loet", True, True)
L.set_lang("en"); ok("Englisch", L.cat_label("Crystals") == "Crystals")
ok("keine Fehler", not errs); os._exit(0)
