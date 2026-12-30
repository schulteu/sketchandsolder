"""Kategorien Röhren und Röhrenfassungen getrennt, alte Dateien und eigene Typen. Aufruf: python3 t422.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, json, faulthandler
faulthandler.dump_traceback_later(90, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt422"); shutil.rmtree("/tmp/cfgt422", ignore_errors=True); sys.path.insert(0, sys.argv[1])
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t422"; os.makedirs(OUT, exist_ok=True)
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a))
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
app = QApplication([]); w = L.MainWindow(); w.resize(1500, 1000); w.show(); m = w.model
names = lambda cat: sorted({L.DEFS[e[2]]["name"].split(" (")[0] for e in L.LIB if L.category_of(e[2]) == cat})
ok("Bibliothek ohne Fehler", not L.LIB_ERRORS, L.LIB_ERRORS)
ok("Röhren: nur Röhren", names("Tubes") == ["Röhre " + t for t in ("ECC81", "ECC82", "ECC83", "EL34", "EL84", "PCL82")], names("Tubes"))
SOCK = ["Loktalsockel", "Miniatursockel 7-polig", "Novalsockel", "Octalsockel"]; ok("Röhrenfassungen: nur leere Fassungen", names("Tube sockets") == SOCK, names("Tube sockets"))
ids = [e[2] for e in L.LIB if L.category_of(e[2]) == "Tube sockets"]; ok("Fassungen generisch und ohne Typ als Wert", all(L.is_generic(i) and L.type_value(i) == "" for i in ids))
ok("Namen und Ordner", L.cat_label("Tube sockets") == "Röhrenfassungen" and all(L.cat_key(n) == "Tube sockets" for n in ("Röhrenfassungen", "Röhren-Fassungen", "tube sockets", "tube_sockets")) and L.cat_folder("Tube sockets") == "tube_sockets" and L.cat_key("Röhren") == "Tubes")
tops = lambda win: [win.lib.topLevelItem(i).text(0) for i in range(win.lib.topLevelItemCount())]
t = tops(w); r = [x for x in t if x.startswith("Röhre")]; ok("Beide Kategorien in der Bauteilliste", r == ["Röhren (12)", "Röhrenfassungen (8)"], t)
for i in range(w.lib.topLevelItemCount()):
    it = w.lib.topLevelItem(i)
    if it.text(0).startswith("Röhre"): it.setExpanded(True); [it.child(k).setExpanded(True) for k in range(it.childCount())]; w.lib.scrollToItem(it, w.lib.ScrollHint.PositionAtTop)
app.processEvents(); w.lib.grab().save(OUT + "/liste.png")
for q, cat in (("röhrensockel", "Tube sockets"), ("noval", "Tube sockets"), ("ecc83", "Tubes")):
    ok("Suche " + q, any(L.category_of(e[2]) == cat and L.search_match(L.search_terms(q), L.search_index(i)) for i, e in enumerate(L.LIB)))
# Dateien bis v2026-12-30b: Fassung und Röhre noch gemeinsam unter „Tubes“ oder „Röhren“
base = L.DEFS["novalsockel_b9a"]
for cat in ("Tubes", "Röhren", ""):
    L.register_def(dict(base, id="x_sock", category=cat), hidden=True); L.register_def(dict(base, id="x_tube", name="Röhre ECC85 (Noval)", category=cat), hidden=True); L.register_def(dict(base, id="x_own", name="EF86, Novalsockel (B9A)", own_type="EF86", generic=False, category=cat), hidden=True)
    ok(f"Alte Definition, Kategorie „{cat}“", [L.category_of(i) for i in ("x_sock", "x_tube", "x_own")] == ["Tube sockets", "Tubes", "Tubes"])
nid = L.create_own_type("novalsockel_b9a", {"fahnen": 1}, "Novalsockel (B9A)", "ECC88"); L.init_library()
ok("Eigener Typ aus einer Fassung ist eine Röhre", L.category_of(nid) == "Tubes" and L.type_value(nid) == "ECC88", L.category_of(nid)); L.delete_own_type(nid); L.init_library()
old = {"version": 3, "cols": 30, "rows": 20, "wires": [], "next_id": 2, "components": [{"id": 1, "name": "Novalsockel (B9A)", "prefix": "V", "type": "novalsockel_b9a", "ref": "V1", "value": "ECC85", "x": 8, "y": 8, "rot": 0, "mir": False, "p": {}}]}
m.load_str(json.dumps(old)); c = m.components[0]; ok("Altes Projekt mit Fassung", c["value"] == "ECC85" and len(L.comp_pins(c)) == 9)
L.set_lang("en"); L.init_library(); w2 = L.MainWindow(); ok("Englisch", {"Tubes (12)", "Tube sockets (8)"} <= set(tops(w2)), tops(w2))
ok("keine Fehler", not errs); os._exit(0)
