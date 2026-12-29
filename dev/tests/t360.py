"""SMD-Bauteile: Zahlencode der Widerstände, Kennwerte, SOT-23 auf Pad-Platine und Lochraster, Dioden, Ansichten. Aufruf: python3 t360.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, math, faulthandler
faulthandler.dump_traceback_later(90, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt360"); shutil.rmtree("/tmp/cfgt360", ignore_errors=True); sys.path.insert(0, sys.argv[1])
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t360"; os.makedirs(OUT, exist_ok=True)
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a))
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QComboBox, QLabel
from PySide6.QtGui import QImage, QPainter
from PySide6.QtCore import Qt, QRectF
app = QApplication([]); w = L.MainWindow(); w.resize(1500, 950); w.show(); app.processEvents(); m, v = w.model, w.view
e = lambda t: next(x for x in L.LIB if x[2] == t)
def put(t, x, y, rot=0, val=None, tol=None):
    c = v.make_comp(e(t), x, y, rot); m.next_id += 1; m.components.append(c)
    if val is not None: c["value"] = val
    if tol: c["tol"] = tol
    return c
def new(kind="pad", n=2, W=100, H=70, **k):
    o = {"w": W, "h": H, "kind": kind, "strip_dir": "h", "pad_n": n, "pad_gap": .8, **k}; m.components, m.wires = [], []; m.set_kind(o); m.reset(*L.board_grid(o), W, H); v.sel = None
ok("Bibliothek ohne Fehler", not L.LIB_ERRORS, L.LIB_ERRORS)
# Zahlencode
for val, tol, want in (("4k7", "5", "472"), ("4k7", "1", "4701"), ("10", "5", "100"), ("10", "1", "10R0"), ("4R7", "5", "4R7"), ("4,7", "1", "4R70"), ("0R22", "5", "R22"), ("0.47", "1", "R470"),
                       ("0", "5", "0"), ("1M", "5", "105"), ("1M", "1", "1004"), ("100", "5", "101"), ("100", "1", "1000"), ("4k75", "5", "4751"), ("49k9", "1", "4992"), ("220", "10", "221"),
                       ("10M", "5", "106"), ("99R", "5", "990"), ("1", "5", "1R0"), ("9R1", "5", "9R1"), ("1.05", "5", "1R05"), ("0R047", "1", "R047"), ("12345", "1", ""), ("47", "5", "470"), ("56R2", "1", "56R2"), ("8k2", "2", "8201")):
    ok(f"Code {val} ±{tol} % = {want or 'keiner'}", L.smd_code(L.parse_ohm(val), tol) == want, L.smd_code(L.parse_ohm(val), tol))
def back(s, four):
    """Zahlencode wieder in Ohm umrechnen."""
    return float(s.replace("R", ".")) if "R" in s else int(s[:-1] or 0) * 10 ** int(s[-1])
E96 = [round(10 ** (i / 96), 2) for i in range(96)]; E24 = [1, 1.1, 1.2, 1.3, 1.5, 1.6, 1.8, 2, 2.2, 2.4, 2.7, 3, 3.3, 3.6, 3.9, 4.3, 4.7, 5.1, 5.6, 6.2, 6.8, 7.5, 8.2, 9.1]
bad = [(a, d, t) for S, t in ((E24, "5"), (E96, "1"), (E24, "1")) for a in S for d in range(0, 7) if abs(back(L.smd_code(a * 10 ** d, t) or "0", t == "1") / (a * 10 ** d) - 1) > 1e-6 or len(L.smd_code(a * 10 ** d, t)) != (4 if t == "1" else 3)]
ok("E24 und E96, 1 Ω bis 10 MΩ: Code ergibt wieder den Wert", not bad, bad[:5])
code = lambda c: next((s for s in L.comp_shapes(c) if s[0] == "code"), None)
new(); c = put("smd_resistor_0805", 5, 6, val="4k7"); ok("Aufdruck 472, Wert bleibt daneben", code(c)[4] == "472" and v.name_lines(c) == [c["ref"], "4k7"], (code(c), v.name_lines(c)))
c["value"] = ""; ok("Ohne Wert kein Aufdruck", code(c) is None); c["value"] = "siehe Text"; ok("Text ohne Aufdruck", code(c) is None); c["value"] = "4k7"
m.commit(); v.sels = [("c", c["id"])]; w.update_props(); app.processEvents()
lab = lambda: w.param_w.findChild(QLabel, "smd_code"); box = lambda: next(b for b in w.param_w.findChildren(QComboBox) if b.findData("0.05") >= 0)
ok("Eigenschaften: Aufdruck und Toleranz ohne Ringe", "472" in lab().text() and box().itemText(box().findData("1")) == "±1 %" and "Ring" not in "".join(box().itemText(i) for i in range(box().count())), [box().itemText(i) for i in range(box().count())])
box().setCurrentIndex(box().findData("1")); [app.processEvents() for _ in range(5)]; ok("Toleranz 1 %: 4701", "4701" in lab().text() and code(m.comp(c["id"]))[4] == "4701", lab().text())
w.val_edit.setText("10k"); w.apply_props(); [app.processEvents() for _ in range(5)]; ok("Wert geändert: 1002", "1002" in lab().text(), lab().text())
s = m.dump(); m.load_str(s); ok("Speichern und Laden", m.dump() == s)
# Kennwerte
for t in ("smd_resistor_0805", "smd_resistor_1206"): ok("Kennwerte " + t, len(L.specs_of(t)[1]) >= 10 and "Yageo" in L.specs_of(t)[0])
S = [x[2] for x in L.LIB if x[2].startswith("smd_") and L.category_of(x[2]) in ("Transistors and FETs", "Diodes")]
ok("23 SMD-Halbleiter und 8 SMD-LEDs", len(S) == 31, len(S))
for t in S:
    if L.is_generic(t): continue
    rows = L.specs_of(t)[1]; ok("Kennwerte und Belegung " + t, len(rows) >= 5 and "Quelle" in L.specs_of(t)[0] and [r.get("name") if isinstance(r, dict) else r for r in L.DEFS[t].get("pinout", L.pinout_of(t)[1])] is not None and L.pinout_of(t)[1], rows)
f = lambda t, val: [r for r in L.specs_of(t, val)[1]]
ok("BC847B: nur seine Zeilen", [r[3] for r in f("smd_bc846_7_8", "BC847B") if "UCEO" in r[0]] == ["45"] and [r[1] for r in f("smd_bc846_7_8", "BC847B") if "hFE" in r[0]] == ["200"], f("smd_bc846_7_8", "BC847B"))
ok("MMBFJ310: nur seine Zeilen", [r[1] for r in f("smd_mmbfj309_310", "MMBFJ310") if "IDSS" in r[0]] == ["24"], f("smd_mmbfj309_310", "MMBFJ310"))
ok("SS14: 40 V", [r[3] for r in f("smd_ss12_14", "SS14") if "Sperrsp" in r[0]] == ["40"]); ok("BZT52C5V1: 4,85–5,36 V", ("4,85", "5,1", "5,36") == f("smd_bzt52", "BZT52C5V1")[0][1:4], f("smd_bzt52", "BZT52C5V1")[0]); ok("10V", f("smd_bzt52", "10V")[0][3] == "10,50")
ok("Typ steht als Wert", [L.type_value(t) for t in ("smd_bc846_7_8", "smd_mmbt3904", "smd_bzt52", "smd_s1a_s1m", "smd_2n7002", "smd_sot23")] == ["BC846/7/8", "MMBT3904", "BZT52", "S1x", "2N7002", ""], [L.type_value(t) for t in S])
ok("Bedrahtete Typen unverändert gefunden", next(x[0] for x in L.LIB if x[0].startswith("BC546/7/8")) == "BC546/7/8 (NPN)" and L.types_in("BC546/7/8") == ["BC546", "BC547", "BC548"])
# SOT-23 auf der Pad-Platine: jedes Beinchen auf eigenem Pad, und zwar mit seiner wirklichen Lötfläche
def feet(c):
    """Beinchen als Flächen: Mitte des äußeren Endes und Ecken, in Rasterkoordinaten."""
    return [s[1] for s in L.comp_shapes(c) if s[0] == "poly"][:3]
for n in (1, 2, 3):
    for rot in range(0, 8, 2):
        new(n=n); x = y = 6 * n - 1 if n > 1 else 6; c = put("smd_bc846_7_8", 0, 0, rot); px, py = L.comp_pins(c)[0], None
        hit = None
        for dx in range(5, 12):
            for dy in range(5, 12):
                c["x"], c["y"] = dx, dy
                if not L.find_pad_clashes(m): hit = hit or (dx, dy)
        c["x"], c["y"] = hit or (5, 5)
        pads = [m.pad_at(p) for p in L.comp_pins(c)]
        # tiefster Punkt jedes Beinchens liegt auf dem Pad seines Pins, kein Eckpunkt auf einem fremden Pad
        good = bool(hit) and len(set(pads)) == 3
        for poly, own in zip(feet(c), pads):
            r = m.pad_rect(*own); a = [(q[0], q[1]) for q in poly]
            pts = [(a[0][0] + (a[1][0] - a[0][0]) * i / 8 + (a[3][0] - a[0][0]) * j / 8, a[0][1] + (a[1][1] - a[0][1]) * i / 8 + (a[3][1] - a[0][1]) * j / 8) for i in range(9) for j in range(9)]
            on = sum(r.contains(*p) for p in pts) / len(pts); other = [q for q in pads if q != own and any(m.pad_rect(*q).contains(*p) for p in pts)]
            good &= on > 0.5 and not other
        ok(f"SOT-23, {n} Punkte je Pad, Drehung {rot * 45}°: Beinchen auf eigenen Pads", good, (hit, pads))
new(); c = put("smd_bc846_7_8", 5, 5); P = dict(zip(L.comp_pin_names(c), L.comp_pins(c))); ok("Pad-Platine von oben: B links, E rechts, C darüber", P["B"][0] < P["E"][0] and P["B"][1] == P["E"][1] and P["C"][1] < P["B"][1], P)
new("dot"); c = put("smd_bc846_7_8", 5, 5); P = dict(zip(L.comp_pin_names(c), L.comp_pins(c))); ok("Lochraster durch die Platine: B rechts", P["B"][0] > P["E"][0], P)
ctr = [(sum(q[0] for q in p) / 4, sum(q[1] for q in p) / 4) for p in feet(c)]; ok("Beinchen auf den Lötaugen (unter 0,9 mm daneben)", all(math.dist(a, b) * 2.54 < .9 for a, b in zip(ctr, L.comp_pins(c))), [math.dist(a, b) * 2.54 for a, b in zip(ctr, L.comp_pins(c))])
new(); c = put("smd_bat54", 5, 5); ok("BAT54: Pin 2 (NC) zählt nicht als offen", len([1 for i, k in L.find_open_pins(m)[0] if i == c["id"]]) == 2, L.find_open_pins(m))
ok("Schaltzeichen", [L.diode_kind(put(t, 9, 9)) for t in ("smd_1n4148w", "smd_ss12_14", "smd_bzt52")] == ["diode", "schottky", "zener"])
# Werte, die am 27.12.2026 an der Datenblattseite nachgeprüft wurden: (Typ, Kennwert, Bedingung, min, max oder typ)
def val(t, name, cond): return [(r.get("min", ""), r.get("typ", ""), r.get("max", "")) for r in L.DEFS[t]["specs"] if r["name"].startswith(name) and r.get("cond", "") == cond]
for t, name, cond, want in (("smd_mmbt2222a", "Stromverstärkung", "150 mA", ("100", "", "300")), ("smd_mmbt2907a", "Stromverstärkung", "150 mA", ("100", "", "300")), ("smd_mmbt2907a", "Stromverstärkung", "500 mA", ("50", "", "")),
                            ("smd_s1a_s1m", "Sperrstrom", "Nennspannung, S1A bis S1J", ("", "", "1")), ("smd_s1a_s1m", "Sperrstrom", "Nennspannung, S1K und S1M", ("", "", "5")), ("smd_s1a_s1m", "Wärmewiderstand Chip–Luft", "S1A bis S1J", ("", "75", "")),
                            ("smd_ss12_14", "Sperrstrom", "Nennspannung, 100 °C", ("", "", "6")), ("smd_bc846_7_8", "Wärmewiderstand Chip–Luft", "", ("", "", "556"))):
    ok(f"Datenblattwert {t} {name} {cond}", val(t, name, cond) == [want], val(t, name, cond))
# Bilder: alle neuen Teile in jeder Ansicht
def fill():
    x = 3
    for i, (t, val) in enumerate((("smd_resistor_0805", "4k7"), ("smd_resistor_1206", "10k"), ("smd_resistor_0805", "0R22"), ("smd_capacitor_0805", "100n"), ("smd_1n4148w", None), ("smd_ll4148", None), ("smd_s1a_s1m", "S1M"), ("smd_ss12_14", "SS14"))):
        put(t, a0 + 1 + 4 * (i % 4), b0 + 4 + 6 * (i // 4), 0, val or L.type_value(t), "1" if i == 1 else None)
    for i, t in enumerate(("smd_bc846_7_8", "smd_mmbfj309_310", "smd_2n7002", "smd_bav99")): put(t, a0 + 2 + 4 * i, b0 + 17, 0, L.type_value(t))
    if m.kind == "pad": ok("Vorschau: jedes SOT-23-Beinchen auf eigenem Pad", not L.find_pad_clashes(m), L.find_pad_clashes(m))
    for i, r in enumerate((2, 4, 6, 1)): put("smd_resistor_1206", a0 + 19 + (r == 4), b0 + 4 + 4 * i + (r == 6), r, "2k2")
    m.commit()
def shot(name, mirror, plain):
    v.sels = []; v.mirror = mirror; v.scene_.plain = v.scene_.printing = plain; v.refresh(); app.processEvents()
    k = 3; W, H = 24 * 20 * k, 20 * 20 * k; im = QImage(W, H, QImage.Format_RGB32); im.fill(Qt.white); p = QPainter(im); p.setRenderHint(QPainter.Antialiasing)
    if mirror: p.translate(W, 0); p.scale(-1, 1)
    v.scene_.render(p, QRectF(0, 0, W, H), QRectF((a0 - 1) * L.G, b0 * L.G, 24 * L.G, 20 * L.G)); p.end(); im.save(f"{OUT}/{name}.png")
    r = [i.text() for i in v.scene_.items() if hasattr(i, "text") and callable(i.text)]; v.mirror = v.scene_.plain = v.scene_.printing = False; return r
a0, b0 = 0, 1; new(W=100, H=70); fill(); a = shot("pad", False, False); shot("pad_tinte", False, True)
ok("Pad-Platine oben: Code gezeichnet", {"472", "1002", "R22", "222"} <= set(a), a); ok("Rückseite ohne Code", "472" not in shot("pad_rueck", True, False))
new("dot"); fill(); ok("Lochraster Bestückungsseite ohne Code", "472" not in shot("loch_oben", False, False)); ok("Lötseite mit Code", {"472", "1002", "222"} <= set(shot("loch_loet", True, False))); shot("loch_loet_tinte", True, True)
L.set_lang("en"); ok("Englisch", L.T("Aufdruck auf dem Bauteil: {c}", c="472") == "Marking on the part: 472" and "Source" in L.specs_of("smd_mmbt3904")[0])
ok("Keine Ausnahmen", not errs, errs); print("fertig", flush=True); os._exit(0)
