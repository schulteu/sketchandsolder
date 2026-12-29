"""Rechtsklick „absichtlich verbunden“: Warnung, Rückfrage vor dem Drucken, Speichern, Rückgängig, Kopieren, DE/EN. Aufruf: python3 t373.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, json, faulthandler
faulthandler.dump_traceback_later(60, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt373"); shutil.rmtree("/tmp/cfgt373", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtCore import QTimer
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QMessageBox
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t373"; os.makedirs(OUT, exist_ok=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a))
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
app = QApplication([]); w = L.MainWindow(); w.resize(1350, 850); w.show(); app.processEvents(); m, v = w.model, w.view
def new(kind="strip"):
    o = {"w": 100, "h": 80, "kind": kind, "strip_dir": "h", "pad_n": 2, "pad_gap": .8, "pad_ground": 0, "mount": False}
    m.components, m.wires, m.cuts = [], [], []; m.set_kind(o); m.reset(*L.board_grid(o), 100, 80); w._short_state = None; v.sel = None; v.set_tool("select"); v.commit()
def put(t, x, y, rot=0, val=""): c = v.make_comp(next(e for e in L.LIB if e[2] == t), x, y, rot, value=val); m.next_id += 1; m.components.append(c); v.commit(); app.processEvents(); return c
def menu(cs, at=None, word="verbunden"):
    v.sels = [("c", c["id"]) for c in cs]; v.cur = at or (0, 0); mn = v.context_menu(); return mn, [a for a in mn.actions() if word in a.text()]
bad = lambda: [(c["ref"], a, b) for c, a, b in L.find_pad_clashes(m)]; shown = lambda: not w.pad_btn.isHidden()
R, T, IC = "widerstand_0207_0_25_0_6_w_liegend", "bc546_7_8_npn", "opamp_ne5532_dip8"
new(); c = put(R, 10, 10, val="1k"); mn, a = menu([c]); ok("Ein Eintrag, ohne Haken", [x.text() for x in a] == ["R1: Pins 1 und 2 absichtlich verbunden"] and not a[0].isChecked(), [x.text() for x in a]); ok("Tipp am Knopf", "absichtlich verbunden" in w.pad_btn.toolTip())
mn.grab().save(OUT + "/menue.png"); a[0].trigger(); app.processEvents(); ok("Gekennzeichnet: Warnung weg", not bad() and not shown() and c["tied"] == [[0, 1]], c)
s = m.dump(); m.load_str(s); ok("Speichern und Laden", m.dump() == s and not bad()); v.undo(); app.processEvents(); ok("Rückgängig in einem Schritt", len(bad()) == 1 and shown()); v.redo(); app.processEvents(); c = m.components[0]; ok("Wiederholen", not bad())
mn, a = menu([c]); ok("Haken gesetzt", len(a) == 1 and a[0].isChecked()); a[0].trigger(); app.processEvents(); ok("Kennzeichnung aufgehoben", len(bad()) == 1 and shown() and "tied" not in c)
# Rückfrage vor dem Drucken
seen = []; opts = []
def ask():
    seen.clear(); opts.clear(); w.ask_print_options = lambda: opts.append(1)
    def click():
        b = app.activeModalWidget()
        if isinstance(b, QMessageBox): seen.append(b.text()); b.reject()
    QTimer.singleShot(50, click); w.print_preview(); QTest.qWait(80); return bool(seen), bool(opts)
for q in list(v.open_pins[0]): c.setdefault("free", []).append(q[1])
v.commit(); ok("Vorher Rückfrage", ask() == (True, False) and "demselben Streifen" in seen[0], seen); v.set_tied([(c["id"], 0, 1)], True); ok("Nachher keine Rückfrage", ask() == (False, True), seen)
v.sels = [("c", c["id"])]; v.copy_selected(); v.paste((10, 14)); e = m.components[-1]; ok("Kopie behält die Kennzeichnung", e is not c and e.get("tied") == [[0, 1]] and not bad(), e)
# Transistor: drei Pins auf einem Streifen
new(); c = next(c for r in (0, 2) for c in [put(T, 12, 9, r)] if len({y for _x, y in L.comp_pins(c)}) == 1 or m.components.clear()); p = L.comp_pins(c); v.set_tied([(c["id"], 0, 1)], True); ok("Dritter Pin wird weiter gemeldet", len(bad()) == 1 and bad()[0][1:] == (0, 2), bad())
mn, a = menu([c]); ok("Gemeldetes und gekennzeichnetes Paar im Menü", [x.isChecked() for x in a] == [False, True], [x.text() for x in a]); mn, a = menu([c], p[1]); ok("Auf einem Pin: nur dessen Paar", len(a) == 1 and a[0].isChecked(), [x.text() for x in a])
v.set_tied([(c["id"], 0, 2)], True); ok("Alle drei verbunden", not bad() and L.tied_group(c, 1) == {0, 1, 2}); xs = sorted(p); m.cuts = [list(xs[0])]; v.commit(); ok("Gruppe gilt auch ohne den ersten Pin", not bad())
# DIP-IC: viele Paare
new(); c = next(c for r in (0, 2) for c in [put(IC, 12, 9, r)] if len({y for _x, y in L.comp_pins(c)}) == 4 or m.components.clear()); d = put(R, 20, 20); n = len(bad()); mn, a = menu([c, d]); ok("Höchstens vier einzeln, dazu alle", n == 5 and len(a) == 5 and "(5)" in a[-1].text(), [x.text() for x in a])
a[-1].trigger(); app.processEvents(); ok("Alle gekennzeichnet", not bad()); mn, a = menu([c, d]); ok("Aufheben für alle", "aufheben (5)" in a[-1].text()); a[-1].trigger(); app.processEvents(); ok("Alle wieder gemeldet", len(bad()) == 5 and not any("tied" in q for q in m.components))
# Pad-Platine, Lochraster, fehlerhafte Felder, alte Dateien
new("pad"); c = put(R, 4, 4); L.pull_lead(c, 1, (5, 5)); L.pull_lead(c, 0, (4, 4)); v.commit(); app.processEvents(); n = len(bad()); menu([c])[1][0].trigger(); app.processEvents(); ok("Pad-Platine", n == 1 and not bad() and not shown())
new("dot"); c = put(R, 10, 10); c["tied"] = [[0, 1]]; ok("Lochraster: kein Eintrag", not menu([c])[1])
new(); c = put(R, 10, 10)
for junk in ("x", 5, [1], [[0]], [[0, 9]], [[0, "1"]], [[1, 1]], [[True, 0]], {"a": 1}, [None], [[0, 1, 2]]): c["tied"] = junk; v.refresh(); assert len(bad()) == 1 and len(menu([c])[1]) == 1, junk
ok("Unsinnige Werte stören nicht", True); c["tied"] = [[1, 0]]; ok("Reihenfolge egal", not bad())
c.pop("tied"); v.commit(); old = json.loads(m.dump()); ok("Ohne Kennzeichnung kein neues Feld in der Datei", all("tied" not in q for q in old["components"]))
c = put("ic_dip_schmal", 12, 14); key = next(iter(L.DEFS["ic_dip_schmal"]["params"])); c["tied"] = [[0, 1]]; c["free"] = [2]; v.commit(); v.sels = [("c", c["id"])]; n = len(L.comp_pins(c)); w.apply_param(key, 14 if n != 14 else 16); app.processEvents(); ok("Andere Pinzahl: Kennzeichnung fällt weg", len(L.comp_pins(c)) != n and "tied" not in c and "free" not in c, c)
w.switch_language("en"); w = app._main_window; m, v = w.model, w.view; app.processEvents(); c = m.components[0]; a = menu([c], word="intentionally connected")[1]; ok("Englisch", [x.text() for x in a] == ["R1: pins 1 and 2 intentionally connected"] and "right-click" in w.pad_btn.toolTip(), [x.text() for x in a])
L.QSettings(*L.SETTINGS).setValue("lang", "de"); ok("keine Fehler", not errs, errs); os._exit(0)
