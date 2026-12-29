"""Bauteilliste: Kategorien alphabetisch, Suche mit reduzierter Ansicht. Aufruf: python3 t126.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, time, faulthandler
faulthandler.dump_traceback_later(90, exit=True)
os.environ["QT_QPA_PLATFORM"] = "offscreen"; sys.path.insert(0, sys.argv[1])
os.environ["XDG_CONFIG_HOME"] = "/tmp/cfgt126"; shutil.rmtree("/tmp/cfgt126", ignore_errors=True)
import SketchAndSolder as L
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t126"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n)
app = QApplication([])
def leaves(w):
    r = []
    def walk(i):
        if i.data(0, Qt.UserRole) is not None: r.append(i.text(0).replace("  ★", ""))
        for k in range(i.childCount()): walk(i.child(k))
    for k in range(w.lib.topLevelItemCount()): walk(w.lib.topLevelItem(k))
    return r
def tops(w): return [w.lib.topLevelItem(k).data(0, Qt.UserRole + 1) for k in range(w.lib.topLevelItemCount())]
def find(w, t): w.lib_filter.setText(t); return leaves(w)
for lang in ("de", "en"):
    L.LANG = lang; w = L.MainWindow(); w.resize(1200, 850); w.show(); app.processEvents()
    lab = [L.cat_label(k) for k in tops(w)]; print(lang, lab)
    ok("alphabetisch, Sonstiges am Ende", lab[:-1] == sorted(lab[:-1], key=L.sort_key) and tops(w)[-1] == L.OTHER_CAT)
    allp = leaves(w); ok("alle Bauteile da", len(allp) == len(L.LIB)); ok("Trefferzeile versteckt", w.lib_hits.isHidden())
    w.grab().save(f"{OUT}/liste_{lang}.png")
    for q in ("BC547", "bc548", "to220", "TO-220", "5mm", "5 mm", "1n4002", "1N5818", "BAT43", "kuehl", "kühl", "Kühlkörper", "npn", "led", "widerstand stehend", "stehend widerstand", "resistor vertical", "7805", "trafo", "poti", "elko", "7,5 mm", "7.5mm", "2n3904", "ESP32"):
        t = time.time(); r = find(w, q); print(f"  {q:20} {len(r):4} {1000*(time.time()-t):4.0f} ms", tops(w)[:4], r[:4]); ok(f"Treffer {q}", 0 < len(r) < len(allp))
    ok("BC547 findet die Baureihe", any(x.startswith("BC546/7/8") for x in find(w, "BC547")))
    ok("Umlaut egal", find(w, "kuehl") == find(w, "kühl")); ok("Reihenfolge egal", find(w, "widerstand stehend") == find(w, "stehend widerstand"))
    ok("Zahl und Einheit", find(w, "5mm") == find(w, "5 mm") and not any("15 mm" in x and " 5 mm" not in x for x in find(w, "5mm")))
    ok("Sonderzeichen stoeren nicht", [find(w, q) is not None for q in ("(", "[", "*", "\\", "-", "a-", "5-")] != [])
    ok("Leerzeichen = alles", len(find(w, "   ")) == len(allp) and w.lib_hits.isHidden())
    ok("kein Treffer", find(w, "xyzzy") == [] and not w.lib_hits.isHidden()); print("  ", w.lib_hits.text())
    find(w, "")
    # Zustand der Kategorien bleibt nach der Suche erhalten
    w.lib.topLevelItem(1).setExpanded(False); st = [w.lib.topLevelItem(k).isExpanded() for k in range(w.lib.topLevelItemCount())]
    find(w, "npn"); w.lib.topLevelItem(0).setExpanded(False); find(w, "")
    ok("Klappzustand wie vorher", st == [w.lib.topLevelItem(k).isExpanded() for k in range(w.lib.topLevelItemCount())])
    w.activateWindow(); w.lib_dock.hide(); w.view.setFocus(); QTest.keyClick(w.view, Qt.Key_F, Qt.ControlModifier); app.processEvents()
    ok("Strg+F", w.lib_dock.isVisible() and w.lib_filter.hasFocus())
    QTest.keyClicks(w.lib_filter, "widerstand stehend" if lang == "de" else "resistor vertical"); app.processEvents(); print("  ", w.lib_hits.text()); w.grab().save(f"{OUT}/suche_{lang}.png")
    it = w.lib.topLevelItem(0)
    while it.childCount(): it = it.child(0)
    w.on_lib_click(it); ok("Treffer setzbar", w.view.tool == "place" and w.view.template is not None)
    w.lib_filter.setFocus(); QTest.keyClick(w.lib_filter, Qt.Key_Escape); ok("Esc leert die Suche", w.lib_filter.text() == "" and len(leaves(w)) == len(allp))
    w.hide()
sys.stdout.flush(); os._exit(0)
