"""Bestellnummer der Drehgeber aus Liste wählen. Aufruf: python3 t201.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, faulthandler, re
faulthandler.dump_traceback_later(60, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt201"); shutil.rmtree("/tmp/cfgt201", ignore_errors=True); sys.path.insert(0, sys.argv[1])
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t201"; os.makedirs(OUT, exist_ok=True)
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a))
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QComboBox, QLabel
from PySide6.QtCore import QPoint, QPointF, Qt
from PySide6.QtGui import QWheelEvent
app = QApplication([]); w = L.MainWindow(); w.resize(1500, 1000); w.show(); m, v = w.model, w.view; m.reset(39, 27, 100, 70)
def go(): [app.processEvents() for _ in range(6)]
def box(): r = w.param_w.findChildren(QComboBox, "order_box"); return r[-1] if r else None
def put(tid, x):
    c = v.make_comp(next(e for e in L.LIB if e[2] == tid), x, 8, 0, value=L.type_value(tid)); m.next_id += 1; m.components.append(c); m.commit(); v.refresh(); return c["id"]
ids = ["encoder_ec12e_shaft", "encoder_ec12e_bushing", "encoder_ec12e_hollow", "encoder_ec12d"]; nos = [n for t in ids for n, _x in L.orders_of(t)]
ok("27 Nummern, keine doppelt, alle mit Text", [len(L.orders_of(t)) for t in ids] == [14, 7, 4, 2] and len(set(nos)) == 27 and all(x for t in ids for _n, x in L.orders_of(t)), [len(L.orders_of(t)) for t in ids])
i = put(ids[0], 5); j = put(ids[3], 20); C = lambda k=i: m.comp(k)
v.sels = [("c", i)]; w.update_props(); go(); b = box(); ok("Liste da, nichts gewählt", b and b.count() == 15 and b.currentIndex() == 0)
b.setCurrentIndex(b.findData("EC12E24204A8")); go(); ok("Nummer wird Wert", C()["value"] == "EC12E24204A8" and w.val_edit.text() == "EC12E24204A8" and box().currentData() == "EC12E24204A8")
ok("Beschreibung", "20 mm, 24 Rasten, 24 Impulse" in [x.text() for x in w.param_w.findChildren(QLabel, "order_info")]); w.grab().save(OUT + "/fenster.png")
b = box(); ev = QWheelEvent(QPointF(5, 5), QPointF(5, 5), QPoint(), QPoint(0, -120), Qt.NoButton, Qt.NoModifier, Qt.NoScrollPhase, False); app.sendEvent(b, ev); go(); ok("Mausrad ändert nichts", C()["value"] == "EC12E24204A8")
b.showPopup(); go(); b.view().window().grab().save(OUT + "/liste.png"); b.hidePopup()
ok("Stückliste", "EC12E24204A8" in w.bom_text())
v.undo(); go(); ok("Rückgängig", C()["value"] == "EC12E"); v.redo(); go(); ok("Wiederholen", C()["value"] == "EC12E24204A8")
v.sels = [("c", i)]; w.update_props(); go(); w.val_edit.setText("Eigener"); w.apply_props(); go(); ok("Eigener Text bleibt, Liste „nicht gewählt“", C()["value"] == "Eigener" and box().currentIndex() == 0)
w.val_edit.setText("EC12E1220405"); w.apply_props(); go(); ok("Getippte Nummer erkannt", box().currentData() == "EC12E1220405")
s = m.dump(); m.load_str(s); ok("Speichern und Laden", C()["value"] == "EC12E1220405" and m.dump() == s)
v.sels = [("c", i)]; w.update_props(); go(); box().setCurrentIndex(0); go(); ok("Zurück auf Typbezeichnung", C()["value"] == "EC12E")
v.sels = [("c", j)]; w.update_props(); go(); ok("EC12D", box().count() == 3)
r = put(next(e[2] for e in L.LIB if L.category_of(e[2]) == "Resistors"), 28); v.sels = [("c", r)]; w.update_props(); go(); ok("Andere Bauteile ohne Liste", not [x for x in w.param_w.findChildren(QComboBox, "order_box") if x.isVisible()])
L.set_lang("en"); L.init_library(); ok("Englisch", L.orders_of(ids[0])[6] == ("EC12E24204A7", "17.5 mm, 24 detents, 24 pulses") and L.T("Bestellnummer") == "Order number", L.orders_of(ids[0])[6])
ok("Keine Ausnahmen", not errs, errs); print("fertig", flush=True); os._exit(0)
