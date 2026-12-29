"""Warnung bei zwei Pins auf demselben Kupferstreifen, feste Spalten und Lötbrücken in den Listen. Aufruf: python3 t371.py <Testkopie> new [Ausgabeordner]"""
import sys, os, re, shutil, faulthandler
faulthandler.dump_traceback_later(90, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt371"); shutil.rmtree("/tmp/cfgt371", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QImage, QPainter
from PySide6.QtCore import Qt, QRectF
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t371"; os.makedirs(OUT, exist_ok=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a))
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
app = QApplication([]); w = L.MainWindow(); w.resize(1500, 950); w.show(); app.processEvents(); m, v = w.model, w.view
def new(kind="strip", d="h", mount=False, W=100, H=80):
    o = {"w": W, "h": H, "kind": kind, "strip_dir": d, "pad_n": 2, "pad_gap": .8, "pad_ground": 0, "mount": mount}
    m.components, m.wires, m.cuts = [], [], []; m.set_kind(o); m.reset(*L.board_grid(o), W, H); w._short_state = None; v.sel = None; v.set_tool("select"); v.commit(); v.fit(); app.processEvents()
def put(t, x, y, rot=0, val="", **p): c = v.make_comp(next(e for e in L.LIB if e[2] == t), x, y, rot, value=val); c["p"].update(p); m.next_id += 1; m.components.append(c); v.commit(); app.processEvents(); return c
bad = lambda: L.find_pad_clashes(m); shown = lambda: not w.pad_btn.isHidden()
R, T, IC = "widerstand_0207_0_25_0_6_w_liegend", "bc546_7_8_npn", "opamp_ne5532_dip8"
for d, along in (("h", 0), ("v", 2)):
    new(d=d); c = put(R, 10, 10, along); a, b = L.comp_pins(c)
    ok(f"{d}: Widerstand längs auf dem Streifen: Warnung", len(bad()) == 1 and shown() and "demselben Streifen" in w.pad_btn.text(), (bad(), w.pad_btn.text()))
    w.show_pad_clash(); ok(f"{d}: Klick wählt das Bauteil", v.sels == [("c", c["id"])])
    mid = [(a[0] + b[0]) // 2, (a[1] + b[1]) // 2]; m.cuts = [mid]; v.commit(); ok(f"{d}: Trennstelle dazwischen: keine Warnung", not bad() and not shown())
    m.cuts = [[2 * b[0] - mid[0], 2 * b[1] - mid[1]]]; v.commit(); ok(f"{d}: Trennstelle daneben hilft nicht", len(bad()) == 1)
    m.cuts = [[mid[0] + (d == "v"), mid[1] + (d == "h")]]; v.commit(); ok(f"{d}: Trennstelle im Nachbarstreifen hilft nicht", len(bad()) == 1)
    m.cuts = [list(a)]; v.commit(); ok(f"{d}: Pin auf der Trennstelle: kein Kupfer", not bad())
    m.cuts = []; c["rot"] = (along + 2) % 8; v.commit(); ok(f"{d}: quer zum Streifen: keine Warnung", not bad() and not shown())
new(); c = next(c for r in (0, 2) for c in [put(T, 12, 9, r)] if len({y for _x, y in L.comp_pins(c)}) == 1 or m.components.clear()); p = L.comp_pins(c); ok("Transistor längs: Warnung für alle Pins", len(bad()) == 2 and "und 1 weitere" in w.pad_btn.text(), w.pad_btn.text())
L.pull_lead(c, 0, (p[0][0], p[0][1] - 1)); L.pull_lead(c, 2, (p[2][0], p[2][1] + 1)); v.commit(); ok("Beinchen auseinandergezogen: Warnung weg", not bad() and not shown())
new(); c = next(c for r in (0, 2) for c in [put(IC, 12, 9, r)] if len({y for _x, y in L.comp_pins(c)}) == 4 or m.components.clear()); n = len(bad()); xs = [x for x, _y in L.comp_pins(c)]; m.cuts = [[(min(xs) + max(xs)) // 2, y] for y in {y for _x, y in L.comp_pins(c)}]; v.commit(); ok("DIP-IC: 4 Reihen gemeldet, nach dem Trennen keine", n == 4 and not bad(), (n, len(bad())))
for t in ("sma_buchse_stehend",): new(); c = put(t, 12, 9); names = {tuple(L.comp_pin_names(c)[k] for k in ks) for _c, *ks in bad()}; ok("Massestifte einer Buchse: keine Warnung untereinander", not any(a[0] == b[0] == "M" for a, b in names), names)
new("dot"); put(R, 10, 10); ok("Lochraster: nie", not bad() and not shown())
# Gegenprobe mit den Netzen: gemeldet wird genau, was die Kupferstreifen verbinden
wrong = []
for t in (R, T, IC, "elko_radial", "spannungsregler_to_220_7805"):
    for rot in range(0, 8, 2):
        for d in "hv":
            for cut in ([], [[13, 9], [14, 10], [12, 11]]):
                new(d=d, mount=True); c = put(t, 12, 9, rot); m.cuts = [list(q) for q in cut]; v.commit(); pins = L.comp_pins(c)
                net = any(b in L.compute_net(m, a)[0] for i, a in enumerate(pins) for b in pins[:i])
                if net != bool(bad()): wrong.append((t, rot, d, cut))
ok("Stimmt mit den Netzen überein", not wrong, wrong[:4])
new(); put(R, 10, 5, 0, "4k7"); put(T, 12, 10, 0, "BC547"); v.sels = []; v.refresh()
def shot(name):
    r = v.scene_.board_rect(); im = QImage(int(r.width()), int(r.height()), QImage.Format_RGB32); im.fill(Qt.white); q = QPainter(im); q.setRenderHint(QPainter.Antialiasing); v.scene_.render(q, QRectF(im.rect()), r); q.end(); im.save(f"{OUT}/{name}.png")
shot("streifen")
# Listen
new("pad"); put("elko_radial", 4, 4, val="10 µF/25 V"); put(R, 10, 4, val="100 kΩ/0,1 % Metallfilm"); put(R, 10, 9, val="1k"); c = put(T, 20, 9, val="BC547B"); c["ref"] = "Endstufe1"
m.wires.append({"a": [2, 12], "b": [6, 12], "color": L.WIRE_COLORS["Rot"], "layer": "bot"}); m.wires.append({"a": [2, 14], "b": [6, 14], "color": L.WIRE_COLORS["Rot"], "layer": "top"}); v.commit()
for lang, words in (("de", ("Lötbrücken:        1", "LÖTBRÜCKEN", "Lötbahn", "LÖTBAHN", " Sp ")), ("en", ("Solder bridges:", "SOLDER BRIDGES", "Solder trace", "SOLDER TRACE", " C "))):
    L.set_lang(lang); ls = w.list_lines(); t = "\n".join(ls)
    ok(f"{lang}: Lötbrücken", words[0] in t and words[1] in t and words[2] not in t and words[3] not in t, t)
    ok(f"{lang}: Pin 1 immer in derselben Spalte", len({x.index("Pin 1:") for x in ls if "Pin 1:" in x}) == 1, t)
    k = ls.index(next(x for x in ls if x.startswith("---"))); rows = [x for x in ls[k + 1:ls.index("", k)]]; col = ls[k - 1].rindex("  ") + 2; ok(f"{lang}: Stückliste, Spalte unter der Überschrift", all(x[col - 1:col] in ("", " ") and x[col:col + 1] != " " for x in rows), "\n".join(ls[k - 1:k + 9]))
    ok(f"{lang}: Werte bleiben ganz", all(x in t for x in ("10 µF/25 V", "1k", "BC547B")) and "100 kΩ/0,1 % Metallfilm" in t and "Endstufe1" in t, t)
    for kind in ("pad", "dot"):
        m.kind = kind; ls = w.list_lines(); i = next(i for i, x in enumerate(ls) if x.startswith("DRÄHTE" if lang == "de" else "WIRES")); ok(f"{lang} {kind}: Drähte in Spalten", len({x.index("→") for x in ls[i:] if "→" in x}) == 1, "\n".join(ls[i:i + 6]))
    m.kind = "pad"
L.set_lang("de"); ok("Lochraster behält „Lötbahnen unten“", (setattr(m, "kind", "dot") or "Lötbahnen unten:   1" in w.bom_text())); m.kind = "pad"
ok("list_row", L.list_row(("a", 3), (("Elko, Abstand 2,5 mm", "10 µF"), 16), ("x", 5)) == ["a   Elko, Abstand    x", "    2,5 mm 10 µF"] and L.list_row(("", 3), ("", 4)) == [""] and L.list_row(("abcdefgh", 4), ("z", 1)) == ["abcd z", "efgh"], L.list_row(("a", 3), (("Elko, Abstand 2,5 mm", "10 µF"), 16), ("x", 5)))
o = {**w.print_opts, "plain": True, "lists": True}; q = w._make_printer(o); q.setOutputFormat(L.QPrinter.PdfFormat); q.setOutputFileName(OUT + "/listen.pdf"); w.paint_print(q, o); ok("PDF", os.path.getsize(OUT + "/listen.pdf") > 2000)
ok("keine Fehler", not errs, errs)
os._exit(0)
