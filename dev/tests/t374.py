"""Gleichheitszeichen auf absichtlich verbundenen Pins: wann es erscheint, nicht im Druck und PNG. Aufruf: python3 t374.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, faulthandler
faulthandler.dump_traceback_later(60, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt374"); shutil.rmtree("/tmp/cfgt374", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QGraphicsPathItem
from PySide6.QtGui import QImage
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t374"; os.makedirs(OUT, exist_ok=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a))
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
app = QApplication([]); w = L.MainWindow(); w.resize(1100, 750); w.show(); app.processEvents(); m, v = w.model, w.view
def new(kind="strip"):
    o = {"w": 60, "h": 40, "kind": kind, "strip_dir": "h", "pad_n": 2, "pad_gap": .8, "pad_ground": 0, "mount": False}
    m.components, m.wires, m.cuts = [], [], []; m.set_kind(o); m.reset(*L.board_grid(o), 60, 40); w._short_state = None; v.sel = None; v.set_tool("select"); v.commit(); v.fit(); app.processEvents()
def put(t, x, y, rot=0, val="", **p): c = v.make_comp(next(e for e in L.LIB if e[2] == t), x, y, rot, value=val); c["p"].update(p); m.next_id += 1; m.components.append(c); v.commit(); app.processEvents(); return c
signs = lambda: sorted({(round(i.path().boundingRect().center().x() / L.G), round(i.path().boundingRect().center().y() / L.G)) for i in v.scene_.items() if isinstance(i, QGraphicsPathItem) and i.pen().color().name() == L.TIED_COLOR})
R, T = "widerstand_0207_0_25_0_6_w_liegend", "bc546_7_8_npn"
new(); c = put(R, 5, 4, val="4k7"); a, b = L.comp_pins(c); ok("Ohne Kennzeichnung kein Zeichen", not signs())
v.set_tied([(c["id"], 0, 1)], True); ok("Zeichen auf beiden Pins", signs() == sorted([a, b]), signs()); v.set_tied([(c["id"], 0, 1)], False); ok("Aufgehoben: weg", not signs()); v.set_tied([(c["id"], 0, 1)], True)
m.cuts = [[a[0] + 1, a[1]]]; v.commit(); ok("Trennstelle dazwischen: kein Zeichen", not signs()); m.cuts = []; v.commit(); ok("Trennstelle weg: wieder da", len(signs()) == 2)
c["rot"] = 2; v.commit(); ok("Quer gedreht: kein Zeichen", not signs()); c["rot"] = 0; v.commit()
t = put(T, 14, 8, val="BC547"); k = [(t["id"], x, y) for _c, x, y in L.find_pad_clashes(m)]; v.set_tied(k[:1], True); ok("Rot und Blau nebeneinander", len(signs()) == 4 and len(L.find_pad_clashes(m)) == 1, signs())
v.sels = []; v.refresh(); w.grab().save(OUT + "/fenster.png"); v.grab().save(OUT + "/oben.png"); w.mirror_act.trigger(); app.processEvents(); ok("Auch in der Ansicht Lötseite", len(signs()) == 4); v.grab().save(OUT + "/loetseite.png"); w.mirror_act.trigger(); app.processEvents()
# PNG und Druck: Bild mit und ohne Kennzeichnung ist gleich
new(); c = put(R, 5, 4); c["tied"] = [[0, 1]]; v.commit(); png = lambda n: v.export_png(f"{OUT}/{n}.png") and QImage(f"{OUT}/{n}.png")
blue = lambda im: sum(im.pixelColor(x, y).name() == L.TIED_COLOR for x in range(0, im.width()) for y in range(int(im.height() * .1), int(im.height() * .6)))
im = png("mit"); ok("PNG ohne Zeichen, danach wieder am Bildschirm", blue(im) == 0 and len(signs()) == 2, blue(im))
v.scene_.printing = True; v.refresh(); ok("Druck ohne Zeichen", not signs()); v.scene_.printing = False; v.refresh(); ok("Danach wieder da", len(signs()) == 2)
new("pad"); c = put(R, 4, 4); L.pull_lead(c, 0, (4, 4)); L.pull_lead(c, 1, (5, 5)); v.commit(); v.set_tied([(c["id"], 0, 1)], True); ok("Pad-Platine", signs() == [(4, 4), (5, 5)], signs()); v.sels = []; v.refresh(); v.grab().save(OUT + "/pad.png")
new("dot"); c = put(R, 5, 4); c["tied"] = [[0, 1]]; v.commit(); ok("Lochraster: nie", not signs())
ok("keine Fehler", not errs, errs); os._exit(0)
