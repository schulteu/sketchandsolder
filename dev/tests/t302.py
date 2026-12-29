"""Keine mitgelieferten Datenblätter und Links mehr: Bibliothek, Knöpfe, ältere library/ und Projekte, eigene PDFs samt Sicherung.
Aufruf: python3 t302.py <Testkopie> new [Ausgabeordner]"""
import sys, os, re, json, shutil, zipfile, faulthandler
faulthandler.dump_traceback_later(90, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt302"); shutil.rmtree("/tmp/cfgt302", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from pathlib import Path
from PySide6.QtWidgets import QApplication, QPushButton, QMessageBox
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t302"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n, flush=True)
shutil.rmtree(L.DS_DIR, ignore_errors=True)                    # frische Installation: der Ordner fehlt
app = QApplication([]); w = L.MainWindow(); w.resize(1400, 1000); w.show(); m, v = w.model, w.view; m.reset(60, 40, 156, 105)
def pump(n=8):
    for _ in range(n): app.processEvents()
def put(tid, x, y):
    e = next(e for e in L.LIB if e[2] == tid); c = v.make_comp(e, x, y, 0, value=L.type_value(tid)); m.next_id += 1; m.components.append(c); m.commit(); v.refresh(); return c
def button(c): v.sels = [("c", c["id"])]; w.update_props(); pump(); return any(b.text() == L.T("Datenblatt öffnen") for b in w.param_w.findChildren(QPushButton))
own = (L.OWN_TYPES_FILE, L.USER_DS_FILE)
raw = {f.name: f.read_text(encoding="utf-8") for f in L.LIB_DIR.glob("*.json") if f.name not in own}
ok("Bibliothek ohne Verweise und Adressliste", not any('"datasheet"' in t for t in raw.values()) and L.DS_LINKS_FILE not in raw)
ok("Kein Bauteil bietet ein Datenblatt an, Start ohne Ordner", not L.LIB_DS and not any(L.datasheets_of(t) for t in L.DEFS) and not L.DS_DIR.exists() and not L.LIB_ERRORS)
menus = [a.text() for mn in w.menuBar().actions() for a in mn.menu().actions()]; ok("Menüpunkt Linkprüfung weg, Datenblattordner da", not any("Links" in t for t in menus) and "Datenblattordner öffnen" in menus)
sec = next(s for part in L.MANUAL for s in part[2] if s[0] == "own"); ok("Handbuch DE und EN", "liefert keine Datenblätter" in sec[3] and "does not come with datasheets" in sec[4])
trafo = put("gerth_304", 16, 8); ok("Trafo: kein Knopf", not button(trafo))
# library/ und PDFs einer älteren Version neben dem neuen Programm
f = L.LIB_DIR / "transformers_gerth.json"; data = json.loads(raw[f.name])
for p in data: p["datasheet"] = ["datasheets/transformers/Gerth_Serie_304.pdf", "https://www.pjrc.com/store/teensy40.html"]
f.write_text(json.dumps(data), encoding="utf-8"); (L.LIB_DIR / L.DS_LINKS_FILE).write_text('{"links": {"Gerth_Serie_304.pdf": "https://example.com/x.pdf"}}', encoding="utf-8")
L.init_library(); ok("Ältere library/: kein Knopf ins Leere, keine Fehlermeldung", not button(trafo) and not L.LIB_ERRORS and not L.load_user_ds()["assigned"])
old = L.DS_DIR / "transformers" / "Gerth_Serie_304.pdf"; old.parent.mkdir(parents=True); old.write_bytes(b"%PDF alt"); L.init_library()
ok("Altes PDF noch da: Knopf nur für die Datei", button(trafo) and L.datasheets_of("gerth_304") == ["datasheets/transformers/Gerth_Serie_304.pdf"])
ok("Altes PDF zählt nicht als eigenes", L.own_datasheet_files() == [])
f.write_text(raw[f.name], encoding="utf-8"); (L.LIB_DIR / L.DS_LINKS_FILE).unlink(); L.init_library(); ok("Neue library/: Knopf weg, auch wenn das PDF noch liegt", not button(trafo))
# eigene Datenblätter
src = Path(OUT) / "mein Trafo.pdf"; src.write_bytes(b"%PDF eigen"); ref = L.copy_datasheet(src, L.category_of("gerth_304")); L.add_datasheet("gerth_304", ref); L.init_library()
ok("Eigenes PDF zugeordnet: Knopf und Symbol", button(trafo) and L.datasheet_url(ref)[1] and any(L.LIB[i][2] == "gerth_304" for i in L.LIB_DS)); w.grab().save(OUT + "/eigenes_pdf.png")
L.add_datasheet("gerth_305", "datasheets/transformers/Gerth_Serie_304.pdf"); L.init_library()
ok("Zugeordnetes altes PDF kommt in die Sicherung", {p.name for p in L.own_datasheet_files()} == {src.name, old.name})
z = Path(OUT) / "sicherung.zip"; r = L.export_user_data(z); ok("Sicherung mit beiden PDFs", r == (0, 2, 2) and sum(n.endswith(".pdf") for n in zipfile.ZipFile(z).namelist()) == 2)
shutil.rmtree(L.DS_DIR); (L.LIB_DIR / L.USER_DS_FILE).unlink(); L.init_library(); r = L.import_user_data(z); L.init_library()
ok("Eingelesen: Ordner, PDFs und Zuordnungen wieder da", r["pdf_new"] == 2 and r["ds_new"] == 2 and button(trafo) and L.datasheets_of("gerth_305"))
(L.DS_DIR / "transformers" / src.name).unlink(); L.ds_index_reset(); ok("Eigenes PDF gelöscht: Knopf bleibt", button(trafo))
seen = []; QMessageBox.exec = lambda b: seen.append((b.text(), b.informativeText(), [x.text() for x in b.buttons()])) or 0
QMessageBox.clickedButton = lambda b: None
w.open_datasheets(L.datasheets_of("gerth_304"), "gerth_304", "Trafo"); ok("Hinweis mit Websuche und neuem PDF", len(seen) == 1 and "nicht auf diesem Rechner" in seen[0][0] and src.name in seen[0][1] and len(seen[0][2]) == 3)
os._exit(0)
