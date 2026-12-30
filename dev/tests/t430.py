"""Hinweis bei Lötbahnen, die unter einem Röhrenpad oder einer Klebeplatine enden. Aufruf: python3 t430.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, faulthandler
faulthandler.dump_traceback_later(90, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt430"); shutil.rmtree("/tmp/cfgt430", ignore_errors=True); sys.path.insert(0, sys.argv[1])
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t430"; os.makedirs(OUT, exist_ok=True)
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a))
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
app = QApplication([]); w = L.MainWindow(); w.resize(1300, 850); w.show(); m = w.model; v = w.view
def board(kind="dot"):
    m.reset(L.holes_for(160), L.holes_for(100), 160, 100); m.kind, m.strip_dir = kind, "h"; m.hist = [m.dump()]; m.hi = 0; v.sel = None; v.refresh(); w.update_props()
def put(tid, x, y):
    c = v.make_comp(next(t for t in L.LIB if t[2] == tid), x, y, 0); m.next_id += 1; m.components.append(c); return c
def wire(a, b, layer="bot"): m.wires.append({"a": list(a), "b": list(b), "color": "#e63946", "layer": layer})
def hint(): v.commit(); app.processEvents(); return L.find_buried_ends(m, v.open_pins[0])
P = lambda c, k: tuple(L.comp_pins(c)[k])
R = "widerstand_0207_liegend" if "widerstand_0207_liegend" in L.DEFS else "widerstand_0414_0_6_1_w_liegend"
def scene(kind="dot"):
    board(kind); t = put("tube_pad_noval", 20, 20); r = put(R, 40, 25); return t, r
t, r = scene(); wire(P(r, 0), P(t, 8)); h = hint()
ok("Bahn endet unter Lötauge 9: Hinweis an R1 und V1.9", set(h) == {(r["id"], 0), (t["id"], 8)} and all(q[0] is t and q[1] == 8 for q in h.values()), h)
ok("Zählung unverändert offen", (r["id"], 0) in v.open_pins[0])
w.open_act.trigger(); app.processEvents(); dlg = w._open_dlg; rows = [dlg.list.item(i).text() for i in range(dlg.list.count())]; mine = [s for s in rows if s.startswith(r["ref"] + ".") and "\n" in s]
ok("Liste nennt Grund und Lötauge", len(mine) == 1 and L.pin_label(t, 8) in mine[0].split("\n")[1] and sum("\n" in s for s in rows) == 2, rows)
ok("Hinweis am Knopf", "aufgesetzten Pad" in w.open_btn.toolTip(), w.open_btn.toolTip()); dlg.grab().save(OUT + "/liste_de.png")
out = (P(t, 8)[0], P(t, 8)[1] + 2); m.wires[-1]["b"] = list(out); wire(P(t, 8), out, "top"); h = hint()
ok("Mit Draht nach außen: verbunden, kein Hinweis", h == {} and (r["id"], 0) not in v.open_pins[0] and "\n" not in "".join(dlg.list.item(i).text() for i in range(dlg.list.count())) and "aufgesetzten Pad" not in w.open_btn.toolTip(), h)
t, r = scene(); wire(P(r, 0), P(t, 8)); wire(P(t, 8), out); ok("Bahn läuft unter dem Lötauge weiter: kein Hinweis", hint() == {})
t, r = scene(); wire(P(r, 0), (20, 21)); ok("Ende unter dem Pad, aber an keinem Lötauge: kein Hinweis", hint() == {})
t, r = scene(); wire(P(r, 0), P(t, 8), "top"); ok("Draht oben ist verbunden", hint() == {} and (r["id"], 0) not in v.open_pins[0])
t, r = scene(); q = put(R, 40, 30); wire(P(r, 0), P(q, 0)); wire(P(r, 0), P(t, 8)); h = hint(); ok("R1 schon verbunden: Hinweis nur am offenen Lötauge", set(h) == {(t["id"], 8)}, h)
# R1 und das Lötauge haben beide schon andere Verbindungen: Zähler bleibt, eigene Zeile für die Bahn
t, r = scene(); q = put(R, 40, 30); s = put(R, 5, 32); wire(P(r, 0), P(q, 0)); wire(P(r, 0), P(t, 8)); wire(P(t, 8), P(s, 0), "top"); h = hint(); n0 = len(v.open_pins[0]); dead = L.find_dead_ends(m, v.open_pins[0])
ok("Beide Seiten verbunden: Bahn gemeldet", h == {} and len(dead) == 1 and dead[0][0] == P(t, 8) and dead[0][1] is t and dead[0][2] == 8 and set(dead[0][3]) == {(r["id"], 0), (q["id"], 0)}, dead)
if not w.open_act.isChecked(): w.open_act.trigger()
app.processEvents(); it = dlg.list.item(dlg.list.count() - 1); ok("Eigene Zeile und Ausrufezeichen", dlg.list.count() == n0 + 1 and it.text().startswith("Lötbahn von ") and L.pin_label(t, 8) in it.text() and w.open_btn.text() == f"Offene Pins: {n0} !" and "aufgesetzten Pad" in w.open_btn.toolTip(), (it.text(), w.open_btn.text()))
dlg.list.setCurrentItem(it); app.processEvents(); ok("Zeile gewählt: Ring, aber nicht „absichtlich frei“", v.open_focus == {("end", *P(t, 8))} and not dlg.free_btn.isEnabled() and v.dead_ends == [P(t, 8)], (v.open_focus, v.dead_ends))
dlg.grab().save(OUT + "/liste_bahn.png"); v.fit(); w.grab().save(OUT + "/ring_bahn.png"); v.grab().save(OUT + "/ring.png")
for c in m.components: c["free"] = list(range(len(L.comp_pins(c))))
v.commit(); app.processEvents(); ok("Alle übrigen Pins frei: 0 offen, trotzdem gelb", v.open_pins[0] == [] and w.open_btn.text() == "Offene Pins: 0 !" and "ffd23f" in w.open_btn.styleSheet() and dlg.list.count() == 1, w.open_btn.text())
seen = []; ex = L.QMessageBox.exec; L.QMessageBox.exec = lambda b: seen.append(b.text()); go = w.confirm_print(); L.QMessageBox.exec = ex; ok("Hinweis vor dem Drucken", not go and len(seen) == 1 and L.pin_label(t, 8) in seen[0], seen)
wire(P(t, 8), P(r, 0), "top"); v.commit(); app.processEvents(); ok("Anderweitig verbunden: keine Meldung, grün", L.find_dead_ends(m, []) == [] and "7ddc8a" in w.open_btn.styleSheet() and w.open_btn.text() == "Offene Pins: 0" and v.dead_ends == [], w.open_btn.text())
t, r = scene(); wire((40, 5), P(t, 8)); hint(); ok("Bahn ohne Pin: keine Meldung", L.find_dead_ends(m, []) == [])
t, r = scene("strip"); wire(P(r, 0), P(t, 8)); ok("Streifenraster", (r["id"], 0) in hint())
t, r = scene("pad"); wire(P(r, 0), P(t, 8)); ok("Pad-Platine: kein Hinweis", hint() == {})
board(); u = put("carrier_dip8", 15, 15); r = put(R, 40, 25); lug = L.lug_links(u)[-1][1]; wire(P(r, 0), lug); h = hint(); ok("IC-Klebeplatine: Ende unter der Lötfahne", h.get((r["id"], 0), (None,))[0] is u, h)
board(); r = put(R, 40, 25); wire(P(r, 0), (10, 10)); ok("Ohne Klebeplatine nichts", hint() == {})
t, r = scene(); wire(P(r, 0), P(t, 8)); v.commit(); w.switch_language("en"); e = app._main_window; e.open_act.trigger(); app.processEvents(); rows = [e._open_dlg.list.item(i).text() for i in range(e._open_dlg.list.count())]
ok("Englisch", sum("ends underneath the solder pad" in s for s in rows) == 2 and "ends underneath a pad" in e.open_btn.toolTip(), rows); e._open_dlg.grab().save(OUT + "/liste_en.png")
# Durchscheinende Trägerplatte: Lötbahn darunter ist zu erkennen
from PySide6.QtGui import QImage
def px(on, trace, mk="tube_pad_noval", plain=False):
    m = e.model; m.reset(L.holes_for(100), L.holes_for(80), 100, 80); m.kind = "dot"; c = e.view.make_comp(next(t for t in L.LIB if t[2] == mk), 15, 15, 0); m.next_id += 1; m.components.append(c)
    if trace: m.wires.append({"a": [2, 16], "b": [30, 16], "color": "#e63946", "layer": "bot"})
    e.view.scene_.plain = plain; e.view.set_transparent(on); im = QImage(800, 640, QImage.Format_RGB32); im.fill(0xffffff); p = L.QPainter(im); x, y = 15.5 + (3 if "carrier" in mk else 0), 16
    e.view.scene_.render(p, L.QRectF(0, 0, 800, 640), L.QRectF((x - 0.2) * L.G, (y - 0.16) * L.G, 0.4 * L.G, 0.32 * L.G)); p.end(); return im.pixelColor(400, 320)
diff = lambda a, b: abs(a.red() - b.red()) + abs(a.green() - b.green()) + abs(a.blue() - b.blue())
for mk in ("tube_pad_noval", "carrier_dip8"):
    a, b = px(True, False, mk), px(True, True, mk); ok(mk + ": Lötbahn scheint deutlich durch", diff(a, b) > 90, (a.name(), b.name()))
    a, b = px(False, False, mk), px(False, True, mk); ok(mk + ": ohne Transparenz deckend", diff(a, b) == 0 and a.name() == "#1d6f9e", (a.name(), b.name()))
    a, b = px(True, False, mk, True), px(True, True, mk, True); ok(mk + ": auch beim Tinte sparen erkennbar", diff(a, b) > 60, (a.name(), b.name()))
ok("Keine Programmfehler", not errs, errs)
L.QSettings(*L.SETTINGS).setValue("lang", "de"); sys.stdout.flush(); os._exit(0)
