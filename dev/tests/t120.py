"""„Beschriftungen anordnen“ nur für markierte Bauteile. Aufruf: python3 t120.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, copy, faulthandler
faulthandler.dump_traceback_later(60, exit=True)
os.environ["QT_QPA_PLATFORM"] = "offscreen"; sys.path.insert(0, sys.argv[1])
os.environ["XDG_CONFIG_HOME"] = "/tmp/cfgt120"; shutil.rmtree("/tmp/cfgt120", ignore_errors=True)
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t120"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n)
app = QApplication([]); w = L.MainWindow(); w.resize(1300, 850); w.show(); m = w.model; v = w.view; G = L.G
idx = lambda t: next(i for i, e in enumerate(L.LIB) if e[2] == t); msg = []; v.message.connect(msg.append)
def put(t, x, y, val="", rot=0):
    c = v.make_comp(L.LIB[idx(t)], x, y, rot, value=val or L.type_value(t)); m.next_id += 1; m.components.append(c); return c["id"]
lbl = lambda ids: [(m.comp(i).get("lbl"), m.comp(i).get("lbl_auto")) for i in ids]
rect = lambda i: v.name_layout(m.comp(i))[3]
free = lambda ids: not any(rect(a).intersects(rect(b)) for a in ids for b in (c["id"] for c in m.components) if a != b)
m.reset(L.holes_for(100), L.holes_for(70), 100, 70); A = [put("diode_1n4148_liegend", 4, y) for y in range(4, 16, 2)]; B = [put("diode_1n4148_liegend", 22, y) for y in range(4, 16, 2)]; m.commit(); v.fit(); w.grab().save(f"{OUT}/vorher.png")
v.sels = [("c", i) for i in A]; w.act_arrange.trigger(); ok("Nur Auswahl geaendert", any(x[0] for x in lbl(A)) and not any(x[0] for x in lbl(B)) and free(A)); ok("Meldung nennt Auswahl", msg[-1].startswith("Auswahl: ")); ok("Auswahl bleibt", v.sels == [("c", i) for i in A]); w.grab().save(f"{OUT}/auswahl.png")
n = len(m.hist); a0 = lbl(A); v.sels = [("c", i) for i in B]; v.arrange_names(); ok("Automatisch gelegte ausserhalb der Auswahl bleiben", lbl(A) == a0 and any(x[0] for x in lbl(B)) and len(m.hist) == n + 1)
v.undo(); ok("Rueckgaengig", lbl(A) == a0 and not any(x[0] for x in lbl(B)))
v.sels = [("c", A[0])]; v.arrange_names(); ok("Ein markiertes Bauteil: ganze Platine", any(x[0] for x in lbl(B)) and not msg[-1].startswith("Auswahl"))
v.undo(); v.sels = []; v.arrange_names(); ok("Ohne Auswahl: ganze Platine", any(x[0] for x in lbl(B)))
# Markierter weicht nicht markiertem aus, auch wenn der auf ihm liegt
m.reset(L.holes_for(100), L.holes_for(70), 100, 70); a, b, c = put("cap", 10, 8, "100 nF", 2), put("cap", 12, 8, "ein langer Wert", 2), put("cap", 25, 8, "1 nF", 2); m.commit(); v.sels = [("c", a), ("c", c)]; v.arrange_names(); ok("Nicht markierte sind Hindernis", m.comp(a).get("lbl") and not m.comp(b).get("lbl") and free([a]))
# selbst gesetzte Markierung (kein Platz) schraenkt den naechsten Lauf nicht ein
m.reset(4, 3, 12, 9); v.sels = []; put("cap", 0, 0, "ein sehr langer Wert"); put("cap", 0, 1, "noch ein langer Wert"); m.commit(); v.arrange_names(); ok("Kein Platz markiert, naechster Lauf gilt fuer alle", len(v.sels) == 2 and v.arrange_scope() is None)
v.sels = v.sels[::-1]; ok("Eigene Auswahl zaehlt wieder", v.arrange_scope() is not None)
acts = {x.text().split("\t")[0]: x for x in v.context_menu().actions()}; ok("Kontextmenue", acts["Beschriftungen anordnen"].isEnabled()); acts["Beschriftungen anordnen"].trigger()
ok("Englisch", all(k in L.EN for k in ("Auswahl: {t}", "Strg+B")) and any("nur für diese" in k for k in L.EN))
sys.stdout.flush(); os._exit(0)
