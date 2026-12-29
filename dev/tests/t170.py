"""IC-Klebeplatinen: Bibliothek, Netz (isoliert vom Kupfer), IC geht mit, Zeichnen, Gerber-ZIP, Dialog. Aufruf: python3 t170.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, re, zipfile, ast, faulthandler
faulthandler.dump_traceback_later(100, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt170"); shutil.rmtree("/tmp/cfgt170", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QFileDialog, QMessageBox
from PySide6.QtGui import QImage, QPainter
from PySide6.QtCore import Qt, QRectF
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t170"; os.makedirs(OUT, exist_ok=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a))
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
app = QApplication([]); w = L.MainWindow(); w.resize(1500, 950); w.show(); app.processEvents(); m, v = w.model, w.view
e = lambda t: next(x for x in L.LIB if x[2] == t)
def put(t, x, y, rot=0, val="", **p): c = v.make_comp(e(t), x, y, rot, value=val); c["p"].update(p); m.next_id += 1; m.components.append(c); return c
def new(kind="pad", W=160, H=100, **k): o = {"w": W, "h": H, "kind": kind, "strip_dir": "h", "pad_n": 2, "pad_gap": .8, **k}; m.components = []; m.set_kind(o); m.reset(*L.board_grid(o), W, H); v.sel = None
def wire(a, b, layer="top"): m.wires.append({"a": list(a), "b": list(b), "color": L.WIRE_COLORS["Rot"], "layer": layer})
net = lambda p: L.compute_net(m, p)[0]
ids = [d for d in L.DEF_ORDER if d.startswith("carrier_dip")]; ok("Elf Klebeplatinen ohne Fehler", len(ids) == 11 and not L.LIB_ERRORS, L.LIB_ERRORS)
bad = []
for d in ids:
    D = L.DEFS[d]; n = int(re.search(r"\d+", d)[0]); c = {"type": d, "p": {}, "x": 0, "y": 0}; row = 6 if d.endswith("wide") else 3; ic = {"type": "ic_dip_breit" if row == 6 else "ic_dip_schmal", "p": {"n": n}, "x": 0, "y": 0}
    pins = L.comp_pins(c); links = L.lug_links(c); area = L.glued_area(c); cu = [s for s in D["shapes"] if s["layer"] == "copper"]
    inside = lambda s, q: s["x"] <= q[0] <= s["x"] + s["w"] and s["y"] <= q[1] <= s["y"] + s["h"]
    lug = [{q for ab in links if ab[0] == p or ab[0] in {b for a, b in links if a == p} for q in ab} for p in pins]
    same = all(len(g) == 3 and len([s for s in cu if all(inside(s, q) for q in g)]) == 1 for g in lug)      # jede Verbindung liegt auf genau einer gezeichneten Fahne
    if not (pins == L.comp_pins(ic) and len(cu) == n and same and set().union(*lug) <= area and len(area) == (n // 2 + 2) * (row + 5)): bad.append((d, pins == L.comp_pins(ic), len(cu), same, len(area)))
ok("Pins wie beim IC, jede Fahne = 3 Rasterpunkte", not bad, bad)
# Pad-Platine: isoliert
new(); a = put("carrier_dip8", 10, 10); P = L.comp_pins(a); ok("Fahne = eigenes Netz", net(P[0]) == {(10, 13), (10, 14), (10, 15)}, net(P[0])); ok("Pad darunter getrennt, Pad daneben unverändert", len(net((20, 20))) == 4 and not L.find_pad_clashes(m))
u = put("opamp_ne5532_dip8", 10, 10); m.commit(); ok("IC sitzt darauf", L.seated_ics(m, a) == [u] and len(L.find_open_pins(m)[0]) == 8 and not L.find_pad_clashes(m))
r = put("smd_resistor_0805", 20, 17); wire((10, 15), L.comp_pins(r)[0]); ok("Draht am Fahnenende verbindet das IC", (u["id"], 0) not in L.find_open_pins(m)[0]); m.wires.clear()
wire((10, 15), (10, 18), "bot"); q = net((10, 13)); ok("Lötbrücke Fahne – Pad", {(10, 13), (10, 18), (10, 19), (11, 18)} <= q and (11, 13) not in q and (11, 15) not in q, q); m.wires.clear()
put("connection_pin", 10, 15, val="+12 V"); put("connection_pin", 11, 15, val="GND"); ok("Kein Kurzschluss über das Pad darunter", not L.find_shorts(m)); wire((10, 14), (11, 14)); s = L.find_shorts(m); ok("Kurzschluss zwischen Fahnen", len(s) == 1 and s[0]["kinds"] == {"lug", "top"} and all(len(p) == 2 for p in s[0]["path"]), s)
m.commit(); w.update_undo_state(); w.check_shorts(); app.processEvents(); w._shorts_dlg.close(); m.wires.clear()
v.sels = [("c", a["id"])]; w.update_props(); t1 = w.info.text(); v.sels = [("c", u["id"])]; w.update_props(); ok("Eigenschaften", "Bestückt mit: " in t1 and "Sitzt auf PCB1" in w.info.text(), (t1, w.info.text()))
for rot in range(0, 8, 2):
    new(); a = put("carrier_dip14", 20, 18, rot); P = L.comp_pins(a); ok(f"Drehung {rot * 45}°: 14 Netze zu 3 Punkten", all(len(net(p)) == 3 for p in P) and len(set().union(*map(net, P))) == 42)
new(); a = put("carrier_dip14", 20, 18, 1); ok("45°: ohne falsche Verbindungen", L.lug_links(a) == [] and all(net(p) == {p} for p in L.comp_pins(a)))
new(); a = put("carrier_dip8", 10, 10); a["mir"] = True; ok("Gespiegelt", all(len(net(p)) == 3 for p in L.comp_pins(a)))
# mitgehen, Klick
new(); a = put("carrier_dip8", 10, 10); u = put("opamp_ne5532_dip8", 10, 10); wire((10, 15), (10, 25)); m.commit(); v.refresh(); ok("Klick: IC, Draht auf der Fahne, Platine", v.hit(11.5, 11.5) == ("c", u["id"]) and v.hit(10, 15) == ("w", 0) and v.hit(12.5, 15.2) == ("c", a["id"]), (v.hit(11.5, 11.5), v.hit(10, 15), v.hit(12.5, 15.2)))
v.sels = [("c", a["id"])]; ok("IC geht mit", ("c", u["id"]) in v.move_items()); ok("Beschriftung nur vom IC", v.name_lines(a) == [] and v.name_lines(u))
# Streifenraster: Streifen und Lötbahn laufen darunter durch
new("strip"); a = put("carrier_dip8", 10, 10); q = net((0, 13)); ok("Streifen läuft unter der Platine durch, ohne Fahne", (m.cols - 1, 13) in q and (8, 13) in q and (9, 13) not in q and (10, 13) not in q and (10, 14) not in q, sorted(q)); m.cuts = [[11, 13]]; q = net((0, 13)); ok("Trennstelle darunter wirkt", (m.cols - 1, 13) not in q and (8, 13) in q); ok("Fahne auf Streifen getrennt", net((10, 13)) == {(10, 13), (10, 14), (10, 15)})
new("dot"); a = put("carrier_dip8", 10, 10); wire((5, 13), (12, 13), "bot"); wire((12, 13), (12, 30), "bot"); q, ws = L.compute_net(m, (5, 13)); ok("Lötbahn mit Knick unter der Platine, keine Fahne", (12, 30) in q and (10, 13) not in q and ws == {0, 1}, (sorted(q), ws)); ok("Fahne darüber frei", net((12, 13)) == {(12, 13), (12, 14), (12, 15)} and L.compute_net(m, (12, 13))[1] == set()); m.wires.clear(); wire((12, 15), (30, 5)); ok("Draht oben auf der Fahne", (30, 5) in net((12, 13)))
s = m.dump(); m.load_str(s); ok("Speichern und Laden", m.dump() == s)
# Bilder
new(W=100, H=80); put("carrier_dip8", 5, 5); put("opamp_ne5532_dip8", 5, 5, val="NE5532"); put("carrier_dip14", 14, 5); put("carrier_dip8", 28, 5, 2); put("carrier_dip28_wide", 5, 18); put("smd_resistor_0805", 5, 12, val="1k"); wire((5, 10), (5, 12), "bot"); wire((8, 10), (14, 10)); m.commit(); v.fit(); app.processEvents(); w.grab().save(OUT + "/fenster.png")
def shot(name, mirror, plain):
    v.mirror = mirror; v.scene_.plain = plain; v.refresh(); app.processEvents(); im = QImage(1600, 1240, QImage.Format_RGB32); im.fill(Qt.white); p = QPainter(im); p.setRenderHint(QPainter.Antialiasing); v.scene_.render(p, QRectF(im.rect()), QRectF(-20, -20, (m.cols + 1) * L.G, (m.rows + 1) * L.G)); p.end(); im.save(f"{OUT}/{name}.png")
shot("oben", False, False); shot("tinte", False, True); shot("rueck", True, False); v.mirror = v.scene_.plain = False; v.refresh()
# SMD: Netze, Wert, Kühlfläche, Bilder
new(); smd = [d for d in L.DEF_ORDER if d.startswith("carrier_") and "dip" not in d]; ok("Neun SMD-Größen", len(smd) == 9, smd)
for d in smd:
    m.components = []; c = put(d, 20, 15); P = L.comp_pins(c); N = [net(p) for p in P]; want = [2] * len(P) if "sot" not in d else [2, 8, 2]
    if [len(n) for n in N] != want or len(set().union(*N)) != sum(want) or len(L.find_open_pins(m)[0]) != len(P) or L.find_pad_clashes(m): ok("SMD " + d, False, N)
ok("SMD: Netze der Fahnen", True); ok("Alle Zeichen im Aufdruck vorhanden", not {ch for d in L.DEFS.values() for x in d.get("shapes", ()) if x.get("shape") == "print" for ch in x["text"]} - set(L.STROKES)); m.components = []; c = put("carrier_sot89", 20, 15); ok("SOT nicht gespreizt", "splay" not in c and L.comp_pins(c) == [(20, 20), (21, 20), (22, 20)], c); m.components = []; put("carrier_sot223", 20, 15); r = put("smd_resistor_0805", 21, 14); v.refresh(); ok("Klick: Widerstand auf der Fahne vor der Klebeplatine", v.hit(21.5, 14) == ("c", r["id"]))
new(W=130, H=100); at = [("carrier_sop8", 3, 4, "TL072"), ("carrier_sop14", 11, 4, "LM324"), ("carrier_sop16", 22, 4, "74HC4051"), ("carrier_msop10", 34, 4, "Si5351A"), ("carrier_sot89", 43, 4, "BFQ19"), ("carrier_sot223", 3, 15, "LM1117"), ("carrier_sop28", 10, 14, "FT232"), ("carrier_sop20", 28, 14, "X"), ("carrier_sop24", 3, 27, "Y")]
for t, x, y, val in at: put(t, x, y, val=val)
m.commit(); shot("smd", False, False); shot("smd_tinte", False, True); v.mirror = v.scene_.plain = False; v.refresh()
# Alte Breakout-Boards: nicht mehr in der Liste, alte Projekte öffnen
old = [d for d in L.DEFS if d.startswith("breakout_")]; ok("Neun alte Boards ausgeblendet", len(old) == 9 and not any(x[2] in old for x in L.LIB), old); new("dot")
for i, d in enumerate(old): m.components.append({"id": i + 1, "type": d, "name": "alt", "prefix": "U", "ref": f"U{i + 1}", "value": "X", "x": 2 + 14 * (i % 4), "y": 2 + 12 * (i // 4), "rot": 0, "p": {}})
m.next_id = 20; f = OUT + "/alt.lrp"; open(f, "w", encoding="utf-8").write(m.dump()); new("dot"); ok("Altes Projekt mit alten Boards", w.load_project(f, quiet=True) is not False and len(w.model.components) == 9 and all(len(L.comp_pins(c)) >= 3 for c in w.model.components)); m, v = w.model, w.view
# Fertigung
said = []; QMessageBox.information = staticmethod(lambda *a: said.append(a[2])); before = m.dump()
types = L.carrier_types(); ok("Zwei Breiten: 13 und 7 Größen", [(h, len(x)) for h, x in types.items()] == [(20.32, 13), (27.94, 7)], [(h, len(x)) for h, x in types.items()])
d = L.CarrierDialog(w); d.show(); app.processEvents(); ok("Vorschlag passt auf 100 × 100", "16 Klebeplatinen auf 93,98 × 81,28 mm" in d.result.text() and "\n" not in d.result.text(), d.result.text()); d.grab().save(OUT + "/dialog.png")
QFileDialog.getSaveFileName = staticmethod(lambda *a: (OUT + "/mix", "")); d.save_btn.click(); ok("ZIP gespeichert", zipfile.ZipFile(OUT + "/mix.zip").testzip() is None and len(zipfile.ZipFile(OUT + "/mix.zip").namelist()) == 7 and said)
d.width_box.setCurrentIndex(1); app.processEvents(); ok("Breite: Vorschlag", "6 Klebeplatinen auf 96,52 × 83,82 mm" in d.result.text() and "\n" not in d.result.text(), d.result.text()); QFileDialog.getSaveFileName = staticmethod(lambda *a: (OUT + "/wide.zip", "")); d.save_btn.click(); d.grab().save(OUT + "/dialog2.png")
d.sep.setCurrentIndex(1); QFileDialog.getSaveFileName = staticmethod(lambda *a: (OUT + "/print.zip", "")); d.save_btn.click(); d.sep.setCurrentIndex(0)
d.counts["carrier_dip40_wide"].setValue(0); d.rows[27.94].setValue(2); ok("Zu klein zum Ritzen gemeldet", "75 × 75" in d.result.text(), d.result.text()); d.counts["carrier_dip28_wide"].setValue(0); ok("Nichts gewählt: gesperrt", not d.save_btn.isEnabled()); d.counts["carrier_dip28_wide"].setValue(1); d.rows[27.94].setValue(1); QFileDialog.getSaveFileName = staticmethod(lambda *a: (OUT + "/single.zip", "")); d.save_btn.click(); ok("Einzelne Platine ohne Hinweis", "\n" not in d.result.text(), d.result.text())
d.reject(); d = L.CarrierDialog(w); ok("Eingaben gemerkt", d.width_box.currentIndex() == 1 and d.rows[27.94].value() == 1); d.reset_btn.click(); ok("Zurücksetzen", "16 Kleb" in d.result.text(), d.result.text()); ok("Projekt unverändert", m.dump() == before)
src = open(sys.argv[1] + "/SketchAndSolder.py", encoding="utf-8").read(); tree = ast.parse(src[src.index("MASK_MARGIN ="):src.index("MANUAL = ")]); miss = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "T" and isinstance(n.args[0], ast.Constant) and n.args[0].value not in L.EN]; ok("Alles übersetzt", not miss, miss)
L.set_lang("en"); L.init_library(); d = L.CarrierDialog(w); d.reset_btn.click(); ok("Englisch", "16 stick-on" in d.result.text() and "wide: DIP-8…28, SOP-8…16, MSOP-10, SOT-89…223" in d.width_box.itemText(0), (d.result.text(), d.width_box.itemText(0)))
L.set_lang("de"); ps = lambda ids, n, f: L.write_carrier_zip(OUT + "/" + f, L.carrier_panel([L.DEFS["carrier_" + i] for i in ids], n)); ps(("sop8", "sop14", "sop16", "sot89", "sot223"), 4, "smd1.zip"); ps(("sop20", "sop28"), 3, "smd2.zip"); ps(("msop10",), 1, "msop.zip")
ok("keine Fehler", not errs); os._exit(0)
