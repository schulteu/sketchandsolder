"""Steckfassung für Widerstände (zwei Kontakte): eingesteckt, mitgehen, offene Pins, Stückliste, alte Quarzfassung unverändert. Aufruf: python3 t450.py <Testkopie> new"""
import sys, os, shutil, faulthandler
faulthandler.dump_traceback_later(90, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt450"); shutil.rmtree("/tmp/cfgt450", ignore_errors=True); sys.path.insert(0, sys.argv[1])
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a))
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
app = QApplication([]); w = L.MainWindow(); w.resize(1300, 850); w.show(); app.processEvents(); m, v = w.model, w.view
R, S = "widerstand_0207_0_25_0_6_w_liegend", "socket_two_contacts"
def put(tid, x, y, rot=0, value="", **p):
    c = v.make_comp(next(t for t in L.LIB if t[2] == tid), x, y, rot, value=value); c["p"].update(p); m.next_id += 1; m.components.append(c); m.commit(); v.refresh(); return c
ok("In der Bibliothek, Kategorie Widerstände", not L.LIB_ERRORS and L.category_of(S) == "Resistors" and sum(t[2] == S for t in L.LIB) == 1)
m.reset(40, 30, 104, 78); s = put(S, 10, 10); ok("Leere Fassung: 2 offene Pins, Name XR1", len(L.find_open_pins(m)[0]) == 2 and v.name_lines(s) == ["XR1"], v.name_lines(s))
r = put(R, 10, 10, value="12k"); ok("Widerstand eingesteckt", L.seated_ics(m, s) == [r]); ok("Nur der Widerstand hat offene Pins", sorted(L.find_open_pins(m)[0]) == [(r["id"], 0), (r["id"], 1)])
ok("Nur der Name des Widerstands", v.name_lines(s) == [] and v.name_lines(r) == ["R1", "12k"]); ok("Klick: Rand = Fassung, Mitte = Widerstand", v.hit(9.6, 9.6) == ("c", s["id"]) and v.hit(12, 10) == ("c", r["id"]))
v.sels = [("c", s["id"])]; w.update_props(); a = w.info.text(); ok("Widerstand geht mit", ("c", r["id"]) in v.move_items()); v.sels = [("c", r["id"])]; w.update_props(); ok("Eigenschaften", "Eingesteckt: R1 12k" in a and "Steckt in Fassung XR1" in w.info.text())
ok("Stückliste nennt beide", "Steckfassung für Widerstand" in w.bom_text() and "12k" in w.bom_text())
p = L.comp_pins(r); m.wires.append({"a": list(p[0]), "b": list(p[1]), "layer": "bot", "color": "#e8923a"}); m.commit(); ok("Brücke am selben Widerstand zählt nicht als Verbindung", len(L.find_open_pins(m)[0]) == 2); m.wires.clear()
r["x"] += 1; m.commit(); ok("Daneben: nicht eingesteckt", L.seated_ics(m, s) == []); r["x"] -= 1
m.components.remove(r); r = put(R, 14, 10, 4, "24k"); ok("Andersherum gesteckt", L.seated_ics(m, s) == [r]); m.components.remove(r)
c = put("cap", 10, 10, value="47n", span=4); ok("Kondensator geht auch", L.seated_ics(m, s) == [c]); m.components.remove(c)
q = put("socket_hc6u", 20, 20); c = put(R, 20, 20, value="1k", span=5); ok("Quarzfassung nimmt weiter nur Quarze", L.comp_pins(q) == L.comp_pins(c) and L.seated_ics(m, q) == [])
r = put(R, 10, 10, value="12k"); w.load_project_text = None; f = "/tmp/cfgt450.lrp"; open(f, "w", encoding="utf-8").write(m.dump()); w.load_project(f, quiet=True); m = w.model; ok("Speichern und Laden", len(L.seated_ics(m, m.comp(s["id"]))) == 1)
w.switch_language("en"); ok("Englischer Name", L.T("Steckfassung für Widerstand (2 Kontakte)") == "Plug-in socket for resistor (2 contacts)", L.T("Steckfassung für Widerstand (2 Kontakte)"))
ok("Keine Programmfehler", not errs, errs)
L.QSettings(*L.SETTINGS).setValue("lang", "de"); sys.stdout.flush(); os._exit(0)
