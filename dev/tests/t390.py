"""Ringkerne bifilar/trifilar: Bauteilliste, Anschlüsse, 270°, Farben auf beiden Seiten und im Druck, Kennwerte, Speichern, DE/EN, Handbuch. Aufruf: python3 t390.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, math, faulthandler
faulthandler.dump_traceback_later(120, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt390"); shutil.rmtree("/tmp/cfgt390", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QImage, QPainter, QColor
from PySide6.QtWidgets import QApplication
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a)); OUT = sys.argv[3] if len(sys.argv) > 3 else None
app = QApplication([]); w = L.MainWindow(); w.resize(1500, 1000); w.show(); m, v = w.model, w.view; m.reset(44, 30, 114, 79)
IDS = ("ringkern_amidon_multifilar", "ringkern_ferrit_amidon_multifilar"); COL = ("#c8742b", "#3f7fe8", "#e04fb4")
ents = {i: [(k, e) for k, e in enumerate(L.LIB) if e[2] == i] for i in IDS}
ok("Einträge: 8 Eisenpulver, 16 Ferrit, je 2 und 3 Drähte", [len(ents[i]) for i in IDS] == [16, 32] and all(sum(e[3]["strands"] == s for _, e in ents[i]) * 2 == len(ents[i]) for i in IDS for s in (2, 3)))
ok("Untergruppen", [{L.LIB_GROUP[k] for k, _ in ents[i]} for i in IDS] == [{"Ringkerne bifilar/trifilar (Eisenpulver)"}, {"Ringkerne bifilar/trifilar (Ferrit)"}] and not L.LIB_ERRORS, L.LIB_ERRORS)
bad = []
def cross(a, b):
    """Kreuzen sich die Strecken a und b (x1, y1, x2, y2)?"""
    o = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    p, q, r, s = a[:2], a[2:], b[:2], b[2:]
    return o(p, q, r) * o(p, q, s) < 0 and o(r, s, p) * o(r, s, q) < 0
for i in IDS:
    for _, e in ents[i]:
        for mir in (False, True):
            c = v.make_comp(e, 20, 20, 0); c["mir"] = mir; k = e[3]["strands"]; p = L.comp_pins(c); nm = L.comp_pin_names(c); sh = L.comp_shapes(c)
            arcs = [s for s in sh if s[0] == "arc"]; lines = [s for s in sh if s[0] == "line"]; ring = next(s for s in sh if s[0] == "ring")
            span = max(s[5] for s in arcs) - min(s[4] for s in arcs)
            if nm != ["1a", "1e", "2a", "2e", "3a", "3e"][:2 * k] or len(set(p)) != 2 * k or any(q != int(q) for x in p for q in x): bad.append((e[0], "Pins", nm, p))
            if len(arcs) != k or [s[6] for s in arcs] != list(COL[:k]) or not 265 < span < 271: bad.append((e[0], "Bögen", span))
            for a in arcs:                          # Strichmuster endet genau mit dem letzten Bündel, Drähte überdecken sich nicht
                per = math.degrees(sum(a[8]) * a[7] / a[3]); on = math.degrees(a[8][0] * a[7] / a[3]); num = (a[5] - a[4] - on) / per
                if abs(num - round(num)) > 1e-6 or num < 4.99 or on * k > per * .7: bad.append((e[0], "Muster", num, on, per))
            if any(cross(a[1:5], b[1:5]) for n, a in enumerate(lines) for b in lines[n + 1:]): bad.append((e[0], "Anschlussdrähte kreuzen sich"))
            if [(round(s[3], 3), round(s[4], 3)) for s in lines] != [(float(x), float(y)) for x, y in p] or [s[5] for s in lines] != [q for q in COL[:k] for _ in "ae"]: bad.append((e[0], "Drahtfarbe am Pin"))
            if any(math.dist((ring[1], ring[2]), q) < ring[3] - .05 for q in p): bad.append((e[0], "Pin unter dem Kern"))
ok("Alle 48: Pins, 270°, Muster, Farben, keine Kreuzung, auch gespiegelt", not bad, bad[:4])
al = lambda i, name, val: [r[2] for r in L.specs_of(i, val, next(e[3] for _, e in ents[i] if e[0] == name))[1] if r[0].startswith("AL")]
got = (al(IDS[0], "Ringkern T-50 bifilar (2 Drähte)", "T-50-2, 2 × 10 Wdg."), al(IDS[1], "Ferritkern FT37 trifilar (3 Drähte)", "FT37-43, 3 × 8 Wdg.")); ok("Kennwerte", got == ([L.fmt_num(L.amidon_al("T-50", 2))], ["350"]), got)
hit = lambda q: {L.LIB[i][0] for i in range(len(L.LIB)) if L.search_match(L.search_terms(q), L.search_index(i))}
ok("Suche", len(hit("bifilar")) >= 48 and "Ferritkern FT50 trifilar (3 Drähte)" in hit("ft50 trifilar") and hit("balun"))
L.set_lang("en"); t = str([L.DEFS[i].get(q) for i in IDS for q in ("name_en", "info_en", "group_en")]); ok("Englisch", "None" not in t and not any(x in t for x in ("Draht", "Wicklung", "Wdg", "Maße", "ü")), t); L.set_lang("de")
def put(name, x, y, val="", rot=0):
    c = v.make_comp(next(e for e in L.LIB if e[0] == name), x, y, rot, value=val); m.next_id += 1; m.components.append(c); m.commit(); return c
put("Ringkern T-50 bifilar (2 Drähte)", 3, 11, "T-50-2, 2 × 10 Wdg."); put("Ferritkern FT50 trifilar (3 Drähte)", 13, 11, "FT50-43, 3 × 8 Wdg."); put("Ferritkern FT37 bifilar (2 Drähte)", 26, 11, "FT37-43")
put("Ferritkern FT23 trifilar (3 Drähte)", 34, 11, "FT23-43"); big = put("Ferritkern FT114 trifilar (3 Drähte)", 3, 26, "FT114-43"); put("Ringkern T-80 bifilar (2 Drähte)", 18, 26, "T-80-6"); put("Ferritkern FT50 trifilar (3 Drähte)", 33, 17, "FT50-61", 2)
s = m.dump(); m.load_str(s); ok("Speichern und Laden", m.dump() == s and len(m.components) == 7)
def shot(name):
    r = v.scene_.board_rect(); im = QImage(int(r.width() * 1.7), int(r.height() * 1.7), QImage.Format_RGB32); im.fill(Qt.white); p = QPainter(im); p.setRenderHint(QPainter.Antialiasing); v.scene_.render(p, QRectF(im.rect()), r); p.end()
    if OUT: os.makedirs(OUT, exist_ok=True); im.save(f"{OUT}/{name}.png")
    return im, r
big = next(c for c in m.components if c["value"] == "FT114-43")
def tones(im, r):
    """Farben der drei Drähte des großen Kerns im zweiten Bündel, dazu der Kern in der Lücke am Rand (Median über mehrere Punkte, Löcher stören so nicht)."""
    sh = L.comp_shapes(big); arcs = [q for q in sh if q[0] == "arc"]; res = []
    for a in arcs + [None]:
        b = a or arcs[0]; per = math.degrees(sum(b[8]) * b[7] / b[3]); on = math.degrees(b[8][0] * b[7] / b[3]); px = []
        for n in range(1, 6):
            for f in (-.3, -.1, .1, .3):
                an = math.radians(b[4] + n * per + (on / 2 if a else on * 1.6)); rr = b[3] + f * b[7]; q = im.pixelColor(int((b[1] + rr * math.cos(an)) * L.G * 1.7 - r.left() * 1.7), int((b[2] + rr * math.sin(an)) * L.G * 1.7 - r.top() * 1.7)); px.append((q.red(), q.green(), q.blue()))
        res.append(tuple(sorted(x[i] for x in px)[len(px) // 2] for i in range(3)))
    return res
v.sels = []; v.refresh(); views = {"oben": shot("oben")}; v.scene_.plain = True; v.refresh(); views["tinte"] = shot("tinte"); v.scene_.plain = False
v.set_mirror(True); v.refresh(); views["loet"] = shot("loet"); v.set_mirror(False)
for n, (im, r) in views.items():
    q = tones(im, r); d = min(math.dist(a, b) for i, a in enumerate(q) for b in q[i + 1:]); ok(f"Drähte und Kern unterscheidbar: {n}", d > 45, (d, q)); print("     ", n, round(d), q)
def text_of(lang):
    import json, pathlib
    d = json.loads((pathlib.Path(sys.argv[1]) / "languages" / f"manual_{lang}.json").read_text(encoding="utf-8")); return "\n".join(x for q in d["sections"] for t in q["topics"] if t["id"] == "coils" for x in t["text"])
ok("Handbuch", all("3a/3e" in text_of(x) and "trifilar" in text_of(x) for x in ("de", "en"))); w.show_manual("coils")
if OUT:
    for _ in range(20): app.processEvents()
    for x in app.topLevelWidgets():
        if isinstance(x, L.ManualDialog): x.resize(1100, 1500); x.grab().save(OUT + "/handbuch.png")
ok("keine Programmfehler", not errs, errs[:2]); os._exit(0)
