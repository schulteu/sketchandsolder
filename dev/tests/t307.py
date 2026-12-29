"""TTL-ICs (Kategorie, 23 Typen, Belegung, Kennwerte). Aufruf: python3 t307.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, json, faulthandler
faulthandler.dump_traceback_later(120, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt307"); shutil.rmtree("/tmp/cfgt307", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QLabel
from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QImage, QPainter
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t307"; os.makedirs(OUT, exist_ok=True)
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, "" if c else x, flush=True)
app = QApplication([]); w = L.MainWindow(); w.resize(1500, 1000); w.show(); app.processEvents(); m, v = w.model, w.view
CAT = "TTL ICs"; es = [e for e in L.LIB if L.category_of(e[2]) == CAT]; ids = [e[2] for e in es]
NUM = {14: "7400 7402 7404 7408 7410 7414 7420 7432 7474 7486 7490 7493 74164", 16: "7447 74123 74138 74151 74157 74161 74193 74595", 20: "74244 74245"}
WANT = {f"ttl_{t}_dip{n}" for n, ts in NUM.items() for t in ts.split()}
ok("23 Typen, IDs", {L.DEFS[t]["id"] for t in ids} == WANT and len(ids) == 23 and not L.LIB_ERRORS, L.LIB_ERRORS)
ok("Kategorie", L.cat_label(CAT) == "TTL-ICs" and all(L.cat_key(x) == CAT for x in ("TTL-ICs", "ttl_ics", "TTL")))
ok("Wert = Typ", all(L.type_value(t) == ("74HC595" if "74595" in t else "74LS" + L.DEFS[t]["id"].split("_")[1][2:]) for t in ids))
def hits(q): return {L.DEFS[e[2]]["id"].split("_")[1] for i, e in enumerate(L.LIB) if e[2] in ids and L.search_match(L.search_terms(q), L.search_index(i))}
for q, x in (("7400", "7400"), ("74ls00", "7400"), ("74hct245", "74245"), ("74hc595", "74595"), ("schieberegister", "74164"), ("nand", "7420"), ("counter", "7493"), ("7-segment", "7447"), ("74ls74a", "7474")): ok(f"Suche {q}", x in hits(q), hits(q))
ok("Suche Logik", len(hits("logik")) == 23)
FIX = {"7490": (5, 10), "7493": (5, 10)}                                 # VCC, GND abweichend von den Eckpins
for t in ids:
    no = L.DEFS[t]["id"].split("_")[1]; rows = L.pinout_of(t)[1]; n = len(rows); vcc, gnd = FIX.get(no, (n, n // 2)); names = [r[1] for r in rows]
    ok(f"{no}: Belegung vollständig", [r[0] for r in rows] == [str(i + 1) for i in range(n)] and names[vcc - 1] == "VCC" and names[gnd - 1] == "GND" and all(r[2] for r in rows)
       and names.count("VCC") == names.count("GND") == 1 and len({x for x in names if x != "NC"}) == n - names.count("NC"), names)
    sp = L.specs_of(t)[1]; ok(f"{no}: Kennwerte min ≤ typ ≤ max", len(sp) >= 9 and all(any(r[1:4]) and r[4] for r in sp) and all(a <= b for r in sp for z in [[float(x.replace(",", ".")) for x in r[1:4] if x]] for a, b in zip(z, z[1:])), sp)
ok("Keine Datenblätter", not any("datasheet" in L.DEFS[t] for t in ids))
def put(tid, x, y):
    c = v.make_comp(next(e for e in L.LIB if e[2] == tid), x, y, 0, value=L.type_value(tid)); m.next_id += 1; m.components.append(c); m.commit(); v.refresh(); return c
m.reset(62, 38, 160, 100); v.refresh(); cs = [put(t, 2 + 12 * (i % 5), 2 + 7 * (i // 5)) for i, t in enumerate(ids)]
gen = lambda n: list(L.geometry({"type": "ic_dip_schmal", "p": {"n": n}})[0])
ok("Pins wie IC DIP schmal", all(list(L.geometry(c)[0]) == gen(len(L.pinout_of(c["type"])[1])) for c in cs))
def lab(win, name): return next((x for x in win.findChildren(QLabel, name) if x.isVisibleTo(win)), None)
for no in ("7400", "74123", "7447", "74245"):
    c = next(c for c in cs if f"_{no}_" in L.DEFS[c["type"]]["id"]); v.sels = [("c", c["id"])]; w.update_props(); app.processEvents(); app.processEvents(); p, s = lab(w, "pinout_table"), lab(w, "specs_table")
    ok(f"{no}: Eigenschaften", s and (p is not None) == (len(L.geometry(c)[0]) <= 16) and all(x.width() >= x.minimumSizeHint().width() and x.height() >= x.heightForWidth(x.width()) for x in (p, s) if x) and w.info.height() >= w.info.heightForWidth(w.info.width()))
    w.grab().save(f"{OUT}/{no}.png")
    if no == "74123": s.window().grab(); w.param_w.grab().save(f"{OUT}/props_{no}.png")
f = OUT + "/t.lrp"; open(f, "w", encoding="utf-8").write(m.dump()); n = [c["value"] for c in m.components]; ok("Speichern/Laden", w.load_project(f, quiet=True) is not False and [c["value"] for c in w.model.components] == n)
v = w.view; v.sels = []
for name, mirror, plain in (("oben", False, False), ("loet", True, False), ("tinte", False, True)):
    v.mirror = mirror; v.scene_.plain = plain; v.refresh(); app.processEvents(); im = QImage(1830, 1050, QImage.Format_RGB32); im.fill(Qt.white); q = QPainter(im); q.setRenderHint(QPainter.Antialiasing)
    v.scene_.render(q, QRectF(im.rect()), QRectF(0, 0, 61 * L.G, 35 * L.G)); q.end(); im.save(f"{OUT}/{name}.png")
L.set_lang("en"); w2 = L.MainWindow(w.model); w2.resize(1500, 1000); w2.show(); w2.view.sels = [("c", w.model.components[0]["id"])]; w2.update_props(); app.processEvents(); s = lab(w2, "specs_table")
ok("Englisch", s and "Supply voltage" in s.text() and ">4.75<" in s.text() and L.cat_label(CAT) == CAT and "Gate 1, input A" in lab(w2, "pinout_table").text()); w2.grab().save(OUT + "/en.png"); os._exit(0)
