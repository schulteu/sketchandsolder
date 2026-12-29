"""Kennwerte von Baureihen: nur die Zeilen des als Wert eingetragenen Typs. Aufruf: python3 t205.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, faulthandler
faulthandler.dump_traceback_later(90, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt205"); shutil.rmtree("/tmp/cfgt205", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QLabel
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t205"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n, flush=True)
app = QApplication([]); w = L.MainWindow(); w.resize(1400, 1000); w.show(); m, v = w.model, w.view
def pump(n=20):
    for _ in range(n): app.processEvents()
for text, want in {"4 V, 1N5818/19": ["1N5818", "1N5819"], "BC546/7/8 (NPN)": ["BC546", "BC547", "BC548"], "2N2369/2369A": ["2N2369", "2N2369A"], "LM386N-1, -3": ["LM386N-1", "LM386N-3"], "10 mA, 6 V, 100 Ω": [], "J309/J310": ["J309", "J310"], "150 mA, 25 °C": []}.items(): ok(f"Typen aus {text!r}", L.types_in(text) == want)
def rows(name, val):
    t = next(e[2] for e in L.LIB if L.DEFS.get(e[2], {}).get("specs") and L.DEFS[e[2]]["name"].startswith(name)); note, r = L.specs_of(t, val); return note, [x[0] for x in r]
for name, val, inside, out in (("1N5817", "1N5819", ["1N5819", "1N5818/19"], ["1N5817", "1N5818)"]), ("BC546", "BC547B", ["(BC547)", "Gruppe B"], ["(BC546)", "(BC548)", "Gruppe A", "Gruppe C"]), ("BC546", "bc 547 b", ["Gruppe B"], ["Gruppe A"]),
                               ("BC546", "BC547", ["Gruppe A", "Gruppe C"], ["(BC548)"]), ("BD135", "BD139-10", ["BD139", "-10"], ["BD135", "BD137", "-16", "-6"]), ("2N2369", "2N2369A", ["2N2369A"], ["2N2369)"]), ("2N2369", "2N2369", ["2N2369)"], ["2N2369A"]),
                               ("BF961", "BF961A", ["BF961A"], ["BF961B"]), ("2SC2078", "2SC2078-D", ["Gruppe D"], ["Gruppe B", "Gruppe E"]), ("2SD718", "2SD718-O", ["Gruppe O"], ["Gruppe R"]), ("LM386", "LM386N-4", ["N-4, 16 V"], ["N-1", "N-3"]),
                               ("1N4001", "1N4007", ["1N4007"], ["1N4001", "1N4006"]), ("BAT42", "BAT43", ["BAT43"], ["BAT42"]), ("BF245", "BF245B", ["BF245B"], ["BF245A", "BF245C"])):
    note, r = rows(name, val); s = " ".join(r); ok(f"{val}: passende Zeilen", all(x in s for x in inside) and not any(x in s for x in out) and note.startswith("Nur die Zeilen für ")); ok(f"{val}: gemeinsame Zeilen bleiben", any("(" not in x or not L.types_in(x) for x in r))
for e in L.LIB:                                          # Voreinstellung, leer und Fremdtyp: nichts verschwindet
    d = L.DEFS.get(e[2], {}); n = len(d.get("specs") or [])
    if n and not d.get("specs_by_value") and not all((len(L.specs_of(e[2], x)[1]) > n if d.get("specs_by_order") else len(L.specs_of(e[2], x)[1]) == n) for x in (L.type_value(e[2]), "", "XY123")): ok(f"Alle Zeilen bei {e[2]}", False)
ok("Reihe ohne genauen Typ: Hinweis", rows("1N5817", "1N5817/18/19")[0].startswith("Trage den genauen Typ als Wert ein, z. B. 1N5819")); ok("Einzeltyp ohne Hinweis", "Trage" not in rows("1N4148", "1N4148")[0] and "Trage" not in rows("TL071", "TL071")[0])
i, e = next((i, e) for i, e in enumerate(L.LIB) if L.DEFS.get(e[2], {}).get("name", "").startswith("BC546/7/8")); c = v.make_comp(e, 6, 6, 0, value=L.type_value(e[2])); m.next_id += 1; m.components.append(c); m.commit(); v.refresh(); v.sels = [("c", c["id"])]; w.update_props(); pump()
lab = lambda q=w: q.param_w.findChild(QLabel, "specs_table").text()
ok("Reihe: alle Typen in der Tabelle", all(x in lab() for x in ("(BC546)", "(BC547)", "(BC548)")))
w.val_edit.setText("BC547B"); w.apply_props(); pump(); ok("Transistor: Eintippen frischt die Tabelle auf", "(BC547)" in lab() and "(BC548)" not in lab() and "Gruppe A" not in lab() and w.val_edit.text() == "BC547B"); w.grab().save(OUT + "/bc547b.png")
w.do_undo() if hasattr(w, "do_undo") else m.undo(); f = OUT + "/t.lrp"; open(f, "w", encoding="utf-8").write(m.dump()); ok("Speichern/Laden", w.load_project(f, quiet=True) is not False)
L.set_lang("en"); note, r = rows("BC546", "BC547B"); ok("Englisch", note.startswith("Only the rows for BC547 (group B).") and any("group B" in x for x in r) and not any("group A" in x for x in r)); os._exit(0)
