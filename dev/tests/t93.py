"""Projektdaten sofort speichern (ohne Platinenänderungen mitzuschreiben) und Datei > Beispiel öffnen (Kopie).
Aufruf: python3 t93.py <Testkopie> new [Ausgabeordner]"""
import sys, os, json, shutil, faulthandler
from pathlib import Path
faulthandler.dump_traceback_later(50, exit=True)
os.environ["QT_QPA_PLATFORM"] = "offscreen"; sys.path.insert(0, sys.argv[1])
os.environ["XDG_CONFIG_HOME"] = "/tmp/cfg93"; shutil.rmtree("/tmp/cfg93", ignore_errors=True)
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QDialog, QLabel, QMessageBox
OUT = Path(sys.argv[3] if len(sys.argv) > 3 else "/tmp/t93"); shutil.rmtree(OUT, ignore_errors=True); OUT.mkdir(parents=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n)
app = QApplication([]); w = L.MainWindow(); w.resize(1300, 850); w.show()
ex = L.EXAMPLES_DIR / "power_supply_5v.lrp"; orig = ex.read_bytes()
n_ex = len(list(L.EXAMPLES_DIR.rglob("*.lrp")))       # im Ordner dürfen beliebig viele eigene Beispiele liegen
(L.EXAMPLES_DIR / "Sub & Co").mkdir(); (L.EXAMPLES_DIR / "Sub & Co" / "kaputt.lrp").write_text("{")
w.fill_example_menu(); acts = w.example_menu.actions()
ok("Menue: alle Beispiele und eins mehr, Unterordner, & maskiert", len(acts) == n_ex + 1 and any("Sub && Co/kaputt.lrp" in a.text() for a in acts) and any("power_supply_5v.lrp" in a.text() and "7805" in a.toolTip() for a in acts))
warn = []; L.QMessageBox.warning = staticmethod(lambda *a, **k: warn.append(a[-1]))
last = L.QSettings(*L.SETTINGS).value("last_project", "")
[a for a in acts if "power" in a.text()][0].trigger()
ok("Kopie: kein Pfad, Inhalt da, nicht in Zuletzt geoeffnet", w.path is None and len(w.model.components) == 13 and w.model.meta["description"] and not w.recent_list() and L.QSettings(*L.SETTINGS).value("last_project", "") == last)
[a for a in acts if "kaputt" in a.text()][0].trigger()
ok("defektes Beispiel: Meldung, Stand bleibt", len(warn) == 1 and len(w.model.components) == 13)
seen = {}
def exec_ok(self):
    seen["hint"] = "\n".join(x.text() for x in self.findChildren(QLabel)); self.desc.setPlainText("Zusatz äöü"); self.author.setText("Uwe"); self.grab().save(str(OUT / "dialog.png")); return 1
L.ProjectDialog.exec = exec_ok
w.edit_project_data(); ok("Kopie: Hinweis noch nicht gespeichert, Original unveraendert", "noch nicht gespeichert" in seen["hint"] and ex.read_bytes() == orig and "ersten Speichern" in w.statusBar().currentMessage())
args = []
L.QFileDialog.getSaveFileName = staticmethod(lambda *a, **k: (args.append(a[2]), (str(OUT / "Mein.lrp"), ""))[1])
w.save_file(); f = OUT / "Mein" / "Mein.lrp"; j = OUT / "Mein" / "Mein_projekt.json"
ok("Speichern fragt nach Ort (Vorschlag), schreibt beide Dateien", args and args[0].endswith("power_supply_5v.lrp") and f.is_file() and json.loads(j.read_text("utf-8"))["description"] == "Zusatz äöü" and ex.read_bytes() == orig)
# Projektdaten sofort, Platine bleibt ungespeichert
n = len(w.model.components); w.model.components.pop(); w.view.commit()
def exec2(self): seen["hint"] = "\n".join(x.text() for x in self.findChildren(QLabel)); self.desc.setPlainText("Zweite Fassung"); self.grab().save(str(OUT / "dialog2.png")); return 1
L.ProjectDialog.exec = exec2; w.edit_project_data(); d = json.loads(f.read_text("utf-8")); jd = json.loads(j.read_text("utf-8"))
ok("Projektdaten sofort in .lrp und JSON", d["meta"]["description"] == jd["description"] == "Zweite Fassung" and str(j) in seen["hint"] and "gespeichert" in w.statusBar().currentMessage())
ok("Platinenaenderung nicht mitgeschrieben, weiter offen", len(d["components"]) == jd["components"] == n and w.model.board_state() != w._saved_state)
L.ProjectDialog.exec = lambda self: 0; b4 = f.read_bytes(); w.edit_project_data(); ok("Abbrechen aendert nichts", f.read_bytes() == b4)
# alte Datei ohne meta
old = OUT / "alt.lrp"; old.write_text(json.dumps({"version": 1, "cols": 20, "rows": 10, "components": [], "wires": []}))
w.load_project(str(old)); L.ProjectDialog.exec = exec2; w.edit_project_data(); r = json.loads(old.read_text()); ok("alte Datei: Version bleibt, laedt wieder", r["version"] == 1 and r["meta"]["description"] == "Zweite Fassung" and w.load_project(str(old)))
# Datei schreibgeschuetzt/defekt -> Meldung
old.write_text("kaputt"); warn.clear(); w.edit_project_data(); ok("Schreibfehler wird gemeldet", len(warn) == 1 and old.read_text() == "kaputt")
shutil.rmtree(L.EXAMPLES_DIR); w.fill_example_menu(); a = w.example_menu.actions(); ok("ohne Ordner: Hinweis", len(a) == 1 and not a[0].isEnabled())
w.switch_language("en"); w2 = app._main_window; ok("Englisch", w2.example_menu.title() == "Open example")
L.QSettings(*L.SETTINGS).setValue("lang", "de"); sys.stdout.flush(); os._exit(0)
