"""Befestigungsbohrungen auf Loch- und Streifenraster: Lage, entfallene Löcher, Streifen, Meldung, Speichern, Dialog, Druck. Aufruf: python3 t306.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, json, math, faulthandler
faulthandler.dump_traceback_later(90, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt306"); shutil.rmtree("/tmp/cfgt306", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QCheckBox, QLabel
from PySide6.QtGui import QImage, QPainter
from PySide6.QtCore import Qt, QRectF, QTimer
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t306"; os.makedirs(OUT, exist_ok=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a))
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
app = QApplication([]); w = L.MainWindow(); w.resize(1500, 950); w.show(); app.processEvents(); m, v = w.model, w.view
def opt(kind="dot", mount=True, W=160, H=100, d="h"): return {"w": W, "h": H, "kind": kind, "strip_dir": d, "pad_n": 2, "pad_gap": .8, "pad_ground": 0, "mount": mount}
def new(**k): o = opt(**k); m.components, m.wires = [], []; m.set_kind(o); m.reset(*L.board_grid(o), o["w"], o["h"]); w._short_state = None; v.sel = None
def put(t, x, y, rot=0, val="", **p): c = v.make_comp(next(e for e in L.LIB if e[2] == t), x, y, rot, value=val); c["p"].update(p); m.next_id += 1; m.components.append(c); return c
def wire(a, b, layer="top"): m.wires.append({"a": list(a), "b": list(b), "color": L.WIRE_COLORS["Rot"], "layer": layer})
new(mount=False); plain = m.dump(); ok("Ohne Option: kein Feld, keine Bohrung", "mount" not in json.loads(plain) and not m.mount_holes() and not m.lost_points())
def frei(): return {(x, y) for x in range(m.cols) for y in range(m.rows) if any(min(a, b - a) < 10.5 for a, b in [(m.board_mm(x, y)[0], m.w_mm)]) and any(min(a, b - a) < 10.5 for a, b in [(m.board_mm(x, y)[1], m.h_mm)])}
new(); lost = m.lost_points(); ok("Europakarte: 4 Bohrungen, je Ecke 4 × 4 Löcher frei, gleiches Raster", len(m.mount_holes()) == 4 and {(x, y) for x in range(4) for y in range(4)} <= lost and len(lost) == 64 and (m.cols, m.rows) == (62, 39), lost)
ok("Spiegelbildlich", {(61 - x, y) for x, y in lost} == lost == {(x, 38 - y) for x, y in lost})
ok("Kupfer bleibt außerhalb Ø 9 mm um jede Bohrung", all(math.dist(m.board_mm(x, y), h) - 1 >= 4.5 for x in range(62) for y in range(39) if (x, y) not in lost for h in m.mount_holes()))
for W, H, n in ((17, 40, 0), (18, 18, 0), (18, 40, 4), (80, 20, 4), (70, 50, 4), (100, 160, 4)): new(W=W, H=H); assert len(m.mount_holes()) == n and m.lost_points() == (frei() if n else set()) and len(m.lost_points()) < m.cols * m.rows, (W, H)
ok("Andere Größen", True)
# Streifen
new(kind="strip"); ok("Streifen enden vor den Ecken", all(L.compute_net(m, (9, y))[0] == {(x, y) for x in range(4, 58)} for y in (0, 3, 35, 38)) and len(L.compute_net(m, (9, 4))[0]) == 62)
pc = v.scene_.strip_pieces(0); ok("Gezeichnet wie gerechnet", len(pc) == 1 and 3.2 < pc[0][0] < 3.6 and 57.4 < pc[0][1] < 57.8 and v.scene_.strip_pieces(10) == [(-0.9, 61.9)], (pc, v.scene_.strip_pieces(10))); m.cuts = [[20, 0], [1, 0]]; pc = v.scene_.strip_pieces(0); ok("Mit Trennstelle", len(pc) == 2 and 3.2 < pc[0][0] < 3.6, pc); m.cuts = []
new(kind="strip", d="v"); ok("Senkrecht", L.compute_net(m, (0, 10))[0] == {(0, y) for y in range(4, 35)} and len(L.compute_net(m, (4, 10))[0]) == 39)
new(kind="strip"); put("connection_pin", 9, 1, val="+12 V"); put("connection_pin", 1, 1, val="GND"); ok("Kein Kurzschluss über die Ecke", not L.find_shorts(m)); m.mount = False; ok("Ohne Bohrung: Kurzschluss", len(L.find_shorts(m)) == 1)
# Meldung
new(); r = put("cap", 1, 1, span=5); wire((1, 2), (6, 2)); m.commit(); w.update_undo_state(); app.processEvents(); ok("Pin und Draht auf Bohrung gemeldet", {q for q, _p in L.find_mount_clashes(m)} == {("c", r["id"]), ("w", 0)} and w.pad_btn.isVisible() and "kupferfreien Bereich" in w.pad_btn.text() and "1 weitere" in w.pad_btn.text(), (L.find_mount_clashes(m), w.pad_btn.text()))
w.pad_btn.click(); ok("Klick wählt das Bauteil", v.sel == ("c", r["id"])); r["y"] = 8; m.wires.clear(); v.commit(); app.processEvents(); ok("Verschoben: Meldung weg", not w.pad_btn.isVisible())
wire((0, 2), (5, 2), "bot"); ok("Lötbahn über die Bohrung gemeldet", L.find_mount_clashes(m)); m.wires.clear(); scr = next(e for e in L.LIB if "M4 (Kopf)" in e[0]); put(scr[2], 1, 1); ok("Schraube in der Bohrung ist richtig", not L.find_mount_clashes(m), L.find_mount_clashes(m))
# Speichern
new(kind="strip"); m.commit(); s = m.dump(); new(mount=False); ok("Alte Datei ohne Feld", json.loads(plain).get("mount") is None); m.load_str(s); ok("Speichern und Laden", m.mount and m.dump() == s); m.load_str(plain); ok("Alte Datei öffnet ohne Bohrungen und bleibt gleich", not m.mount and m.dump() == plain)
f = OUT + "/p.lrp"; m.load_str(s); L.write_project_json(f, m); ok("Projektdaten-JSON", json.load(open(L.project_json_path(f)))["board"]["mount"] is True)
# Dialog
def drive(kind, on=None, shot=None, size=None):
    def go():
        d = w._board_dialog; d.cards[kind].click(); c = d.mount; app.processEvents()
        if on is not None: c.setChecked(on)
        if size: d.own.setChecked(True); [sp.setValue(size) for sp in d.findChildren(L.QDoubleSpinBox)[:2]]
        app.processEvents(); seen.append((c.isVisible(), c.isEnabled(), " ".join(l.text() for l in d.findChildren(QLabel) if l.isVisible())))
        if shot: d.grab().save(f"{OUT}/{shot}.png")
        d.accept()
    return go
seen = []; new(mount=False); m.commit(); QTimer.singleShot(150, drive("strip", True, "dialog")); w.board_size(); ok("Dialog schaltet ein", m.mount and m.kind == "strip" and seen[-1][:2] == (True, True) and "vier Bohrungen 4 mm" in seen[-1][2], seen); v.undo(); ok("Rückgängig", not m.mount); v.redo()
QTimer.singleShot(150, drive("strip")); w.board_size(); ok("Bleibt eingeschaltet", m.mount); QTimer.singleShot(150, drive("pad")); w.board_size(); ok("Pad-Platine: Bohrungen bleiben", seen[-1][:2] == (True, True) and len(m.mount_holes()) == 4 and len(m.pads()) == 573); v.undo(); QTimer.singleShot(150, drive("dot", None, None, 15)); w.board_size(); ok("Zu klein: Häkchen ausgegraut", not seen[-1][1] and not m.mount_holes(), seen[-1])
# Bilder und Druck
def shot(name, mirror=False, plain=False, k=2.4):
    v.mirror, v.scene_.plain, v.scene_.printing = mirror, plain, plain; v.refresh(); app.processEvents(); b = v.ext_rect(); im = QImage(int(b.width() * k), int(b.height() * k), QImage.Format_RGB32); im.fill(Qt.white); p = QPainter(im); p.setRenderHint(QPainter.Antialiasing)
    v.scene_.render(p, QRectF(im.rect()), b); p.end(); im.save(f"{OUT}/{name}.png"); v.mirror = v.scene_.plain = v.scene_.printing = False; v.refresh()
for kind in ("dot", "strip"):
    new(kind=kind, W=70, H=50); m.commit(); v.refresh(); shot(kind + "_oben"); shot(kind + "_unten", True); shot(kind + "_tinte", True, True)
t = "\n".join(w.list_lines()); ok("Liste nennt die Bohrungen", "Vier Bohrungen 4 mm" in t and "Entfallene Löcher" in t and "9,5 × 9,5 mm" in t, t); o = {**w.print_opts, "plain": True, "lists": True}; q = w._make_printer(o); q.setOutputFormat(L.QPrinter.PdfFormat); q.setOutputFileName(OUT + "/druck.pdf"); w.paint_print(q, o); ok("Druck", os.path.getsize(OUT + "/druck.pdf") > 2000)
L.set_lang("en"); t = "\n".join(w.list_lines()); ok("Englisch", "Four 4 mm holes" in t and "MOUNTING" in t, t)
L.set_lang("de"); new(); put(next(e for e in L.LIB if e[0] == "IC DIP-8")[2], 10, 10); ok("Nummerieren nennt die Kategorie", any(k[2] == "ICs (unspezifisch)" for k in m.number_kinds()), m.number_kinds())
L.DEFS["alt_fassung"] = {"category": "ICs", "socket": True}; L.DEFS["alt_ic"] = {"category": "ICs"}; ok("Fassung und IC aus alten Dateien", (L.category_of("alt_fassung"), L.category_of("alt_ic")) == ("IC sockets", "ICs")); del L.DEFS["alt_fassung"], L.DEFS["alt_ic"]
o = opt("pad"); o.update(pad_ground=4, pad_gap=.5); m.set_kind(o); m.components = []; m.reset(*L.board_grid(o), 160, 100); ok("Massefläche behält ihr Kupfer", m.pad_at((3, 1)) == L.GROUND and len(m.lost_points()) == len([1 for x in range(m.cols) for y in range(m.rows) if m.pad_at((x, y)) is None]) <= 16)
ok("keine Fehler", not errs, errs); os._exit(0)
