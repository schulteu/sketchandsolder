"""Diodentypen in der Bibliothek: Einträge, Zeichen, Datenblatt-Links, Gruppen DE/EN, Speichern/Laden, Bild.
Aufruf: python3 t106.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, faulthandler, json
faulthandler.dump_traceback_later(60, exit=True)
os.environ["QT_QPA_PLATFORM"] = "offscreen"; sys.path.insert(0, sys.argv[1])
os.environ["XDG_CONFIG_HOME"] = "/tmp/cfg106"; shutil.rmtree("/tmp/cfg106", ignore_errors=True)
import SketchAndSolder as L
from PySide6.QtCore import QRectF
from PySide6.QtGui import QImage, QPainter
from PySide6.QtWidgets import QApplication
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t106"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n)
app = QApplication([]); w = L.MainWindow(); w.show(); m = w.model; v = w.view
raw = json.load(open(os.path.join(sys.argv[1], "library/diode_types.json"), encoding="utf-8")); ids = [d["id"] for d in raw]
lib = {t[2]: t for t in L.LIB}
ok("19 Eintraege, alle geladen, IDs eindeutig", len(ids) == 19 == len(set(ids)) and all(i in lib for i in ids))
ok("definierte Typen, nicht generisch", not any(L.is_generic(i) for i in ids))
want = lambda i: "zener" if "bzx" in i else "varicap" if "bb112" in i else "schottky" if any(x in i for x in ("bat", "5711", "5817", "5820")) else "diode"
C = lambda i, val="": dict(v.make_comp(lib[i], 5, 5, 0, real=False), value=val)
ok("Schaltzeichen ohne Wert", all(L.diode_kind(C(i)) == want(i) for i in ids))
ok("BZX55 mit Wert 5V1 bleibt Z-Diode", L.diode_kind(C("diode_bzx55_liegend", "5V1")) == "zener")
ok("Kein Eintrag in eigenen Datenblaettern", not any(k in json.dumps(L.load_user_ds()) for k in ("Vishay_1N", "ST_1N5711")))
ok("Deutsche und englische Texte", all(d.get("name_en") and d.get("info_en") and d.get("group_en") for d in raw))
m.reset(L.holes_for(100), L.holes_for(80), 100, 80)
for k, i in enumerate(ids):
    c = v.make_comp(lib[i], 2 + (k // 2 % 4) * 9 + (0 if k % 2 == 0 else 1), 3 + (k // 8) * 9 + (0 if k % 2 == 0 else 4), 0); m.next_id += 1; m.components.append(c)
ok("Alle auf der Platine", all(m.pins_inside(c) for c in m.components)); v.commit()
f = f"{OUT}/t.lrp"; open(f, "w", encoding="utf-8").write(m.dump()); w.load_project(f); ok("Speichern/Laden", [c["type"] for c in w.model.components] == ids)
r = QRectF(-20, -20, w.model.cols * L.G + 40, 26 * L.G); im = QImage(int(r.width() * 1.9), int(r.height() * 1.9), QImage.Format_RGB32); p = QPainter(im); p.setRenderHint(QPainter.Antialiasing); v.scene_.render(p, QRectF(im.rect()), r); p.end(); im.save(f"{OUT}/oben.png")
w.resize(1300, 900); w.search.setText("diode") if hasattr(w, "search") else None; app.processEvents(); w.grab().save(f"{OUT}/fenster.png")
sys.stdout.flush(); os._exit(0)
