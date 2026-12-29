"""Bauteile neu nummerieren (Lücken, Reihenfolge, eigene Namen, Doppelte, Rückgängig, Dialog, Leistenbreite).
Aufruf: python3 t113.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, json, faulthandler
faulthandler.dump_traceback_later(90, exit=True)
os.environ["QT_QPA_PLATFORM"] = "offscreen"; sys.path.insert(0, sys.argv[1])
os.environ["XDG_CONFIG_HOME"] = "/tmp/cfg113"; shutil.rmtree("/tmp/cfg113", ignore_errors=True)
import SketchAndSolder as L
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QApplication, QComboBox, QDialog, QDialogButtonBox, QPushButton, QListWidget, QTableWidget, QSpinBox, QToolBar, QToolButton
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t113"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n)
app = QApplication([])
def lib(t): return next(e for e in L.LIB if e[2] == t)
def build(lang):
    global w, m, v
    L.LANG = lang; w = L.MainWindow(); w.resize(1350, 860); w.show(); m = w.model; v = w.view
    m.reset(L.holes_for(100), L.holes_for(70), 100, 70); v.sels = []; v.refresh(); v.fit(); app.processEvents()
def put(t, x, y, val=""):
    c = v.make_comp(lib(t), x, y, 0, value=val); m.next_id += 1; m.components.append(c); m.commit(); v.refresh(); return c["id"]
refs = lambda: [c["ref"] for c in m.components]
seen = []; state = []; kinds = []; spin = []
def answer(accept, shot=None, order=None, off=(), btns=(), start=None, start_all=None):
    def go():
        d = app.activeModalWidget(); cb = d.findChild(QComboBox); state[:] = [cb.currentData()]
        if order: cb.setCurrentIndex(cb.findData(order))
        state.append(d.findChild(QDialogButtonBox).button(QDialogButtonBox.Ok).isEnabled()); lw = d.findChild(QListWidget); ks = d.findChild(QTableWidget); R = range(ks.rowCount()); kinds[:] = [ks.item(i, 0).text() for i in R]; spin[:] = [ks.cellWidget(i, 1).value() for i in R]
        for t in btns: next(b for b in d.findChildren(QPushButton) if b.text() == L.T(t)).click(); state.append(d.findChild(QDialogButtonBox).button(QDialogButtonBox.Ok).isEnabled())
        for i in R:
            p = ks.item(i, 0).data(Qt.UserRole)
            if p in off: ks.item(i, 0).setCheckState(Qt.Unchecked)
            if p in (start or {}): ks.cellWidget(i, 1).setValue(start[p])
        if start_all:
            next(q for q in d.findChildren(QSpinBox) if q not in [ks.cellWidget(i, 1) for i in R]).setValue(start_all)
            next(b for b in d.findChildren(QPushButton) if b.text() == L.T("Übertragen")).click()
        state.append(d.findChild(QDialogButtonBox).button(QDialogButtonBox.Ok).isEnabled())
        seen[:] = [lw.item(i).text() for i in range(lw.count())]
        if shot: app.processEvents(); d.grab().save(f"{OUT}/{shot}")
        b = d.findChild(QDialogButtonBox); b.button(QDialogButtonBox.Ok if accept else QDialogButtonBox.Cancel).click()
    QTimer.singleShot(50, go)
build("de")
caps = [put("cap", 2 + 4 * i, 5, f"{i+1} nF") for i in range(6)]; tr = [put("to92", 4 + 6 * i, 14) for i in range(3)]
con = [put("connection_pin", 4 + 8 * i, 20, f"IO{i}") for i in range(3)]
v.sels = [("c", caps[1]), ("c", caps[3]), ("c", tr[0]), ("c", con[0])]; v.delete_selected()
ok("Luecken nach Loeschen", refs() == ["C1", "C3", "C5", "C6", "T2", "T3", "AP2", "AP3"])
n = len(m.hist); before = m.dump()
answer(False); w.renum_act.trigger(); ok("Abbrechen aendert nichts", m.dump() == before and len(m.hist) == n)
v.select(("c", caps[4])); app.processEvents(); answer(True, "dialog_de.png"); w.renum_act.trigger()
ok("Lueckenlos, Reihenfolge bleibt", refs() == ["C1", "C2", "C3", "C4", "T1", "T2", "AP1", "AP2"] and [m.comp(i)["value"] for i in (caps[0], caps[2], caps[4], caps[5])] == ["1 nF", "3 nF", "5 nF", "6 nF"])
ok("Liste zeigt alle", len(seen) == 7 and seen[2].startswith("C3 → C2"))
ok("Eigenschaften aufgefrischt", w.ref_edit.text() == "C3"); ok("Ein Schritt", len(m.hist) == n + 1)
w.grab().save(f"{OUT}/fenster_de.png")
tbs = w.findChildren(QToolBar); print("     Leisten", [(t.geometry().width(), t.sizeHint().width()) for t in tbs])
ok("Leisten passen ins Fenster", all(b.isVisible() for t in tbs for b in t.findChildren(QToolButton) if b.defaultAction()))
w.undo(); ok("Rueckgaengig", refs() == ["C1", "C3", "C5", "C6", "T2", "T3", "AP2", "AP3"]); w.redo()
n = len(m.hist); answer(False); w.renumber(); ok("Lueckenlos: Knopf grau", len(m.hist) == n and not state[-1] and not seen)
c = m.components; c[0]["ref"] = "Last"; c[1]["ref"] = "C9"; c[2]["ref"] = "C9"; c[3]["ref"] = "C10"; c[4]["ref"] = "C2"; c[5]["ref"] = ""; m.commit()
answer(True); w.renumber(); ok("Eigene Namen, Doppelte, belegte Nummer", refs()[:6] == ["Last", "C1", "C3", "C4", "C2", ""])
s = m.dump(); m.load_file(s); ok("Speichern und Laden", refs()[:4] == ["Last", "C1", "C3", "C4"])
ok("Naechste Nummer", m.next_ref("C") == "C5"); w.mark_saved(); w.hide()
build("de"); w.renumber(); ok("Leere Platine: nur Meldung", "Keine Bauteile" in w.statusBar().currentMessage())
# zwei Zeilen mit leichtem Versatz, absichtlich durcheinander gesetzt; Mitte zählt, nicht Pin 1
ids = [put("cap", x, y, f"{k}") for k, x, y in (("5", 12, 16), ("3", 20, 6), ("1", 3, 6), ("4", 3, 15), ("2", 11, 5))]; t = put("to92", 25, 4)
L_ = [m.comp(i) for i in ids]; L_[2]["rot"] = 4; L_[2]["x"] = 5; m.commit(); v.refresh()
ok("Nicht gemerkt nach Abbruch", (answer(False, order="position"), w.renumber(), answer(False), w.renumber())[0] is None and state[0] == "keep")
n = len(m.hist); answer(True, "dialog_lage.png", "position"); w.renum_act.trigger()
ok("Nach Lage", [m.comp(i)["ref"] for i in ids] == ["C5", "C3", "C1", "C4", "C2"] and m.comp(t)["ref"] == "T1" and len(m.hist) == n + 1); w.grab().save(f"{OUT}/fenster_lage.png")
answer(False); w.renumber(); ok("Reihenfolge gemerkt, nichts zu tun", state == ["position", False, False])
v.set_mirror(True); ok("Loetseite: gleiches Ergebnis", m.renumber_plan(True) == []); v.set_mirror(False)
L_ = [m.comp(i) for i in ids]; L_[1]["ref"] = "Last"; L_[4]["ref"] = "C1"; L_[2]["ref"] = ""; m.commit(); answer(True); w.renumber()
ok("Lage mit eigenen Namen", [m.comp(i)["ref"] for i in ids] == ["C3", "Last", "", "C2", "C1"]); w.mark_saved(); w.hide(); L.QSettings(*L.SETTINGS).setValue("renumber_order", "keep")
build("de"); ids = [put("cap", x, 5) for x in (4, 10, 16)] + [put("to92", x, 12) for x in (4, 10, 16)] + [put("connection_pin", x, 20, "IO") for x in (4, 10, 16)]
v.sels = [("c", ids[0]), ("c", ids[3]), ("c", ids[6])]; v.delete_selected(); n = len(m.hist)
answer(True, "dialog_arten.png", off=("T", "AP")); w.renum_act.trigger(); print("    ", kinds)
ok("Nur Kondensatoren", refs() == ["C1", "C2", "T2", "T3", "AP2", "AP3"] and len(m.hist) == n + 1 and len(kinds) == 3 and "Anschlusspin" in kinds[0] and "Kondensatoren (2)" in kinds[1])
answer(False, btns=("Keine auswählen", "Alle auswählen")); w.renumber(); ok("Keine/Alle auswaehlen", state[2:4] == [False, True] and len(seen) == 4)
answer(True); w.renumber(); ok("Wieder alle angehakt", refs() == ["C1", "C2", "T1", "T2", "AP1", "AP2"]); w.mark_saved(); w.hide()
L.LANG = "en"; print("    ", m.number_kinds())
# Startnummern
build("de"); m.wires.clear(); m.commit(); ok("Ohne Startnummer kein neues Feld", "ref_start" not in json.loads(m.dump()))
for x in (4, 10, 16): put("cap", x, 5); put("to92", x, 12)
n = len(m.hist); answer(True, "dialog_start.png", start={"C": 101}); w.renumber()
ok("Kondensatoren ab 101", refs() == ["C101", "T1", "C102", "T2", "C103", "T3"] and m.ref_start == {"C": 101} and len(m.hist) == n + 1)
put("cap", 22, 5); ok("Neues Bauteil zaehlt weiter", refs()[-1] == "C104")
w.undo(); w.undo(); ok("Rueckgaengig nimmt Startnummer mit", refs()[0] == "C1" and m.ref_start == {}); w.redo()
s = m.dump(); m.reset(39, 27); ok("Neues Projekt ab 1", m.ref_start == {} and m.next_ref("C") == "C1"); m.load_file(s); v.refresh(); ok("Speichern und Laden", m.ref_start == {"C": 101})
answer(False); w.renumber(); ok("Startnummer vorbelegt, nichts zu tun", spin == [101, 1] and not state[-1] and not seen)
answer(True, start_all=201, off=("T",)); w.renumber(); ok("Fuer alle, abgewaehlte nicht", refs()[:2] == ["C201", "T1"] and m.ref_start == {"C": 201})
for c in list(m.components): c["prefix"] == "C" and m.components.remove(c)
m.commit(); ok("Erstes neues Bauteil ab Startnummer", m.next_ref("C") == "C201")
for i, c in enumerate(m.components): c["ref"] = f"T{301 + i}"
m.commit(); answer(True, start={"T": 301}); w.renumber(); ok("Nur Startnummer uebernehmen", state[-1] and not seen and m.ref_start == {"C": 201, "T": 301} and refs()[0] == "T301")
answer(True, start={"T": 1}); w.renumber(); ok("Zurueck auf 1", refs() == ["T1", "T2", "T3"] and m.ref_start == {"C": 201})
d = json.loads(s); d["ref_start"] = {"C": "x", "T": -4, "R": 7}; m.load_file(json.dumps(d)); ok("Defektes Feld", m.ref_start == {"R": 7}); d.pop("ref_start"); m.load_file(json.dumps(d)); ok("Alte Datei ohne Feld", m.ref_start == {}); w.mark_saved(); w.hide()
# Liste kopieren und drucken
build("de"); m.meta["name"] = "Netz<teil> & Co"
ids = [put("cap", 3 + 4 * (i % 9), 3 + 4 * (i // 9), "1 <n>\nF" if not i else "10 nF") for i in range(12)]
for i, k in enumerate(ids): m.comp(k)["ref"] = f"C{13 - i}"
m.commit(); before = m.dump(); plan = m.renumber_plan(True); w.path = None
L.QPrintPreviewDialog.exec = lambda d: seen_print.append((d.parent() is not w, d))
seen_print = []; answer(False, "dialog_liste.png", order="position", btns=("Liste kopieren", "Liste drucken …")); w.renumber()
t = QApplication.clipboard().text().split("\n"); print("    ", t[:2], t[-1])
ok("Kopie nach alter Nummer", t[0].split("\t") == ["Alte Nr.", "Neue Nr.", "Bauteil", "Wert"] and [x.split("\t")[0] for x in t[1:]] == [f"C{n}" for n in range(2, 14) if n != 7] and t[-1].split("\t")[1::2] == ["C1", "1 <n> F"])
ok("Vorschau geoeffnet, Platine unveraendert", len(seen_print) == 1 and seen_print[0][0] and m.dump() == before)
import pymupdf as fitz
def pdf(doc, name):
    pr = L.QPrinter(L.QPrinter.HighResolution); pr.setPageSize(L.QPageSize(L.QPageSize.A4)); pr.setOutputFileName(f"{OUT}/{name}"); doc.print_(pr); return fitz.open(f"{OUT}/{name}")
p = pdf(w.renumber_doc(plan), "liste.pdf"); x = p[0].get_text(); p[0].get_pixmap(dpi=70).save(f"{OUT}/liste.png")
ok("Ausdruck", len(p) == 1 and "Netz<teil> & Co" in x and "1 <n> F" in x and all(f"C{n}\n" in x for n in range(1, 14) if n != 7))
p = pdf(w.renumber_doc(plan * 6), "lang.pdf"); ok("Mehrere Seiten mit Kopfzeile", len(p) > 1 and all("Alte Nr." in q.get_text() for q in p))
L.LANG = "en"; ok("Ausdruck Englisch", all(k in w.renumber_doc(plan).toPlainText() for k in ("New component numbers", "Old no.", "Component", "Value"))); L.LANG = "de"
w.mark_saved(); w.hide(); L.QSettings(*L.SETTINGS).setValue("renumber_order", "keep")
build("en"); put("cap", 4, 5); m.components[0]["ref"] = "C7"; m.commit(); answer(True, "dialog_en.png"); w.renum_act.trigger()
ok("Englisch", w.renum_act.iconText() == "Renumber" and refs() == ["C1"] and "renumbered" in w.statusBar().currentMessage()); app.processEvents()
tbs = w.findChildren(QToolBar); print("     Leisten EN", [(t.geometry().width(), t.sizeHint().width()) for t in tbs]); ok("Leisten EN", all(b.isVisible() for t in tbs for b in t.findChildren(QToolButton) if b.defaultAction()))
w.mark_saved(); os._exit(0)
