"""Schaltplan drucken in allen Rechnern mit Schaltbild (Bezeichner wie auf der Platine) und Übergabe der Verstärkerstufe an den Tiefpass-Rechner. Aufruf: python3 t344.py <Testkopie> new [Bildordner]"""
import sys, os, re, shutil, faulthandler
faulthandler.dump_traceback_later(170, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt344"); shutil.rmtree("/tmp/cfgt344", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
import pymupdf
from PySide6.QtWidgets import QApplication
from PySide6.QtPrintSupport import QPrinter
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a)); OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/cfgt344"
app = QApplication([]); L.init_library(); box = []; L.QMessageBox.information = staticmethod(lambda *a, **k: box.append(a[2]))
w = L.MainWindow(); m = w.model
norm = lambda t: re.sub(r"[^A-Za-z0-9]", "", t)          # der PDF-Text verliert je nach Schrift einzelne Satzzeichen
def page(d, name):
    """Schaltplan des Rechners d als PDF; Rückgabe: (Text aller Seiten ohne Satzzeichen, Text des Schaltbilds, größte Bildbreite, Seiten)."""
    f = f"{OUT}/{name}.pdf"; p = QPrinter(QPrinter.HighResolution); p.setOutputFormat(QPrinter.PdfFormat); p.setOutputFileName(f)
    if d.sketch.print_size()[0] > 950: p.setPageOrientation(L.QPageLayout.Landscape)
    L.paint_schematic(p, d); del p
    doc = pymupdf.open(f); t = "".join(x.get_text() for x in doc)
    if len(sys.argv) > 3: doc[0].get_pixmap(dpi=100).save(f"{OUT}/{name}.png")
    pic = norm(doc[0].get_text()).split("BauteileImSchalt" if L.LANG == "de" else "PartsInthe")[0]     # das Schaltbild kommt vor der Liste
    out = [r for pg in doc for b in pg.get_text("blocks") for r in [pymupdf.Rect(b[:4])] if not (pg.rect + (-1, -1, 1, 1)).contains(r)]
    return norm(t), pic, max([i["width"] for i in doc[0].get_image_info()] or [0]), len(doc), out
NAMES = {"Lowpass": "open_lowpass", "Diplex": "open_diplexer", "DTC": "open_dtc", "Bandfilter": "open_bandfilter", "Zverev": "open_zverev", "Match": "open_match", "LM317": "open_lm317", "Crystal": "open_crystal", "Osc": "open_osc", "Amp": "open_amp"}
withpic = {n[:-6] for n in dir(L) if n.endswith("Dialog") and hasattr(getattr(L, n), "circuit_parts")}
ok("Dreizehn Rechner drucken (Sperre siehe t350, Mischer t352, Dämpfungsglieder t411)", withpic == {*NAMES, "Choke", "Mixer", "Att"}, withpic)
def fresh(): m.reset(150, 100, 390, 260); m.commit()
dlgs = {}
for n in NAMES:
    fresh(); d = dlgs[n] = getattr(L, n + "Dialog")(w); fp = d.circuit_parts(); names = [x[0] for x in fp.parts]
    t = page(d, n + "0"); ok(f"{n}: ohne Platine, Hinweis statt Bezeichner", "liegtnochnicht" in t[0] and not L.board_refs(d, fp))
    d.place_all(); comps = L.board_refs(d, d.circuit_parts()); ok(f"{n}: {len(names)} Teile zugeordnet", comps and all(comps) and [c["value"] for c in comps] == [x[2] for x in fp.parts])
    t = page(d, n); refs = {}
    for nm, c in zip(names, comps): refs.setdefault(nm, []).append(c["ref"])
    if n == "Diplex": refs["L2/C2"] = [refs.pop("L2")[0] + "/" + L.ref_text(refs.pop("C2"))]     # Parallelkreis mit gemeinsamer Beschriftung
    miss = [nm for nm, r in refs.items() if norm(("" if nm == "T" else nm) + L.ref_text(r)) not in t[1]]
    ok(f"{n}: Bezeichner der Platine im Schaltbild", not miss, (miss, t[1]))
    ok(f"{n}: Schaltbild als Vektorgrafik, nichts außerhalb des Blatts", t[2] < 3000 and not t[4], (t[2], t[4])); ok(f"{n}: Vorgaben und Ergebnis gedruckt", "Vorgaben" in t[0] and "Ergebnis" in t[0])
    ok(f"{n}: Zeichnung am Bildschirm unverändert beschriftet", d.sketch.refs == {} and d.sketch.canvas is None and not d.sketch.grab().isNull())
d = dlgs["Osc"]; fresh(); d.place_all(); fp = d.circuit_parts(); c = L.board_refs(d, fp)
c[1]["ref"] = "C99"; m.commit(); ok("Neu nummeriert: neuer Bezeichner im Ausdruck", "C1C99" in page(d, "ren")[1])
w.undo(); ok("Rückgängig: alter Bezeichner", L.board_refs(d, fp)[1]["ref"] != "C99")
m.components.remove(m.comp(L.board_refs(d, fp)[2]["id"])); ok("Gelöschtes Bauteil gemeldet", L.board_refs(d, fp)[2] is None and "gelscht" in page(d, "del")[0])
d.f0.setValue(d.f0.value() * 1.7); ok("Eingabe geändert: keine alten Bezeichner", L.board_refs(d, d.circuit_parts()) is None)
d.f0.setValue(d.f0.value() / 1.7); ok("Eingabe zurück: Zuordnung wieder da", d.circuit_parts().key() != fp.key() or L.board_refs(d, d.circuit_parts()))
d = dlgs["LM317"]; fresh(); d.place_all(); fp = d.circuit_parts(); s = m.dump(); ok("LM317: Toleranz und zwei Widerstände in Reihe", m.components[1].get("tol") == "5" and [x[0] for x in fp.parts].count("R2") == 2 and "R2: beide Widerstände in Reihe." in fp.hints() and not any("parallel" in x for x in fp.hints()), fp.hints())
m.load_file(s); ok("Andere Platine geöffnet: keine Zuordnung", L.board_refs(d, fp) is None)
m.reset(8, 8, 25, 25); d.place_all(); ok("Kein Platz: keine Zuordnung", L.board_refs(d, fp) is None)
ok("Bezeichner kürzen", L.ref_text(["C7"]) == "C7" and L.ref_text(["C7", "C8"]) == "C7+C8" and L.ref_text(["C7", "C8", "C9"]) == "C7…C9" and L.ref_text(["C7", "C9", "TR"]) == "C7+C9+TR")
z = dlgs["Zverev"]; fresh()
for x in z._state_widgets().values():
    if isinstance(x, L.QComboBox) and x.findData(8) >= 0: x.setCurrentIndex(x.findData(8))
z.place_all(); t = page(z, "zv8"); ok("Acht Kreise: Querformat, mehrere Seiten, Werte im Bild", z.circuit_parts() and t[3] >= 2 and "L8L8" in t[1] and not t[4], (t[3], z.sketch.n))
# Verstärkerstufe an den Tiefpass
a = dlgs["Amp"]; a.rl.setValue(50); a.f0.setValue(7.1e6); a.send_lowpass(); lp = w._lowpass
ok("Tiefpass: Frequenz und Last übernommen", abs(lp.fc / 8.52e6 - 1) < 1e-3 and lp.r_val.value() == 50 and lp.passtype.currentData() == "lp", (lp.fc, lp.r_val.value()))
want = [L.fmt_num(L.lp_atten("chebyshev", 5, .1, k * 7.1e6, lp.fc), 1) for k in (2, 3)]; ok("Tiefpass: Oberwellen genannt, Fehlanpassung gemeldet", all(x + " dB" in lp.result.text() for x in want) and "c0392b" in lp.result.text(), (want, lp.result.text()))
a.f0.setValue(455e3); a.send_lowpass(); ok("Tiefpass: kHz", lp.f_unit.currentData() == 1e3 and abs(lp.fc / 546e3 - 1) < 1e-3, lp.fc)
lp.reset_btn.click(); ok("Tiefpass: Zurücksetzen löst die Verbindung", lp._stage is None and "Verstärkerstufe" not in lp.result.text())
a.rl.setValue(1e6); ok("Tiefpass: Last über 10 kΩ gesperrt", not a.to_lowpass.isEnabled()); a.rl.setValue(50)
# nichts zu drucken, Druckvorschau, Englisch
c = dlgs["Crystal"]; c.cs.setValue(c.cs.maximum()); c.cl.setValue(c.cl.minimum()); box.clear(); L.print_schematic(c); ok("Ohne Lösung: Hinweis statt Vorschau", c.circuit_parts() is not None or len(box) == 1, box)
seen = []; L.QPrintPreviewDialog.exec = lambda self: (self.show(), app.processEvents(), seen.append(self.windowTitle()), 0)[-1]
a.print_btn.click(); ok("Druckvorschau öffnet", seen == ["Schaltplan drucken"], seen)
L.LANG = "en"; fresh(); e = L.LowpassDialog(w); e.place_all(); t = page(e, "en"); ok("Englisch", all(norm(x) in t[0] for x in ("Schematic", "In the schematic", "On the board", "Inputs", "Result", "Page 1 of 1")) and "Bauteil" not in t[0], t[0]); L.LANG = "de"
ok("Keine Ausnahme", not errs, errs)
