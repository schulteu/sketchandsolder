"""Operationsverstärker (Kategorie, 11 Typen, Belegung, Kennwerte). Aufruf: python3 t143.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, json, faulthandler
faulthandler.dump_traceback_later(90, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt143"); shutil.rmtree("/tmp/cfgt143", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QLabel, QDialog, QPushButton, QScrollArea
from PySide6.QtCore import QRectF, Qt, QTimer
from PySide6.QtGui import QImage, QPainter
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t143"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n, flush=True)
app = QApplication([]); w = L.MainWindow(); w.resize(1400, 850); w.show(); app.processEvents(); m, v = w.model, w.view
CAT = "Operational amplifiers"; es = [e for e in L.LIB if L.category_of(e[2]) == CAT]; ids = [e[2] for e in es]
TYPES = ["µA741", "NE5532", "NE5534", "TL071", "TL072", "TL074", "TL081", "TL082", "TL084", "LM358", "LM324"]
ok("Elf Typen, Wert = Typ", [L.type_value(t) for t in ids] == TYPES and not L.LIB_ERRORS)
ok("Kategorie", L.cat_label(CAT) == "OP-Verstärker" and L.cat_key("Operationsverstärker") == CAT and L.cat_key("op-verstärker") == CAT)
ok("Nicht nach own_datasheets übernommen", not any(t in L.load_user_ds()["assigned"] for t in ids))
def hits(q): return [L.type_value(e[2]) for i, e in enumerate(L.LIB) if e[2] in ids and L.search_match(L.search_terms(q), L.search_index(i))]
for q, want in (("ua741", "µA741"), ("µa741", "µA741"), ("lm741", "µA741"), ("ne5532", "NE5532"), ("tl072", "TL072"), ("lm358", "LM358"), ("tl074", "TL074"), ("tl084", "TL084"), ("lm324", "LM324")): ok(f"Suche {q}", want in hits(q))
for q in ("operationsverstärker", "op-verstärker", "opamp", "operational amplifier"): ok(f"Suche {q}", len(hits(q)) == 11)
def put(tid, x, y):
    c = v.make_comp(next(e for e in L.LIB if e[2] == tid), x, y, 0, value=L.type_value(tid)); m.next_id += 1; m.components.append(c); m.commit(); v.refresh(); return c
def lab(win, name): return win.findChild(QLabel, name)
def fits(t): return w.param_w.mapTo(w, w.param_w.rect().topRight()).x() <= w.width() and t.width() >= t.minimumSizeHint().width() and all(a.widget().width() <= a.viewport().width() for a in w.findChildren(QScrollArea) if a.widget() and a.widget().isAncestorOf(t)) and t.height() >= t.heightForWidth(t.width()) and t.mapTo(w.param_w, t.rect().bottomLeft()).y() <= w.param_w.height()
m.reset(39, 27, 100, 70); v.refresh()
cs = [put(t, 3 + 9 * (i % 4), 3 + 6 * (i // 4)) for i, t in enumerate(ids)]
PO = {"µA741": "OS1 −IN +IN V− OS2 OUT V+ NC", "NE5534": "BAL −IN +IN V− COMP OUT V+ C/B", **dict.fromkeys(("TL071", "TL081"), "NC −IN +IN V− NC OUT V+ NC"), **dict.fromkeys(("NE5532", "TL072", "TL082", "LM358"), "OUT1 −IN1 +IN1 V− +IN2 −IN2 OUT2 V+")}
PO.update(dict.fromkeys(("TL074", "TL084", "LM324"), "OUT1 −IN1 +IN1 V+ +IN2 −IN2 OUT2 OUT3 −IN3 +IN3 V− +IN4 −IN4 OUT4"))
def gen(n): return L.geometry({"type": "ic_dip_schmal", "p": {"n": n}})[0]
for c in cs:
    v.sels = [("c", c["id"])]; w.update_props(); app.processEvents(); app.processEvents()
    p, s = lab(w, "pinout_table"), lab(w, "specs_table"); g = L.geometry(c); rows = L.specs_of(c["type"])[1]
    ok(f"{c['value']}: Pins, Belegung, Kennwerte", " ".join(L.comp_pin_names(c)) == PO[c["value"]] and list(g[0]) == list(gen(len(g[0]))) and [r[1] for r in L.pinout_of(c["type"])[1]] == L.comp_pin_names(c)
       and w.info.height() >= w.info.heightForWidth(w.info.width()) and p and s and fits(p) and fits(s) and "typ." in s.text() and len(rows) >= 11 and all(any(r[1:4]) and r[4] for r in rows))
    ok(f"{c['value']}: Reihenfolge min ≤ typ ≤ max", all(a <= b for r in rows for z in [[abs(float(x.replace(",", ".").replace("−", "-").lstrip("±"))) for x in r[1:4] if x]] for a, b in zip(z, z[1:])))
    w.grab().save(f"{OUT}/{L.DEFS[c['type']]['id'] if 'id' in L.DEFS[c['type']] else c['value']}.png")
    if c["value"] in ("TL072", "NE5534"): s.grab().save(f"{OUT}/kenn_{c['value']}.png")
ok("Dezimalkomma", ">0,7<" in s.text() and ">0.7<" not in s.text())
got = {}
def peek():
    d = app.activeModalWidget() or next(x for x in app.topLevelWidgets() if isinstance(x, QDialog) and x.isVisible()); got["t"] = lab(d, "specs_table"); d.grab().save(OUT + "/dialog.png")
    next(b for b in d.findChildren(QPushButton) if b.text() == L.T("Als Text kopieren")).click(); got["c"] = app.clipboard().text(); got["ok"] = "Offsetspannung" in got["t"].text(); d.reject()
QTimer.singleShot(300, peek); w.show_pinout(ids[1]); ok("Fenster Pinbelegung mit Kennwerten, Kopieren", got["ok"] and "Offsetspannung\t\t0,5\t4\tmV" in got["c"])
v.sels = []; w.update_props(); app.processEvents(); app.processEvents(); ok("Nichts ausgewählt: Text wieder einzeilig", w.info.height() < 40)
c = put("ic_dip_schmal", 30, 23); v.sels = [("c", c["id"])]; w.update_props(); app.processEvents(); ok("Generisches DIP: keine Kennwerttabelle", not [x for x in w.param_w.findChildren(QLabel, "specs_table") if x.isVisible()])
f = OUT + "/t.lrp"; open(f, "w", encoding="utf-8").write(m.dump()); n = len(m.components); ok("Speichern/Laden", w.load_project(f, quiet=True) is not False and [x["value"] for x in w.model.components][:11] == TYPES and len(w.model.components) == n)
v = w.view; v.sels = []
def shot(name, mirror, plain):
    v.mirror = mirror; v.scene_.plain = plain; v.refresh(); app.processEvents(); im = QImage(1300, 620, QImage.Format_RGB32); im.fill(Qt.white); p = QPainter(im); p.setRenderHint(QPainter.Antialiasing)
    v.scene_.render(p, QRectF(im.rect()), QRectF(0, 0, 38 * L.G, 18 * L.G)); p.end(); im.save(f"{OUT}/{name}.png")
shot("oben", False, False); shot("loet", True, False); shot("tinte", False, True)
L.set_lang("en"); w2 = L.MainWindow(w.model); w2.resize(1400, 850); w2.show(); w2.view.sels = [("c", w.model.components[9]["id"])]; w2.update_props(); app.processEvents(); s = lab(w2, "specs_table")
ok("Englisch", s and "Key data" in s.text() and ">0.35<" in s.text() and "per amplifier" in s.text() and L.cat_label(CAT) == CAT); w2.grab().save(OUT + "/en.png"); os._exit(0)
