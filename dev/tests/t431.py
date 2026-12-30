"""Warnung bei schrägen Lötbahnen, die sich kreuzen oder fremde Lötstellen berühren. Aufruf: python3 t431.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, faulthandler
faulthandler.dump_traceback_later(90, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt431"); shutil.rmtree("/tmp/cfgt431", ignore_errors=True); sys.path.insert(0, sys.argv[1])
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t431"; os.makedirs(OUT, exist_ok=True)
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a))
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
app = QApplication([]); w = L.MainWindow(); w.resize(1300, 850); w.show(); m = w.model; v = w.view
def board(kind="dot"): m.reset(L.holes_for(100), L.holes_for(80), 100, 80); m.kind, m.strip_dir = kind, "h"; m.hist = [m.dump()]; m.hi = 0; v.sel = None; v.refresh(); w.update_props()
def pin(x, y, val): c = v.make_comp(next(t for t in L.LIB if t[2] == "connection_pin"), x, y, 0, value=val); m.next_id += 1; m.components.append(c); return c
def wire(a, b, layer="bot"): m.wires.append({"a": list(a), "b": list(b), "color": "#e63946", "layer": layer})
def go(): v.commit(); app.processEvents(); return L.find_crossings(m)
def two(a="+250 V", b="GND", kind="dot"): board(kind); pin(5, 5, a); pin(5, 15, b); wire((5, 5), (20, 12)); wire((5, 15), (20, 6))
two(); f = go(); ok("Kreuzung +250 V / GND: sicherer Kurzschluss", len(f) == 1 and f[0]["short"] and not f[0]["touch"] and abs(f[0]["cross"][0] - 14.375) < 0.01 and abs(f[0]["cross"][1] - 9.375) < 0.01, f)
ok("Knopf rot mit Bezeichnern", w.short_btn.isVisible() and "Lötbahnen kreuzen sich: " in w.short_btn.text() and "+250 V" in w.short_btn.text() and "b00020" in w.short_btn.styleSheet(), w.short_btn.text())
w.check_shorts(); app.processEvents(); d = w._shorts_dlg; t = d.list.item(0).text(); ok("Fenster nennt die Stelle, Weg markiert", d.list.count() == 1 and "Spalte 15, Zeile 10" in t and v.short_hl == f[0]["path"], t); d.grab().save(OUT + "/fenster.png"); v.fit(); w.grab().save(OUT + "/platine.png")
seen = []; ex = L.QMessageBox.exec; L.QMessageBox.exec = lambda b: seen.append(b.text()); r = w.confirm_print(); L.QMessageBox.exec = ex; ok("Hinweis vor dem Drucken", not r and "kreuzen sich" in seen[0] and seen[0].startswith("Bitte prüfe"), seen)
two("HF-Eingang", "HF-Ausgang"); f = go(); ok("Andere Funktionen: prüfen, braun", len(f) == 1 and not f[0]["short"] and "8a4b00" in w.short_btn.styleSheet())
two("GND", "Masse"); wire((5, 5), (5, 15)); ok("Gleiches Netz zählt nicht", go() == [] and not w.short_btn.isVisible() and d.list.count() == 0)
two(); m.wires[1]["layer"] = "top"; ok("Draht oben kreuzt nicht", go() == [])
board(); wire((5, 5), (15, 15)); wire((5, 15), (15, 5)); wire((20, 5), (20, 15)); wire((18, 10), (25, 10)); ok("Gerade und 45°: wie bisher im Netz, keine Meldung", go() == [])
board(); wire((5, 10), (20, 10)); wire((8, 5), (11, 15)); f = go(); ok("Schräg gegen gerade, Bahnen ohne Pin", len(f) == 1 and "Bahn ohne Pin" in L.crossing_title(m, f[0]), f)
board(); pin(5, 5, "+250 V"); a = pin(7, 9, "GND"); wire((5, 5), (9, 13)); wire((5, 5), (8, 11)); m.wires.pop(0); f = go(); ok("Bahn genau über fremder Lötstelle", len(f) == 1 and f[0]["touch"] and f[0]["short"] and f[0]["cross"] == (7, 9), f)
ok("Titel Lötstelle", L.crossing_title(m, f[0]).startswith("Lötbahn berührt eine Lötstelle: ") and w.short_btn.text().startswith("Lötbahn berührt"))
board(); pin(5, 5, "+250 V"); pin(7, 5, "GND"); wire((5, 5), (8, 11)); ok("Abstand reicht: keine Meldung", go() == [])
two(kind="strip"); ok("Streifenraster", any(not x["touch"] for x in go())); two(kind="pad"); ok("Pad-Platine: Bahn gegen Bahn", len(go()) == 1)
two(); go(); d0 = m.dump(); p = f"{OUT}/k.lrp"; open(p, "w", encoding="utf-8").write(d0); w.load_project(p, quiet=True); app.processEvents(); ok("Nach dem Laden, Datei unverändert", w.short_btn.isVisible() and '"cross"' not in m.dump() and len(w.shorts) == 1)
m.wires[1]["b"] = [20, 15]; go(); ok("Verlegt: Meldung weg", not w.short_btn.isVisible() and w.shorts == []); w.undo(); app.processEvents(); ok("Rückgängig: Meldung wieder da", w.short_btn.isVisible())
w.switch_language("en"); e = app._main_window; app.processEvents(); e.check_shorts(); t = e._shorts_dlg.list.item(0).text(); ok("Englisch", t.startswith("Solder traces cross: ") and "column 15, row 10" in t, t)
ok("Keine Programmfehler", not errs, errs)
L.QSettings(*L.SETTINGS).setValue("lang", "de"); sys.stdout.flush(); os._exit(0)
