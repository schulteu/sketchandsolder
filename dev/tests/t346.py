"""Ferrit-Ringkerne FT23 bis FT240: Bauteilliste, Suche, Kennwerte, Ablegen aus dem Verstärker-Rechner, alte Projekte, DE/EN. Aufruf: python3 t346.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, math, faulthandler
faulthandler.dump_traceback_later(120, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt346"); shutil.rmtree("/tmp/cfgt346", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QImage, QPainter
from PySide6.QtWidgets import QApplication, QLabel
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a)); OUT = sys.argv[3] if len(sys.argv) > 3 else None
app = QApplication([]); w = L.MainWindow(); w.resize(1500, 1000); w.show(); m, v = w.model, w.view; m.reset(60, 40, 156, 105); FE = "ringkern_ferrit_amidon"
def pump(n=10):
    for _ in range(n): app.processEvents()
ents = [(i, e) for i, e in enumerate(L.LIB) if e[2] == FE]
ok("16 Größen mit einer und zwei Wicklungen in Induktivitäten", len(ents) == 2 * len(L.FERRITE_CORES) == 32 and L.category_of(FE) == "Inductors" and all(L.LIB_GROUP[i] == "Ferrit-Ringkerne (Amidon)" for i, _ in ents))
ok("Bibliothek passt zu FERRITE_CORES", all(tuple(e[3][k] for k in ("da", "di", "h")) == tuple(round(x * 10) for x in L.FERRITE_CORES[e[0].split()[1]]) for _, e in ents))
for lang, cat, grp in (("de", "Induktivitäten", "Ferrit-Ringkerne (Amidon)"), ("en", "Inductors", "Ferrite toroids (Amidon)")):
    L.set_lang(lang); w.lib_filter.setText(""); w.fill_library() if hasattr(w, "fill_library") else w.lib_filter.setText("ferrit"); pump()
    tops = {w.lib.topLevelItem(i).text(0).rsplit(" (", 1)[0]: w.lib.topLevelItem(i) for i in range(w.lib.topLevelItemCount())}; t = tops[cat]
    ok(f"{lang}: Untergruppe", any(t.child(i).text(0) == grp + " (32)" for i in range(t.childCount())), [t.child(i).text(0) for i in range(t.childCount())])
L.set_lang("de")
hit = lambda q: {L.LIB[i][0] for i in range(len(L.LIB)) if L.search_match(L.search_terms(q), L.search_index(i))}
ok("Suche", {"Ferritkern FT37", "Ferritkern FT37 (2 Wicklungen, Übertrager)"} <= hit("ft-37") and "Ferritkern FT50A" in hit("FT50A") and "Ferritkern FT240" in hit("ferrite toroid") and len(hit("ferrit übertrager")) >= 16)
for c, (a, i, h) in L.FERRITE_CORES.items():
    ok(f"{c}: Maße, mindestens ein AL-Wert", a > i > h / 5 and any(c in r for r in L.FERRITE_AL.values()))
bad = [(mt, c, al) for mt, r in L.FERRITE_AL.items() for c, al in r.items() if abs(al / (.2 * L.FERRITE_MATERIALS[mt][0] * L.FERRITE_CORES[c][2] * math.log(L.FERRITE_CORES[c][0] / L.FERRITE_CORES[c][1])) - 1) > .3]
ok("AL-Werte passen zu Maßen und Permeabilität", not bad, bad)
P = lambda c: next(e[3] for _, e in ents if e[0] == "Ferritkern " + c)
al = lambda c, val: [(r[0], r[2]) for r in L.specs_of(FE, val, P(c))[1] if r[0].startswith("AL")]
ok("Ohne Material: alle", len(al("FT37", "")) == 11 and "FT37-43" in L.specs_of(FE, "", P("FT37"))[0], al("FT37", ""))
ok("FT37-43: Wert von Fair-Rite", [x[1] for x in al("FT37", "FT37-43, 12 + 4 Wdg.")] == ["350"] == [x[1] for x in al("FT37", "FT-37-43")], al("FT37", "FT37-43"))
ok("Schreibweisen", [x[1] for x in al("FT50A", "FT-50-A-61")] == ["75"] == [x[1] for x in al("FT50A", "ft50a-61")] and len(al("FT50", "FT50A-61")) > 5 and len(al("FT37", "FT37-999")) == 11)
ok("FT87 nach Fair-Rite, 31 berechnet, FT150 nur 93", [x[1] for x in al("FT87", "")] == ["911", "485", "75", "24", "3025", "1305"] and "berechnet" in al("FT87", "")[0][0] and "berechnet" not in al("FT87", "")[1][0] and "FT150-93" in L.specs_of(FE, "", P("FT150"))[0])
ok("Fremde Maße: keine Kennwerte", not L.specs_of(FE, "FT37-43", dict(P("FT37"), da=99))[1])
ok("Altes Projekt: Eisenpulver-Bauteil mit FT37-43", [r[2] for r in L.specs_of("ringkern_amidon", "FT37-43, 12 + 4 Wdg.", dict(da=95, di=48, h=32))[1]][-1:] == ["350"] and not L.specs_of("ringkern_amidon", "x", dict(da=95, di=48, h=32))[1])
L.LANG = "en"; note, rows = L.specs_of(FE, "", P("FT50")); L.LANG = "de"; txt = note + str(rows); ok("Englisch", not any(x in txt for x in ("breitband", "Liste", "berechnet", "Wdg", "Quelle", "ä", "ü")) and "0.5–30 MHz" in txt, txt)
ok("Rechner und Kennwerte aus einer Tabelle", all(x[3] == L.FERRITE_AL[43][k[:-3]] and x[:3] == L.FERRITE_CORES[k[:-3]] for k, x in L.AMP_FERRITE.items()))
for name in L.AMP_FERRITE:
    e = L.amp_coil_part(dict(core=name, load="trafo")); ok(f"{name}: richtiger Kern für die Platine", e[2] == FE and e[0] == f"Ferritkern {name[:-3]} (2 Wicklungen, Übertrager)" and e[3] == next(q[3] for _, q in ents if q[0] == e[0]), e)
ok("Schwingkreis weiter auf Eisenpulver", L.amp_coil_part(dict(core="T-50-6", load="tank"))[2] == "ringkern_amidon")
def put(name, x, y, val=""):
    c = v.make_comp(next(e for e in L.LIB if e[0] == name), x, y, 0, value=val); m.next_id += 1; m.components.append(c); m.commit(); return c
seen = []
for _, e in ents:
    c = v.make_comp(e, 20, 20, 0, value=""); p = L.comp_pins(c)
    if len(p) != 2 * e[3]["windings"] or len(set(p)) != len(p) or any(x != int(x) or y != int(y) for x, y in p): seen.append((e[0], p))
ok("Anschlüsse im Raster, keine doppelt", not seen, seen)
put("Ferritkern FT23", 3, 6, "FT23-43"); put("Ferritkern FT37 (2 Wicklungen, Übertrager)", 9, 8, "FT37-43"); put("Ferritkern FT50", 17, 8, "FT50-61"); put("Ringkern T-50 (2 Wicklungen, Bandfilter)", 26, 8, "T-50-2")
put("Ferritkern FT114 (2 Wicklungen, Übertrager)", 5, 25, "FT114-43"); q = put("Ferritkern FT240", 22, 37, "FT240-43"); s = m.dump(); m.load_str(s); ok("Speichern und Laden", m.dump() == s and len(m.components) == 6)
c = m.components[1]; v.sels = [("c", c["id"])]; v.refresh(); w.update_props(); pump(30); t = w.param_w.findChild(QLabel, "specs_table"); ok("Tabelle in den Eigenschaften", t is not None and "350" in t.text() and "420" not in t.text())
w.lib_filter.setText("ft"); w.lib_filter.setText("ferritkern"); pump()
if OUT:
    os.makedirs(OUT, exist_ok=True); w.grab().save(OUT + "/fenster.png")
    def shot(name):
        r = v.scene_.board_rect(); im = QImage(int(r.width() * 1.2), int(r.height() * 1.2), QImage.Format_RGB32); im.fill(Qt.white); p = QPainter(im); p.setRenderHint(QPainter.Antialiasing); v.scene_.render(p, QRectF(im.rect()), r); p.end(); im.save(f"{OUT}/{name}.png")
    v.sels = []; v.refresh(); shot("oben"); v.scene_.plain = True; v.refresh(); shot("tinte"); v.scene_.plain = False
    v.set_mirror(True); v.refresh(); shot("loet"); v.set_mirror(False)
ok("keine Programmfehler", not errs, errs[:2]); os._exit(0)
