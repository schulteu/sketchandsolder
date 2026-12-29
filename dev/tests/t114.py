"""Hinweis vor dem Drucken bei Kurzschluss oder offenen Pins: Knöpfe, Wiederholung, Druckvorschau und PDF, DE/EN.
Aufruf: python3 t114.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, faulthandler
faulthandler.dump_traceback_later(60, exit=True)
os.environ["QT_QPA_PLATFORM"] = "offscreen"; sys.path.insert(0, sys.argv[1])
os.environ["XDG_CONFIG_HOME"] = "/tmp/cfg114"; shutil.rmtree("/tmp/cfg114", ignore_errors=True)
import SketchAndSolder as L
from PySide6.QtCore import Qt, QTimer
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QMessageBox
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t114"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n)
app = QApplication([]); w = L.MainWindow(); w.resize(1350, 850); w.show(); EX = os.path.join(sys.argv[1], "examples/power_supply_5v.lrp")
seen = []; opts = []
def run(w, fn, press):
    """fn aufrufen und im Hinweis den Knopf mit dem Text press drücken (None = Esc). Rückgabe: (Hinweis kam, Druckoptionen kamen)."""
    seen.clear(); opts.clear(); w.ask_print_options = lambda: opts.append(1)
    def click():
        b = app.activeModalWidget()
        if isinstance(b, QMessageBox):
            seen.append(b.text()); b.grab().save(f"{OUT}/hinweis_{L.LANG}_{len(b.text())}.png")
            if press is None: QTest.keyClick(b, Qt.Key_Escape)
            else: next(x for x in b.buttons() if x.text() == press).click()
    QTimer.singleShot(50, click); fn(); QTest.qWait(80); return bool(seen), bool(opts)
GO, SHOW = "Trotzdem fortfahren", "Auf der Platine zeigen"
def load(extra=(), cut=False):
    w.load_project(EX, quiet=True); m = w.model
    if cut: m.wires.pop(0)
    for a, b in extra: m.wires.append({"a": list(a), "b": list(b), "color": "#e63946", "layer": "bot"})
    w.view.commit(); app.processEvents()
load(); cs = {L.conn_key(c["value"]): L.comp_pins(c)[0] for c in reversed(w.model.components) if L.is_conn(c)}; SH = [(cs["12v"], cs["gnd"])]
ok("Fertige Platine: kein Hinweis, auch beim PDF", run(w, w.print_preview, GO) == run(w, w.export_pdf, GO) == (False, True))
load(cut=True); n = len(w.view.open_pins[0]); ok("Offene Pins: Abbrechen mit Esc", n and run(w, w.print_preview, None) == (True, False) and f"Offene Pins: {n}" in seen[0] and "Kurzschluss" not in seen[0])
ok("Zeigen markiert und druckt nicht", run(w, w.export_pdf, SHOW) == (True, False) and w.view.show_open and w.open_btn.isChecked())
ok("Nochmal zeigen schaltet nicht aus", run(w, w.export_pdf, SHOW) == (True, False) and w.view.show_open); w.open_act.trigger()
ok("Trotzdem: Druckoptionen kommen", run(w, w.print_preview, GO) == (True, True)); ok("Gleicher Stand: kein zweiter Hinweis, auch PDF", run(w, w.export_pdf, GO) == (False, True))
w.model.wires.pop(0); w.view.commit(); ok("Nach Aenderung wieder Hinweis", run(w, w.print_preview, None)[0])
load(SH); ok("Kurzschluss: Zeigen oeffnet Liste", run(w, w.print_preview, SHOW) == (True, False) and "Kurzschluss: +12 V – GND" in seen[0] and "Offene" not in seen[0] and w._shorts_dlg.isVisible() and w.view.short_hl and not w.view.show_open); w._shorts_dlg.close()
load(SH, cut=True); before = w.model.board_state(); ok("Beides", run(w, w.print_preview, SHOW) == (True, False) and ("Offene Pins" in seen[0]) == bool(w.view.open_pins[0]) and "Kurzschluss" in seen[0]); w._shorts_dlg.close(); ok("Projekt unveraendert", w.model.board_state() == before)
load(); m = w.model; [c.__setitem__("value", "HF-Eingang" if L.conn_key(c["value"]) == "12v" else "HF-Ausgang") for c in m.components if L.is_conn(c) and L.conn_key(c["value"]) != "gnd"]; a, b = [L.comp_pins(c)[0] for c in m.components if L.is_conn(c) and L.conn_key(c["value"]) != "gnd"]; m.wires.append({"a": list(a), "b": list(b), "color": "#e63946", "layer": "top"}); w.view.commit()
ok("Nur „Verbindung prüfen“: kein Hinweis", len(w.shorts) >= 1 and not any(s["short"] for s in w.shorts) and run(w, w.print_preview, GO) == (False, True))
load(SH, cut=True); w.switch_language("en"); e = app._main_window; app.processEvents(); ok("Englisch", run(e, e.print_preview, "Continue anyway") == (True, True) and "not completely connected" in seen[0] and "Short circuit" in seen[0])
L.QSettings(*L.SETTINGS).setValue("lang", "de"); sys.stdout.flush(); os._exit(0)
