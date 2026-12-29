"""Kategorien Pads, Mikrocontroller-Boards, DDS-Boards und AD9833-Modul. Aufruf: python3 t190.py <Testkopie> new [Bildordner] [alte Kopie bis 25j]"""
import sys, os, shutil, json, subprocess, faulthandler
faulthandler.dump_traceback_later(60, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt190"); shutil.rmtree("/tmp/cfgt190", ignore_errors=True); sys.path.insert(0, sys.argv[1])
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t190"; os.makedirs(OUT, exist_ok=True)
OLD = sys.argv[4] if len(sys.argv) > 4 else None
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a))
if OLD:      # echte alte Projektdatei mit der alten Programmversion schreiben
    code = '''import sys,os; sys.path.insert(0,sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
a=QApplication([]); w=L.MainWindow(); m,v=w.model,w.view
for i,t in enumerate(("mcu_teensy_40","carrier_dip8","breakout_sop8")):
    e=[x for x in L.LIB if x[2]==t]; e=e[0] if e else (L.DEFS[t]["name"],L.DEFS[t]["prefix"],t,{k:s["default"] for k,s in L.DEFS[t].get("params",{}).items()},"")
    c=v.make_comp(e,3+i*12,4,0); m.next_id+=1; m.components.append(c)
open(sys.argv[2],"w",encoding="utf-8").write(m.dump()); os._exit(0)'''
    subprocess.run([sys.executable, "-c", code, OLD, "/tmp/alt25j.lrp"], check=True)
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QLabel
from PySide6.QtGui import QImage, QPainter
from PySide6.QtCore import Qt, QRectF
app = QApplication([]); w = L.MainWindow(); w.resize(1500, 950); w.show(); m, v = w.model, w.view; ok("Bibliothek ohne Fehler", not L.LIB_ERRORS, L.LIB_ERRORS)
per = lambda c: [e for e in L.LIB if L.category_of(e[2]) == c]
ok("Anzahl je Kategorie", [len(per(c)) for c in ("Pads", "Microcontroller boards", "DDS boards", "Breakout boards")] == [24, 10, 1, 0], [len(per(c)) for c in L.CATEGORIES])
ok("Alter Name erkannt", all(L.cat_key(n) == "Pads" for n in ("Breakout boards", "Breakout-Boards", "breakout_boards", "Pads", "Platinen Pads", "Board pads")) and all(L.cat_key(n) == k for n, k in (("ICs", "ICs"), ("ICs (unspezifisch)", "ICs"), ("ICs (generic)", "ICs"), ("IC-Fassungen", "IC sockets"), ("IC sockets", "IC sockets"))))
L.DEFS["mcu_x"] = {"name": "x", "prefix": "U", "category": "Breakout boards"}; ok("Alte MCU-Definition aus Projekt", L.category_of("mcu_x") == "Microcontroller boards"); del L.DEFS["mcu_x"]
def tops(win): return [win.lib.topLevelItem(i).text(0) for i in range(win.lib.topLevelItemCount())]
t = tops(w); ok("Liste deutsch", all(x in t for x in ("Platinen Pads (24)", "IC-Fassungen (11)", "ICs (unspezifisch) (9)", "Mikrocontroller-Boards (10)", "DDS-Boards (1)")) and not any("Breakout" in x for x in t), t)
def found(q): w.lib_filter.setText(q); app.processEvents(); r = tops(w); w.lib_filter.setText(""); return r
ok("Suche", found("ad9833") == ["DDS-Boards (1)"] and len(found("breakout")) == 3 and found("signalgenerator") == ["DDS-Boards (1)"], (found("ad9833"), found("breakout"), found("signalgenerator")))
it = [w.lib.topLevelItem(i) for i in range(w.lib.topLevelItemCount()) if "Mikrocontroller" in w.lib.topLevelItem(i).text(0)][0]; ok("Mikrocontroller ohne Untergruppe", it.childCount() == 10 and not it.child(0).childCount())
def put(e, x, y, rot=0): c = v.make_comp(e, x, y, rot); m.next_id += 1; m.components.append(c); return c
m.reset(39, 27, 100, 70); c = put(per("DDS boards")[0], 6, 10); v.sels = [("c", c["id"])]; w.update_props(); app.processEvents()
ok("Pins", L.comp_pins(c) == [(6 + i, 10) for i in range(7)] and L.comp_pin_names(c) == ["VCC", "DGND", "SDATA", "SCLK", "FSYNC", "AGND", "OUT"], L.comp_pin_names(c)); ok("Wert beim Setzen", L.type_value(c["type"]) == "AD9833")
b = L.comp_bbox(c); ok("Größe 18 × 13 mm", abs((b[2] - b[0]) * 2.54 - 18) < .01 and abs((b[3] - b[1]) * 2.54 - 13) < .01, b)
lab = [x.text() for x in w.param_w.findChildren(QLabel)]; ok("Belegung und Kennwerte in den Eigenschaften", any("SDATA" in x for x in lab) and any("0,65" in x for x in lab), lab)
put(per("DDS boards")[0], 20, 10, 2); m.commit(); v.refresh(); v.fit(); app.processEvents(); w.grab().save(OUT + "/fenster.png")
def shot(name, mirror, plain):
    v.sels = []; v.mirror = mirror; v.scene_.plain = plain; v.refresh(); app.processEvents(); im = QImage(1100, 700, QImage.Format_RGB32); im.fill(Qt.white); p = QPainter(im); p.setRenderHint(QPainter.Antialiasing); v.scene_.render(p, QRectF(im.rect()), QRectF(3 * L.G, 3 * L.G, 22 * L.G, 14 * L.G)); p.end(); im.save(f"{OUT}/{name}.png")
shot("oben", False, False); shot("tinte", False, True); shot("loet", True, False); v.mirror = v.scene_.plain = False
s = m.dump(); m.load_str(s); ok("Speichern und Laden", m.dump() == s)
if OLD:
    s = open("/tmp/alt25j.lrp", encoding="utf-8").read(); m.load_str(s); v.refresh(); ok("Projekt aus v25j öffnet", [c["type"] for c in m.components] == ["mcu_teensy_40", "carrier_dip8", "breakout_sop8"] and all(L.comp_pins(c) for c in m.components)); json.loads(m.dump())
L.set_lang("en"); L.init_library(); w2 = L.MainWindow(); t = tops(w2); ok("Liste englisch", all(x in t for x in ("Board pads (24)", "IC sockets (11)", "ICs (generic) (9)", "Microcontroller boards (10)", "DDS boards (1)")), t); ok("Englischer Name", L.NAME_EN.get("AD9833-Modul (7 Stifte, 18 × 13 mm)", "").startswith("AD9833 module"))
ok("Keine Ausnahmen", not errs, errs); print("fertig", flush=True); os._exit(0)
