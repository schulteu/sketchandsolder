"""Taster und Drehschalter (Kategorie, Pins, Rastermaß, offene Pins, Bestellnummern). Aufruf: python3 t410.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, math, faulthandler
faulthandler.dump_traceback_later(90, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt410"); shutil.rmtree("/tmp/cfgt410", ignore_errors=True); sys.path.insert(0, sys.argv[1])
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t410"; os.makedirs(OUT, exist_ok=True)
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a))
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QLabel
from PySide6.QtGui import QImage, QPainter
from PySide6.QtCore import Qt, QRectF
app = QApplication([]); w = L.MainWindow(); w.resize(1500, 1000); w.show(); m, v = w.model, w.view
CAT = "Switches"; E = {e[2]: e for e in L.LIB if L.category_of(e[2]) == CAT}
ok("Bibliothek ohne Fehler, 7 Bauteile", not L.LIB_ERRORS and list(E) == ["switch_tact_6x6", "switch_schurter_mtg", "switch_schurter_mtg_45", "switch_lorlin_ck_1p12", "switch_lorlin_ck_2p6", "switch_lorlin_ck_3p4", "switch_lorlin_ck_4p3"], (L.LIB_ERRORS, list(E)))
ok("Kategorie", L.cat_label(CAT) == "Taster und Schalter" and L.cat_key("Taster") == CAT and L.cat_folder(CAT) == "switches")
tree = lambda win: [win.lib.topLevelItem(i).text(0) for i in range(win.lib.topLevelItemCount())]
for q, n in (("taster", 3), ("drehschalter", 4), ("lorlin", 4), ("1241.1022", 3), ("kurzhubtaster", 1)):
    w.lib_filter.setText(q); app.processEvents(); hit = [t for t in tree(w) if t.startswith("Taster und Schalter")]; ok("Suche " + q, hit and int(hit[0].split("(")[1][:-1]) >= n, tree(w))
w.lib_filter.setText(""); m.reset(39, 27, 100, 70); C = {}
for tid, x, y in (("switch_tact_6x6", 2, 3), ("switch_schurter_mtg", 9, 3), ("switch_schurter_mtg_45", 18, 5), ("switch_lorlin_ck_1p12", 6, 14), ("switch_lorlin_ck_2p6", 18, 16), ("switch_lorlin_ck_3p4", 30, 7), ("switch_lorlin_ck_4p3", 30, 19)):
    c = v.make_comp(E[tid], x, y, 0, value=L.type_value(tid)); m.next_id += 1; m.components.append(c); C[tid] = c
m.commit(); v.refresh()
pos = lambda c: {n: ((x - c["x"]) * 2.54, (y - c["y"]) * 2.54) for (x, y), n in zip(L.comp_pins(c), L.comp_pin_names(c))}
p = pos(C["switch_tact_6x6"]); ok("Kurzhubtaster höchstens 0,65 mm neben 6,5 × 4,5 mm", all(math.dist(p[n], (3.81 + sx * 3.25, 2.54 + sy * 2.25)) < .65 for n, sx, sy in (("1a", -1, -1), ("1b", 1, -1), ("2a", -1, 1), ("2b", 1, 1))), p)
p = pos(C["switch_schurter_mtg"]); ok("Schurter gerade: Ecke und Zapfen 7,62 mm", p["1"] == (0, 0) and p["H1"] == (7.62, 0) and p["H2"] == (0, 7.62), p)
p = pos(C["switch_schurter_mtg_45"]); s = 3.81 * 2 ** .5; ok("Schurter 45°: höchstens 0,35 mm daneben", all(math.dist(p[n], t) < .35 for n, t in (("1", (0, -s)), ("2", (0, 0)), ("H1", (s, 0)), ("H2", (-s, 0)))), p)
for n, tid in enumerate(list(E)[3:], 1):
    p = pos(C[tid]); dev = [math.dist(p[str(k)], (-11.1 * math.sin(math.radians(30 * k - 15)), 11.1 * math.cos(math.radians(30 * k - 15)))) for k in range(1, 13)]
    ok(f"Lorlin {n}-polig: 12 + {n} Pins, höchstens 0,66 mm daneben, alle verschieden", len(p) == 12 + n == len(set(p.values())) and max(dev) < .66, (len(p), max(dev)))
    poles = [r for r in L.DEFS[tid]["pinout"][n:]]; ok(f"Lorlin {n}-polig: Belegung", len(L.DEFS[tid]["pinout"]) == 12 + n and {q["name"] for q in L.DEFS[tid]["pinout"]} == set(p) and sum("Stellung 1" == q["func"].split(", ")[1] for q in poles) == n)
nos = [o["no"] for tid in E if tid != "switch_schurter_mtg_45" for o in L.DEFS[tid]["orders"]]; ok("80 Bestellnummern, keine doppelt", len(nos) == len(set(nos)) == 6 + 2 + 72, len(nos))
# Offene Pins: H1/H2 zählen nie, beim Kurzhubtaster genügt je ein Anschluss des Paars
open_ = lambda c: [L.comp_pin_names(c)[k] for i, k in L.find_open_pins(m)[0] if i == c["id"]]
t, g = C["switch_tact_6x6"], C["switch_schurter_mtg"]; ok("Zapfen zählen nicht als offen", open_(g) == ["1", "2"], open_(g)); ok("alle vier offen", open_(t) == ["1a", "1b", "2a", "2b"], open_(t))
a, b = L.comp_pins(t)[0], L.comp_pins(g)[0]; m.wires.append({"layer": "top", "a": list(a), "b": list(b), "color": "#d03030"}); m.commit(); v.refresh()
ok("ein Anschluss des Paars genügt", open_(t) == ["2a", "2b"] and open_(g) == ["2"], (open_(t), open_(g))); m.wires.clear(); m.commit()
ok("Beinchen nicht spreizbar", not any(L.can_splay(L.comp_pins(c), L.DEFS[c["type"]]) for c in C.values()))
for tid in ("switch_tact_6x6", "switch_schurter_mtg", "switch_lorlin_ck_4p3"):
    v.sels = [("c", C[tid]["id"])]; w.update_props(); [app.processEvents() for _ in range(5)]
    ok("Belegung und Kennwerte " + tid, w.findChild(QLabel, "pinout_table") and w.findChild(QLabel, "specs_table")); w.grab().save(f"{OUT}/fenster_{tid}.png")
rows = lambda val: [r[0] for r in L.specs_of("switch_schurter_mtg", val)[1]]; ok("Kennwerte beider Schurter-Typen", any("1241.1022" in r for r in rows("MTG")) and any("1241.1072" in r for r in rows("MTG")), rows("MTG"))
def shot(name, mirror, plain):
    v.sels = []; v.mirror = mirror; v.scene_.plain = plain; v.refresh(); app.processEvents(); im = QImage(1600, 1120, QImage.Format_RGB32); im.fill(Qt.white); q = QPainter(im); q.setRenderHint(QPainter.Antialiasing); v.scene_.render(q, QRectF(im.rect()), QRectF(-1 * L.G, -1 * L.G, 40 * L.G, 28 * L.G)); q.end(); im.save(f"{OUT}/{name}.png")
shot("oben", False, False); shot("tinte", False, True); shot("loet", True, False); v.mirror = v.scene_.plain = False
s = m.dump(); m.load_str(s); ok("Speichern und Laden", m.dump() == s)
L.set_lang("en"); L.init_library(); w2 = L.MainWindow(); ok("Englisch", "Switches (7)" in tree(w2) and "Common" in L.DEFS["switch_lorlin_ck_1p12"]["pinout"][0]["func_en"] and "height" in L.orders_of("switch_tact_6x6")[0][1])
ok("keine Fehler", not errs); os._exit(0)
