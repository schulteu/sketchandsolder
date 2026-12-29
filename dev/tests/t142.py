"""Tonnenspulen Würth WE-TI 8012B/8012 mit Fastron 07HCP/09P: Bibliothek, Suche, Setzen, Speichern, Ansichten, Druckfarben. Aufruf: python3 t142.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, json, faulthandler
faulthandler.dump_traceback_later(90, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt142"); shutil.rmtree("/tmp/cfgt142", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t142"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n, flush=True)
app = QApplication([]); w = L.MainWindow(); w.resize(1400, 850); w.show(); app.processEvents(); m, v = w.model, w.view
es = [e for e in L.LIB if e[2].startswith("drum_we_ti_")]; ids = [e[2] for e in es]
ok("19 Tonnenspulen in Induktivitäten", len(ids) == 19 and all(L.category_of(t) == "Inductors" for t in ids) and not L.LIB_ERRORS)
ok("Nicht nach own_datasheets übernommen", not any(t in L.load_user_ds()["assigned"] for t in ids))
for q in ("tonnenspule", "würth", "744743331", "drum core", "470 µH", "WE-TI", "fastron", "09P-222", "07HCP"):
    n = sum(L.search_match(L.search_terms(q), L.search_index(i)) for i, e in enumerate(L.LIB) if e[2] in ids); print("    ", q, n); ok(f"Suche {q}", n >= 1)
w.lib_filter.setText("tonnenspule"); app.processEvents(); w.grab().save(OUT + "/liste.png"); w.lib_filter.setText("")
m.reset(24, 14, 65, 40); v.refresh()
fa = [e for e in es if "Fastron" in e[0]]; ok("18 mit Fastron", len(fa) == 18)
ok("Unterschied steht am Bauteil", all("Achtung: Fastron" in L.DEFS[e[2]]["info"] and "Caution" in L.DEFS[e[2]]["info_en"] for e in fa) and "Fastron" not in L.DEFS["drum_we_ti_7447452683"]["info"])
ok("Alle Pinabstände 2 Löcher", all(L.geometry({"type": t, "p": {}})[0] == [(0, 0), (2, 0)] for t in ids))
es = es[:2] + es[5:8]
for i, e in enumerate(es):
    c = v.make_comp(e, 3 + 7 * (i % 3), 4 + 5 * (i // 3), 0, value=L.type_value(e[2])); m.next_id += 1; m.components.append(c)
m.commit(); v.refresh(); v.fit()
p = L.comp_pins(m.components[0]); ok("Pinabstand 2 Löcher", abs(p[1][0] - p[0][0]) == 2 and p[0][1] == p[1][1])
ok("Werte", [c["value"] for c in m.components] == ["100 µH", "220 µH", "10 µH", "100 µH", "220 µH"])
v.sels = [("c", m.components[0]["id"])]; w.update_props(); app.processEvents(); w.grab().save(OUT + "/fenster.png"); v.sels = []; w.update_props()
app.processEvents(); v.grab().save(OUT + "/oben.png")
if len(sys.argv) > 4:                                    # Projekt aus v2026-12-24zm: Bauteile werden weiter gefunden
    ok("Altes Projekt lädt", w.load_project(sys.argv[4], quiet=True) is not False and len(m.components) == 5 and all(c["type"] in ids for c in w.model.components))
    v.sels = [("c", w.model.components[0]["id"])]; w.update_props(); ok("Altes Bauteil zeigt Fastron", "Fastron 07HCP-101" in w.info.text()); app.processEvents(); w.grab().save(OUT + "/alt.png")
def shot(name, mirror=False, plain=False):
    v.mirror = mirror; v.scene_.plain = plain; v.refresh(); app.processEvents()
    from PySide6.QtGui import QImage, QPainter; from PySide6.QtCore import Qt, QRectF
    r = v.scene_.sceneRect(); im = QImage(1000, 620, QImage.Format_RGB32); im.fill(Qt.white); p = QPainter(im); p.setRenderHint(QPainter.Antialiasing)
    v.scene_.render(p, QRectF(im.rect()), QRectF(0, 0, 25 * L.G, 15 * L.G)); p.end(); im.save(f"{OUT}/{name}.png")
shot("loetseite", True); shot("tinte", False, True); shot("tinte_loet", True, True)
pr = w._make_printer(w.print_opts); from PySide6.QtPrintSupport import QPrinter
pr.setOutputFormat(QPrinter.PdfFormat); pr.setOutputFileName(OUT + "/druck.pdf"); w._safe_paint(pr, dict(w.print_opts, plain=True))
ok("Druck-PDF", os.path.getsize(OUT + "/druck.pdf") > 3000)
os._exit(0)
