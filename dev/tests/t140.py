"""NF-Verstärker (Kategorie, LM386, TDA2003) und Anschlussbelegung in den Eigenschaften. Aufruf: python3 t140.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, json, faulthandler
faulthandler.dump_traceback_later(90, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt140"); shutil.rmtree("/tmp/cfgt140", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtCore import QPointF, Qt
from PySide6.QtWidgets import QApplication, QLabel, QPushButton
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t140"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n, flush=True)
app = QApplication([]); w = L.MainWindow(); w.resize(1400, 850); w.show(); app.processEvents(); m, v = w.model, w.view
def put(tid, x, y):
    c = v.make_comp(next(e for e in L.LIB if e[2] == tid), x, y, 0, value=L.type_value(tid)); m.next_id += 1; m.components.append(c); m.commit(); v.refresh(); return c
def select(c): v.sels = [("c", c["id"])]; w.update_props(); app.processEvents(); return w.findChild(QLabel, "pinout_table")
def fits(t): return t.height() >= t.heightForWidth(t.width()) and t.mapTo(w.param_w, t.rect().bottomLeft()).y() <= w.param_w.height()
def btn(): return [b for b in w.param_w.findChildren(QPushButton) if b.text() == L.T("Pinbelegung …")]
CAT = "Audio amplifiers"; ids = ["audio_lm386_dip8", "audio_tda2003_v", "audio_tda2003_h", "audio_tda2030a_v", "audio_tda2002_v", "audio_tda2002_h", "audio_tda1519c_sil9p"]
ok("Kategorie deutsch/englisch", L.cat_label(CAT) == "NF-Verstärker" and L.cat_key("nf-verstärker") == CAT and L.cat_folder(CAT) == "audio_amplifiers")
ok("Sieben Bauteile darin", [e[2] for e in L.LIB if L.category_of(e[2]) == CAT] == ids)
for q in ("lm386", "tda2003", "nf-verstärker", "audio", "endstufe"):
    w.lib_filter.setText(q); app.processEvents(); ok(f"Suche {q}", any(L.search_match(L.search_terms(q), L.search_index(i)) for i, e in enumerate(L.LIB) if e[2] in ids) and w.lib.topLevelItemCount() >= 1)
w.lib_filter.setText(""); m.reset(39, 27, 100, 70); v.refresh(); v.fit()
a, b, c = put(ids[0], 4, 5), put(ids[1], 14, 10), put(ids[2], 24, 14)
ok("Werte", [x["value"] for x in (a, b, c)] == ["LM386", "TDA2003", "TDA2003"])
at = {n: p for p, n in zip(L.comp_pins(a), L.comp_pin_names(a))}
pins = L.comp_pins(a); ok("DIP-8 wie das generische Gehäuse", [(x - pins[0][0], y - pins[0][1]) for x, y in pins] == [(x - q[0][0], y - q[0][1]) for q in [L.geometry({"type": "ic_dip_schmal", "p": {"n": 8}})[0]] for x, y in q])
t = select(a); ok("LM386: Tabelle mit Nummer, ohne Knopf", t and "Anschlussbelegung" in t.text() and ">Pin<" in t.text() and "Nichtinvertierender Eingang" in t.text() and not btn())
w.grab().save(OUT + "/lm386.png"); t = select(b); ok("TDA2003: Pin 5 Versorgung", ">5</td><td" in t.text() and "Versorgungsspannung" in t.text()); app.processEvents(); ok("Tabelle nicht abgeschnitten", fits(t)); w.grab().save(OUT + "/tda.png")
w.resize(1100, 520); app.processEvents(); app.processEvents(); ok("Kleines Fenster: Eigenschaften rollen", fits(t) and w.height() == 520); w.grab().save(OUT + "/klein.png"); w.resize(1400, 850)
def first(cat, part): return next(e[2] for e in L.LIB if part in e[0] and L.category_of(e[2]) == cat)
t = select(put(first("Transistors and FETs", "BC546"), 5, 16)); ok("BC547: ohne Pin-Spalte", t and ">Pin<" not in t.text() and "Kollektor" in t.text())
t = select(put(first("Transistors and FETs", "MPSH10"), 10, 16)); ok("MPSH10: Hinweis unsicher", "Unsicher" in t.text())
t = select(put(first("Voltage regulators", "7805"), 15, 20)); ok("7805 mit Nummern", ">1</td><td" in t.text() and "Eingang" in t.text())
m.reset(39, 27, 100, 70); t = select(put(first("Microcontroller boards", "ESP32-DevKitC V4"), 5, 5)); ok("Großes Board: Knopf statt Tabelle", not [x for x in w.param_w.findChildren(QLabel, "pinout_table")] and btn()); m.components.clear(); a, b, c = put(ids[0], 4, 5), put(ids[1], 14, 10), put(ids[2], 24, 14)
nopin = [e[2] for e in L.LIB if L.is_generic(e[2])]; ok("Generische ohne Tabelle", not any(L.pinout_of(t)[1] for t in nopin))
bad = [e[0] for e in L.LIB for no, r in [L.pinout_of(e[2])] if r and 1 < len(r) <= 16 and {x[1] for x in r} != set(L.geometry({"type": e[2], "p": {k: s["default"] for k, s in (L.DEFS[e[2]].get("params") or {}).items()}})[2])]
ok("Tabellen passen zu den Pinnamen", not bad or print(bad))
d = put(ids[3], 32, 22); t = select(d); s = w.findChild(QLabel, "specs_table")
ok("TDA2030A: Wert, −VS statt GND, Kennwerte", d["value"] == "TDA2030A" and L.comp_pin_names(d) == ["+IN", "−IN", "−VS", "OUT", "+VS"] and "GND" not in t.text() and "Kühlfahne" in t.text() and s and "Klirrfaktor" in s.text() and "0,08" in s.text() and "GND" not in [x[3] for x in L.comp_shapes(d) if x[0] == "text"])
w.grab().save(OUT + "/tda2030a.png")
for c_, want in ((a, ("Ausgangsleistung", "N-4, 16 V, 32 Ω", "0,2", "1,25")), (b, ("7,5", "39,3", "Wirkungsgrad")), (c, ("7,5", "39,3", "Wirkungsgrad"))):
    select(c_); [app.processEvents() for _ in range(5)]; s = w.findChild(QLabel, "specs_table"); ok("Kennwerte " + c_["value"], s and all(x in s.text() for x in want) and fits(s)); w.grab().save(f"{OUT}/kenn_{c_['type']}.png")
v.sels = []; w.update_props(); app.processEvents(); ok("Abgewählt: Tabelle weg", not [x for x in w.findChildren(QLabel, "pinout_table") if x.isVisible()])
v.fit(); app.processEvents(); v.grab().save(OUT + "/oben.png")
v.scale(3, 3); v.centerOn(QPointF(16 * L.G, 9 * L.G)); app.processEvents(); v.grab().save(OUT + "/nah.png")
f = OUT + "/t.lrp"; open(f, "w", encoding="utf-8").write(m.to_json() if hasattr(m, "to_json") else "{}")
L.set_lang("en"); w2 = L.MainWindow(m); w2.resize(1400, 850); w2.show(); w2.view.fit(); w2.view.sels = [("c", b["id"])]; w2.update_props(); app.processEvents()
t = w2.findChild(QLabel, "pinout_table"); ok("Englisch", t and "Pinout" in t.text() and "Non-inverting input" in t.text() and "Function" in t.text()); w2.grab().save(OUT + "/en.png"); os._exit(0)
