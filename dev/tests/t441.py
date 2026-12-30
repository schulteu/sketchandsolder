"""Abfrage zum Warnhinweis beim Setzen der ersten Röhre. Aufruf: python3 t441.py <Testkopie> new [Bildordner]"""
import sys, os, json, shutil, faulthandler
faulthandler.dump_traceback_later(60, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt441"); shutil.rmtree("/tmp/cfgt441", ignore_errors=True); sys.path.insert(0, sys.argv[1])
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t441"; os.makedirs(OUT, exist_ok=True)
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a))
import SketchAndSolder as L
from PySide6.QtCore import QTimer
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication
app = QApplication([]); w = L.MainWindow(); w.resize(1300, 850); w.show(); app.processEvents()
asked = []
def answer(win, k):
    def go():
        b = app.activeModalWidget()
        if b is None: return
        asked.append(b.text()); b.grab().save(f"{OUT}/frage_{L.LANG}.png")
        QTest.keyClick(b, L.Qt.Key_Escape) if k is None else next(q for q in b.buttons() if q.text() == L.T(k)).click()
    QTimer.singleShot(150, go)
def fresh():
    m = w.model; m.reset(L.holes_for(160), L.holes_for(100), 160, 100); m.hist = [m.dump()]; m.hi = 0; w.view.refresh(); w.view.fit(); w.update_title(); asked.clear()
def place(win, tid, x, y, k="Später"):
    """Bauteil mit einem echten Mausklick setzen; k: Knopf für die Abfrage, None = Esc."""
    v = win.view; v.set_template(next(i for i, t in enumerate(L.LIB) if t[2] == tid)); n = len(win.model.components); answer(win, k)
    QTest.mouseClick(v.viewport(), L.Qt.LeftButton, L.Qt.NoModifier, v.mapFromScene(L.QPointF(x * L.G, y * L.G))); QTest.qWait(200)
    return len(win.model.components) == n + 1
YES, NO = "Ja, Warnhinweis zeigen", "Nein, kleine Spannung"
m = w.model; fresh()
ok("Kondensator: keine Frage", place(w, next(t[2] for t in L.LIB if L.category_of(t[2]) == "Capacitors"), 50, 25) and not asked)
ok("Erste Röhre: Frage, Ja schaltet ein", place(w, "tube_pcl82", 12, 15, YES) and len(asked) == 1 and w.hv_banner.isVisible() and m.meta["hv_warning"] is True, asked)
ok("Zweite Röhre: keine Frage", place(w, "tube_ecc83", 28, 15) and len(asked) == 1)
w.undo(); w.undo(); ok("Rückgängig entfernt die Röhren, nicht die Antwort", len(m.components) == 1 and w.hv_banner.isVisible() and m.meta["hv_warning"] is True); w.redo(); ok("Wiederholen", len(m.components) == 2 and w.hv_banner.isVisible())
fresh(); ok("Neues Projekt: wieder Frage, Nein bleibt aus", place(w, "tube_ecc83", 12, 15, NO) and len(asked) == 1 and not w.hv_banner.isVisible() and m.meta["hv_warning"] is False and not w.hv_act.isChecked())
ok("Nach Nein keine Frage mehr", place(w, "tube_pcl82", 28, 15) and len(asked) == 1)
p = OUT + "/nein.lrp"; w.path = p; [os.path.exists(f) and os.remove(f) for f in (p, str(L.project_json_path(p)))]; w.save_file(); w.load_project(p); w.view.fit()
ok("Nein ist gespeichert", json.load(open(p))["meta"]["hv_warning"] is False and place(w, "tube_ecc83", 44, 15) and len(asked) == 1)
ok("Projektdaten behalten das Nein", L.ProjectDialog(m.meta, w).meta()["hv_warning"] is False and "hv_warning" not in L.ProjectDialog({}, w).meta())
w.hv_act.trigger(); ok("Später über das Menü einschalten", w.hv_banner.isVisible())
fresh(); ok("Esc lässt die Frage offen", place(w, "tube_ecc83", 12, 15, None) and len(asked) == 1 and "hv_warning" not in m.meta and place(w, "tube_ecc83", 28, 15, None) and len(asked) == 2, asked)
fresh(); w.hv_act.trigger(); ok("Schon eingeschaltet: keine Frage", place(w, "tube_ecc83", 12, 15) and not asked)
for tid in ("tube_pad_noval", next(t[2] for t in L.LIB if L.category_of(t[2]) == "Tube sockets")): fresh(); ok("Frage auch bei " + tid, place(w, tid, 12, 15, NO) and len(asked) == 1)
w.mark_saved(); w.switch_language("en"); w = e = app._main_window; m = e.model; fresh(); ok("Englisch", place(e, "tube_ecc83", 12, 15, YES) and asked == ["Does this circuit run on lethal voltage?"] and e.hv_banner.isVisible(), asked)
ok("Keine Fehler", not errs); sys.stdout.flush(); os._exit(0)
