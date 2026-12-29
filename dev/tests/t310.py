"""Anschlussdrähte auf der Pad-Platine mit der Maus ziehen: Einrasten, Reichweite, Drehen, Spiegeln, Speichern, Abbruch, Druckbild. Aufruf: python3 t310.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, json, math, faulthandler
faulthandler.dump_traceback_later(90, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt310"); shutil.rmtree("/tmp/cfgt310", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QImage, QPainter
from PySide6.QtCore import Qt, QPointF, QRectF
from PySide6.QtTest import QTest
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t310"; os.makedirs(OUT, exist_ok=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a))
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
app = QApplication([]); w = L.MainWindow(); w.resize(1500, 950); w.show(); app.processEvents(); m, v = w.model, w.view
def new(kind="pad", ground=0, W=70, H=50):
    o = {"w": W, "h": H, "kind": kind, "strip_dir": "h", "pad_n": 2, "pad_gap": .8 if not ground else .5, "pad_ground": ground, "mount": bool(ground)}
    m.components, m.wires = [], []; m.set_kind(o); m.reset(*L.board_grid(o), W, H); w._short_state = None; v.sel = None; v.set_tool("select"); v.commit(); v.fit(); app.processEvents()
def put(t, x, y, rot=0, val="", mir=False, **p): c = v.make_comp(next(e for e in L.LIB if e[2] == t), x, y, rot, value=val, mir=mir); c["p"].update(p); m.next_id += 1; m.components.append(c); v.commit(); return c
def at(p): return v.mapFromScene(QPointF(p[0] * L.G, p[1] * L.G))
def pull(a, b, mods=Qt.NoModifier, up=True):
    QTest.mousePress(v.viewport(), Qt.LeftButton, mods, at(a)); QTest.mouseMove(v.viewport(), at(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2))); QTest.mouseMove(v.viewport(), at(b))
    if up: QTest.mouseRelease(v.viewport(), Qt.LeftButton, mods, at(b))
    app.processEvents()
R, T, E = "widerstand_0207_0_25_0_6_w_liegend", "bc546_7_8_npn", "elko_radial"
new(); c = put(R, 6, 6, val="1k"); a, b = L.comp_pins(c); body = [s for s in L.comp_shapes(c) if s[0] == "poly"]; n = len(m._undo) if hasattr(m, "_undo") else None
pull(b, (b[0] + 3.2, b[1] + 2.9)); ok("Drahtende gezogen, rastet ein", L.comp_pins(c) == [a, (b[0] + 3, b[1] + 3)], L.comp_pins(c))
ok("Körper bleibt liegen", [s for s in L.comp_shapes(c) if s[0] == "poly"] == body and (c["x"], c["y"]) == (6, 6)); ok("Bauteil markiert", v.sels == [("c", c["id"])])
ok("Verbindung folgt dem Draht", c["id"] and L.comp_pins(c)[1] in L.compute_net(m, (b[0] + 3, b[1] + 3))[0] and len(L.find_open_pins(m)[0]) == 2)
s = m.dump(); m.load_str(s); c = m.components[0]; ok("Speichern und Laden", L.comp_pins(c)[1] == (b[0] + 3, b[1] + 3) and m.dump() == s); v.undo(); ok("Rückgängig in einem Schritt", L.comp_pins(m.components[0]) == [a, b] and "legs" not in m.components[0]); v.redo(); c = m.components[0]
pull(L.comp_pins(c)[1], b); ok("Zurück an den alten Platz: kein Feld mehr", "legs" not in c, c.get("legs"))
pull(b, (b[0] + 40, b[1])); ok("Reichweite 10 Rasterpunkte", L.comp_pins(c)[1] == (b[0] + 10, b[1]), L.comp_pins(c)); v.reset_leads(); ok("Zurücksetzen", L.comp_pins(c) == [a, b])
pull(b, a); ok("Nie auf den eigenen anderen Anschluss", L.comp_pins(c)[1] != a, L.comp_pins(c)); v.reset_leads(); before = m.dump()
pull(b, (b[0] + 2, b[1] + 2), up=False); QTest.keyClick(v, Qt.Key_Escape); ok("Esc bricht ab", m.dump() == before and v.leg_drag is None); QTest.mouseRelease(v.viewport(), Qt.LeftButton, Qt.NoModifier, at(b))
QTest.mouseClick(v.viewport(), Qt.LeftButton, Qt.NoModifier, at(b)); ok("Nur Klick ändert nichts", m.dump() == before)
pull(b, (b[0] + 1, b[1] + 2), Qt.AltModifier); ok("Alt: ganzes Bauteil", L.comp_pins(c) == [(a[0] + 1, a[1] + 2), (b[0] + 1, b[1] + 2)], L.comp_pins(c))
mid = (L.comp_pins(c)[0][0] + 1.6, L.comp_pins(c)[0][1]); pull(mid, (mid[0] - 1, mid[1] - 2)); ok("Am Körper: ganzes Bauteil", L.comp_pins(c) == [a, b], L.comp_pins(c))
d = put(R, 6, 12); v.sels = [("c", c["id"]), ("c", d["id"])]; pull(a, (a[0] + 2, a[1])); ok("Mehrfachauswahl wandert zusammen", "legs" not in c and c["x"] == 8 and d["x"] == 8)
# Drehen, Spiegeln: gezogene Drähte gehen mit
bad = []
for t in (R, T, E):
    for rot in range(8):
        for mir in (False, True):
            new(); c = put(t, 13, 9, rot, mir=mir); k = len(L.comp_pins(c)) - 1; q = (L.comp_pins(c)[k][0] + 2, L.comp_pins(c)[k][1] + 1); L.pull_lead(c, k, q); v.commit()
            if L.comp_pins(c)[k] != q: bad.append((t, rot, mir, "Ziel"))
            v.sels = [("c", c["id"])]; p = L.comp_pins(c); [v.rotate(1) for _ in range(8)]
            if L.comp_pins(c) != p: bad.append((t, rot, mir, "8 × 45°", p, L.comp_pins(c)))
            v.mirror_sel(); v.mirror_sel()
            if L.comp_pins(c) != p: bad.append((t, rot, mir, "Spiegeln"))
ok("Alle Lagen", not bad, bad[:4])
new(); c = put(R, 8, 8); L.pull_lead(c, 1, (14, 10)); v.sels = [("c", c["id"])]; v.rotate(2); ok("90° gedreht", L.comp_pins(c) == [(8, 8), (6, 14)], L.comp_pins(c)); v.rotate(-2)
v.copy_selected(); v.paste((8, 14)); e = m.components[-1]; q = L.comp_pins(e); ok("Kopie übernimmt den Draht", (q[1][0] - q[0][0], q[1][1] - q[0][1]) == (6, 2), q)
# Transistor, Beschriftung, Meldung
new(); c = put(T, 11, 9, val="BC547"); p = L.comp_pins(c); box = v.name_layout(c)[3]; pull(p[2], (p[2][0] + 1, p[2][1] - 5)); ok("Transistor: gespreiztes Beinchen weitergezogen", L.comp_pins(c)[:2] == p[:2] and L.comp_pins(c)[2] == (p[2][0] + 1, p[2][1] - 5), L.comp_pins(c)); ok("Beschriftung bleibt beim Körper", v.name_layout(c)[3] == box)
ok("Kein doppelter Knick: ein Strich je Beinchen", sum(s[0] == "line" and s[5] == L.LEG for s in L.comp_shapes(c)) == 2)
pull(L.comp_pins(c)[2], (p[1][0], p[1][1] + .9)); ok("Zwei Anschlüsse auf einem Pad: Meldung wie bisher", len(L.find_pad_clashes(m)) == (m.pad_at(L.comp_pins(c)[2]) == m.pad_at(p[1])))
v.sels = [("c", c["id"])]; v.set_splay(False); ok("Beinchen gerade setzt zurück", "legs" not in c and "splay" not in c)
# Massefläche
new(ground=4, W=160, H=100); c = put(R, 20, 16); p = L.comp_pins(c)[1]; g = next((x, y) for x in range(p[0] + 2, p[0] + 6) for y in range(p[1], p[1] + 5) if m.pad_at((x, y)) == L.GROUND); msg = []; v.message.connect(msg.append); pull(p, g); ok("Auf Masse gezogen", m.pad_at(L.comp_pins(c)[1]) == L.GROUND and any("Massefläche" in t for t in msg), msg[-2:])
i = next((x, y) for x in range(p[0], p[0] + 8) for y in range(p[1], p[1] + 8) if isinstance(m.pad_at((x, y)), tuple)); msg.clear(); pull(L.comp_pins(c)[1], i); ok("Auf Insel gezogen", L.comp_pins(c)[1] == i and any("Pad bei" in t for t in msg), msg[-2:])
c = put(R, 6, 3); p = L.comp_pins(c)[0]; pull(p, (m.mount_holes()[0][0] / 2.54 - .6, m.mount_holes()[0][1] / 2.54 - .6)); ok("Nicht in die Bohrung", m.pad_at(L.comp_pins(c)[0]) is not None)
# Ausgenommen
free = {t: L.can_pull_leads({"type": t, "p": {}, "x": 0, "y": 0}) for t in {e[2] for e in L.LIB}}
ok("ICs, SMD, Fassungen, Boards ausgenommen", not any(f for t, f in free.items() if L.category_of(t) in ("ICs", "TTL ICs", "IC sockets", "Operational amplifiers", "RF mixers", "Pads", "Microcontroller boards", "Displays", "RF connectors", "Transformers", "Relays", "Tubes") or L.DEFS[t].get("smd")))
ok("Bedrahtete dabei", all(free[t] for t in (R, T, E, "diode_do_41_liegend", "crystal_hc49u_v", "ringkern_amidon", "spannungsregler_to_220_7805", "to_78_metall_8_pins")) and not free["2n3055_npn"] and not free["sil_widerstandsnetzwerk"])
new(); c = put("opamp_ne5532_dip8", 8, 8); p = L.comp_pins(c)[0]; pull(p, (p[0] + 2, p[1])); ok("IC wandert als Ganzes", c["x"] == 10 and "legs" not in c)
new("dot"); c = put(R, 6, 6); p = L.comp_pins(c)[1]; pull(p, (p[0] + 2, p[1])); ok("Lochraster wie bisher", c["x"] == 8 and "legs" not in c)
for junk in ("x", [[9, 1, 1]], [[0, "a", 2]], [[0, 1]], [None], [[-1, 0, 0]], {"0": 1}): c["legs"] = junk; assert len(L.comp_pins(c)) == 2; v.refresh()
ok("Unsinnige Werte stören nicht", L.comp_pins(c) == L.comp_pins(L.without_legs(c)))
# Bilder
new(); r = put(R, 4, 4, val="4k7"); q = put(T, 12, 9, val="BC547"); e = put(E, 20, 4, val="10 µF"); L.pull_lead(r, 1, (11, 7)); L.pull_lead(q, 2, (17, 13)); L.pull_lead(e, 1, (24, 8)); d = put("diode_do_41_liegend", 4, 12, 1, val="1N4001"); L.pull_lead(d, 0, (2, 15)); v.sels = [("c", r["id"])]; v.commit()
def shot(name):
    r = v.scene_.board_rect(); im = QImage(int(r.width() * 2), int(r.height() * 2), QImage.Format_RGB32); im.fill(Qt.white); p = QPainter(im); p.setRenderHint(QPainter.Antialiasing); v.scene_.render(p, QRectF(im.rect()), r); p.end(); im.save(f"{OUT}/{name}.png")
shot("oben"); v.scene_.plain = True; v.sels = []; v.refresh(); shot("tinte"); v.scene_.plain = False; v.refresh()
new(ground=4); r = put(R, 9, 8, val="4k7"); pull(L.comp_pins(r)[1], (15.2, 11.1), up=False); shot("ziehen"); QTest.keyClick(v, Qt.Key_Escape)
ok("Englisch", L.EN["Anschlussdrähte zurücksetzen"] == "Reset leads"); ok("keine Fehler", not errs, errs)
os._exit(0)
