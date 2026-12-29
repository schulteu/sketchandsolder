"""Kategorie HF-Stecker/Buchsen (früher HF-Adapter): Anzeige, Suche, alte Namen. Aufruf: python3 t206.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, copy, json, faulthandler
faulthandler.dump_traceback_later(90, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt206"); shutil.rmtree("/tmp/cfgt206", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t206"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n, flush=True)
app = QApplication([]); w = L.MainWindow(); w.resize(1400, 1000); w.show(); m, v = w.model, w.view
tops = lambda: [w.lib.topLevelItem(i).text(0) for i in range(w.lib.topLevelItemCount())]
rf = [e for e in L.LIB if L.category_of(e[2]) == "RF connectors"]
L.set_lang("de"); w.fill_lib(); t = tops()
ok(f"Deutsch: HF-Stecker/Buchsen ({len(rf)})", rf and t.count(f"HF-Stecker/Buchsen ({len(rf)})") == 1); ok("Alter Name weg", not any("HF-Adapter" in x for x in t))
for n in ("HF-Adapter", "hf-adapter", "HF-Stecker", "HF-Buchsen", "HF-Stecker/Buchsen", "RF connectors", "rf_connectors"): ok(f"Erkannt: {n}", L.cat_key(n) == "RF connectors")
ok("Datenblattordner unverändert", L.cat_folder("RF connectors") == "rf_connectors")
for q in ("HF-Stecker", "HF-Buchsen", "HF-Adapter", "BNC"):
    w.lib_filter.setText(q); app.processEvents(); w.fill_lib(); ok(f"Suche {q}", any(x.startswith("HF-Stecker/Buchsen (") for x in tops()))
w.lib_filter.setText(""); w.fill_lib()
for i in range(w.lib.topLevelItemCount()):
    if w.lib.topLevelItem(i).text(0).startswith("HF-"): w.lib.topLevelItem(i).setExpanded(True); w.lib.scrollToItem(w.lib.topLevelItem(i), w.lib.ScrollHint.PositionAtTop)
app.processEvents(); w.lib.grab().save(OUT + "/liste.png")
c = v.make_comp(rf[0], 6, 6, 0); m.next_id += 1; m.components.append(c); m.commit(); d = m.dump().replace('"RF connectors"', '"HF-Adapter"'); f = OUT + "/alt.lrp"; open(f, "w", encoding="utf-8").write(d)
ok("Alte .lrp mit HF-Adapter öffnet", '"HF-Adapter"' in d and w.load_project(f, quiet=True) is not False and len(m.components) == 1 and L.category_of(m.components[0]["type"]) == "RF connectors")
L.set_lang("en"); w.fill_lib(); ok("Englisch: RF connectors", f"RF connectors ({len(rf)})" in tops()); os._exit(0)
