"""Pad-Platine: Raster, Netz, Pins auf demselben Pad, Speichern, Typwechsel, SMD, Druck. Aufruf: python3 t160.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, json, faulthandler
faulthandler.dump_traceback_later(90, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt160"); shutil.rmtree("/tmp/cfgt160", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QDialog, QCheckBox
from PySide6.QtGui import QImage, QPainter
from PySide6.QtCore import Qt, QRectF, QTimer
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t160"; os.makedirs(OUT, exist_ok=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a))
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
app = QApplication([]); w = L.MainWindow(); w.resize(1500, 950); w.show(); app.processEvents(); m, v = w.model, w.view
e = lambda t: next(x for x in L.LIB if x[2] == t)
def put(t, x, y, rot=0, val="", **p): c = v.make_comp(e(t), x, y, rot, value=val); c["p"].update(p); m.next_id += 1; m.components.append(c); return c
def opt(kind="pad", n=2, gap=0.8, W=160, H=100): return {"w": W, "h": H, "kind": kind, "strip_dir": "h", "pad_n": n, "pad_gap": gap}
def new(**k): o = opt(**k); m.components = []; m.set_kind(o); m.reset(*L.board_grid(o), o["w"], o["h"]); w._short_state = None; v.sel = None
def wire(a, b, layer="top"): m.wires.append({"a": list(a), "b": list(b), "color": L.WIRE_COLORS["Rot"], "layer": layer})
ok("Bibliothek ohne Fehler", not L.LIB_ERRORS, L.LIB_ERRORS)
# Zahl der Pads und Rand
for n, want in ((1, (62, 38)), (2, (31, 19)), (3, (20, 12)), (4, (15, 9))):
    new(n=n); ok(f"Europakarte, {n} Rasterpunkte: {want}", (m.cols // n, m.rows // n) == want and m.cols % n == m.rows % n == 0, (m.cols, m.rows))
    b, a, z = v.scene_.board_rect(), m.pad_rect(0, 0), m.pad_rect(want[0] - 1, want[1] - 1)
    edge = min(a.x() * L.G - b.left(), a.y() * L.G - b.top(), b.right() - z.right() * L.G, b.bottom() - z.bottom() * L.G) / L.MM; ok("  Rand mindestens 1,5 mm", edge >= 1.499, edge)
    ok("  Padmaß", abs(a.width() * L.PITCH_MM - (n * 2.54 - .8)) < 1e-6)
new(); p = m.pad_rect(1, 0).left() - m.pad_rect(0, 0).right(); ok("Spalt 0,8 mm", abs(p * 2.54 - .8) < 1e-6)
new(W=10, H=10, n=4); ok("Kleinste Platine", (m.cols, m.rows) == (4, 4))
# Netz
new(); ok("Pad = 4 verbundene Punkte", L.compute_net(m, (2, 2))[0] == {(2, 2), (3, 2), (2, 3), (3, 3)})
wire((3, 2), (6, 2), "bot"); m.commit(); ok("Lötbrücke verbindet 3 Pads", len(L.compute_net(m, (2, 3))[0]) == 12, L.compute_net(m, (2, 3)))
new(); wire((3, 2), (8, 2)); ok("Draht verbindet nur die Enden", len(L.compute_net(m, (2, 3))[0]) == 8)
new(); put("connection_pin", 2, 2, val="+12 V"); put("connection_pin", 3, 3, val="GND"); s = L.find_shorts(m); ok("Kurzschluss auf einem Pad", len(s) == 1 and s[0]["short"] and s[0]["kinds"] == {"pad"}, s)
m.commit(); w.update_undo_state(); w.check_shorts(); app.processEvents(); w._shorts_dlg.close(); ok("Fenster Kurzschlüsse", True)
new(); a = put("smd_resistor_0805", 1, 2); b = put("smd_capacitor_1206", 3, 3); ok("SMD überbrückt den Spalt, offene Pins", not L.find_pad_clashes(m) and len(L.find_open_pins(m)[0]) == 2, (L.find_pad_clashes(m), L.find_open_pins(m)))
# Pins auf demselben Pad
new(); d = put("smd_resistor_0805", 2, 2); m.commit(); w.update_undo_state(); app.processEvents()
ok("Beide Pins auf einem Pad gemeldet", len(L.find_pad_clashes(m)) == 1 and w.pad_btn.isVisible() and "R1" in w.pad_btn.text(), w.pad_btn.text())
w.pad_btn.click(); ok("Klick wählt das Bauteil", v.sel == ("c", d["id"])); d["x"] = 3; v.commit(); app.processEvents(); ok("Verschoben: Meldung weg", not w.pad_btn.isVisible())
dip = next(x[2] for x in L.LIB if L.category_of(x[2]) == "ICs" and "8" in x[0]); new(); put(dip, 4, 10); ok("DIP auf 5,08 mm gemeldet", L.find_pad_clashes(m)); new(n=1); put(dip, 4, 10); ok("DIP auf 2,54 mm in Ordnung", not L.find_pad_clashes(m))
m.kind = "dot"; ok("Lochraster nie gemeldet", not L.find_pad_clashes(m))
# SMD-Regler: auf der Pad-Platine von oben gesehen, Typwechsel hin und zurück
new(kind="dot"); r = put("regulator_7805_d2pak", 10, 10); q0 = L.comp_pins(r); m.commit(); names = L.comp_pin_names(r); X = lambda c: dict(zip(L.comp_pin_names(c), L.comp_pins(c)))
ok("Lochraster: OUT links (Blick durch die Platine)", X(r)["OUT"][0] < X(r)["IN"][0]); m.set_kind(opt()); ok("Pad: IN links, gleicher Platz", X(r)["IN"][0] < X(r)["OUT"][0] and set(L.comp_pins(r)) == set(q0), (q0, L.comp_pins(r)))
ok("Gilt nicht als gespiegelt", not L.looks_mirrored(m, r)); r2 = put("regulator_7805_d2pak", 20, 10); ok("Neu gesetzt: IN links", X(r2)["IN"][0] < X(r2)["OUT"][0])
v.sels = [("c", r2["id"])]; v.copy_selected(); m.set_kind(opt("dot")); ok("Zurück wie vorher", L.comp_pins(r) == q0); v.paste((30, 10)); c = m.components[-1]; ok("Kopie auf anderem Platinentyp richtig herum", X(c)["OUT"][0] < X(c)["IN"][0])
# Beinchen spreizen
new(); B = "bc546_7_8_npn"; okall = all(not (setattr(m, "components", []) or put(B, x, y, r) and L.find_pad_clashes(m)) for x in (10, 11) for y in (10, 11) for r in range(0, 8, 2)); ok("TO-92: jedes Beinchen auf eigenem Pad, überall und in jeder 90°-Lage", okall)
for t in [x[2] for x in L.LIB if L.category_of(x[2]) == "Transistors and FETs"]:
    m.components = []; c = put(t, 20, 20)
    if L.find_pad_clashes(m): print("     Hinweis: weiter auf einem Pad:", c["name"], L.comp_pins(c))
m.components = []; c = put(B, 11, 11); m.commit(); v.sel = ("c", c["id"]); v.set_splay(False); ok("Umschalten: gerade", L.comp_pins(c) == [(11, 11), (12, 11), (13, 11)] and "splay" not in c, L.comp_pins(c)); v.set_splay(True); s = m.dump(); m.load_str(s); ok("Gespreizt gespeichert", L.comp_pins(m.components[0]) == [(10, 11), (12, 11), (14, 11)])
new(kind="dot"); c = put(B, 11, 11); ok("Lochraster unverändert", "splay" not in c and L.comp_pins(c)[2] == (13, 11))
# Speichern, alte Dateien
new(n=3, gap=0.65); put("smd_resistor_0805", 2, 2); m.commit(); s = m.dump(); new(); m.load_str(s); ok("Speichern und Laden", (m.kind, m.pad_n, m.pad_gap, m.dump()) == ("pad", 3, 0.65, s))
f = OUT + "/p.lrp"; open(f, "w").write(s); L.write_project_json(f, m); j = json.load(open(L.project_json_path(f)))["board"]; ok("Projektdaten-JSON", j["kind"] == "padboard" and j["pad_n"] == 3, j)
new(kind="dot"); ok("Lochraster ohne neue Felder", "pad_n" not in m.dump() and (m.cols, m.rows) == (62, 39)); d = json.loads(s); d.update(pad_n=99, pad_gap="x"); m.load_str(json.dumps(d)); ok("Unsinnige Werte -> Vorschlag", (m.pad_n, m.pad_gap) == (2, .8))
ex = sorted(L.example_files()); w.load_project(str(ex[0][0]), quiet=True); m = w.model; ok("Beispielprojekt öffnet", m.kind == "dot" and m.components)
# Dialog, wie ein Anwender ihn bedient
def dialog(f):
    out = []
    def go(): d = w._board_dialog; out.append(f(d)); d.accept()
    QTimer.singleShot(150, go); return w.ask_board(), out[0]
def pick(d): d.cards["pad"].click(); app.processEvents(); d.grab().save(OUT + "/dialog.png"); return [l.text() for l in d.findChildren(L.QLabel)]
new(kind="dot"); o, texts = dialog(pick); ok("Dialog: Vorschlag 5,08/0,8 mit Anzahl", (o["kind"], o["pad_n"], o["pad_gap"]) == ("pad", 2, .8) and any("589" in t for t in texts), (o, texts))
QTimer.singleShot(150, lambda: (pick(w._board_dialog), w._board_dialog.accept())); new(kind="dot"); w.board_size(); ok("Typ gewechselt, Titel und Knöpfe", m.kind == "pad" and "31 × 19 Pads" in w.windowTitle() and w.tool_acts["wire_bot"].iconText() == "Lötbrücke", w.windowTitle())
v.undo(); w.update_undo_state(); ok("Rückgängig", m.kind == "dot" and w.tool_acts["wire_bot"].iconText() == "Lötbahn unten"); v.redo()
# Bild einer kleinen Schaltung: Emitterschaltung
new(W=70, H=50); put("connection_pin", 2, 2, val="+12 V"); put("connection_pin", 2, 14, val="GND"); put("connection_pin", 2, 8, val="Eingang")
put("smd_capacitor_0805", 3, 8, val="100n"); put("smd_resistor_0805", 5, 8, 2, "10k"); m.components[-1]["y"] = 9; put("smd_resistor_1206", 5, 7, 6, "47k")
res = next(x[2] for x in L.LIB if x[0].startswith("Widerstand 0204") and "liegend" in x[0]); put(res, 10, 3, 2, "1k", span=4); put("smd_capacitor_1206", 11, 8, val="1µ"); put("regulator_7805_d2pak", 17, 13)
wire((5, 6), (4, 3), "top"); wire((2, 3), (11, 3), "bot"); wire((4, 10), (4, 14), "bot"); wire((4, 14), (2, 14), "bot"); put("smd_resistor_0805", 14, 4, val="Fehler"); m.commit(); w.update_undo_state(); v.fit(); w.tool_acts["select"].trigger(); app.processEvents(); w.grab().save(OUT + "/fenster.png")
def shot(name, mirror=False, plain=False):
    v.mirror, v.scene_.plain, v.scene_.printing = mirror, plain, plain; v.refresh(); app.processEvents(); b = v.ext_rect(); im = QImage(int(b.width() * 2.4), int(b.height() * 2.4), QImage.Format_RGB32); im.fill(Qt.white); p = QPainter(im); p.setRenderHint(QPainter.Antialiasing)
    v.scene_.render(p, QRectF(im.rect()), b); p.end(); im.save(f"{OUT}/{name}.png"); v.mirror = v.scene_.plain = v.scene_.printing = False; v.refresh()
shot("oben"); shot("rueckseite", True); shot("tinte", plain=True)
# Druck
w.print_opts = dict(L.MainWindow.print_opts); seen = {}
def pr(): d = app.activeModalWidget(); seen.update({c.text(): (c.isChecked(), c.isEnabled()) for c in d.findChildren(QCheckBox)}); d.accept()
QTimer.singleShot(150, pr); o = w.ask_print_options(); ok("Druck nur Kupferseite, Einstellung bleibt", o["bottom"] is False and w.print_opts["bottom"] is True and any(k.startswith("Kupferseite") for k in seen), (o, seen))
o.update(plain=True, lists=True); q = w._make_printer(o); q.setOutputFormat(L.QPrinter.PdfFormat); q.setOutputFileName(OUT + "/druck.pdf"); w.paint_print(q, o)
t = "\n".join(w.list_lines()); ok("Liste nennt Pads und Lötbrücken", "PAD-PLATINE" in t and "Trennspalt 0,80 mm" in t and "Lötbrücke" in t and "gespiegelt" not in t, t)
new(n=1); QTimer.singleShot(0, lambda: None); v.fit(); shot("raster254")
L.set_lang("en"); T = L.T; import re; src = open(sys.argv[1] + "/SketchAndSolder.py", encoding="utf-8").read()
ok("Englisch: Padtext", L.pad_text(62, 38, 2, .8) == "31 × 19 = 589 pads, 4.28 × 4.28 mm each, 5.08 mm pitch", L.pad_text(62, 38, 2, .8))
ok("keine Fehler", not errs); os._exit(0)
