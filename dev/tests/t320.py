"""Fenster „Platine wählen“: Karten, Größen, Massefläche, Bohrungen, HF-Anschlüsse am Rand, Speichern, Fertigen. Aufruf: python3 t320.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, json, time, zipfile, faulthandler
faulthandler.dump_traceback_later(100, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt320"); shutil.rmtree("/tmp/cfgt320", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QInputDialog, QMessageBox
from PySide6.QtCore import Qt, QTimer
from PySide6.QtTest import QTest
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t320"; os.makedirs(OUT, exist_ok=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a))
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
app = QApplication([]); w = L.MainWindow(); w.resize(1500, 950); w.show(); app.processEvents(); m, v = w.model, w.view
SMA, KANTE, BNC, PLUG = L.RF_EDGE
def dlg(new=False): d = L.BoardDialog(w, new); d.show(); app.processEvents(); return d
def pick(d, kind=None, ground=None, mount=None, left=0, right=0, size=None):
    if kind: d.cards[kind].click()
    if ground is not None: d.ground.setChecked(ground)
    if mount is not None: d.mount.setChecked(mount)
    if size: d.own.setChecked(True); d.sw.setValue(size[0]); d.sh.setValue(size[1])
    for side, t in (("left", left), ("right", right)):
        if t != 0: d.rf[side].setCurrentIndex(d.rf[side].findData(t)); d.on_rf(side)
    app.processEvents()
def drive(new=False, shot=None, **k):
    def go():
        d = w._board_dialog; pick(d, **k)
        if shot: d.grab().save(f"{OUT}/{shot}.png")
        d.accept()
    QTimer.singleShot(100, go); w.new_file() if new else w.board_size(); app.processEvents()
def rf(): return {s: (c["type"], c["x"], c["y"]) for s, c in L.edge_parts(m).items()}
w.edit_project_data = lambda *a, **k: False; w.confirm_discard = lambda *a: True
# Fenster
d = dlg(True); ok("Drei Karten, eine angehakt", list(d.cards) == ["dot", "strip", "pad"] and sum(c.isChecked() for c in d.cards.values()) == 1 and d.kind() == "dot")
QTest.mouseClick(d.cards["strip"], Qt.LeftButton); ok("Klick hakt an, die andere aus", d.kind() == "strip" and not d.cards["dot"].isChecked()); QTest.mouseClick(d.cards["strip"], Qt.LeftButton); ok("Nochmal klicken lässt sie angehakt", d.kind() == "strip"); QTest.keyClick(d.cards["dot"], Qt.Key_Space); ok("Leertaste", d.kind() == "dot")
ok("Massefläche nur bei der Pad-Platine", not d.ground.isEnabled()); pick(d, "pad"); ok("Dort wählbar", d.ground.isEnabled() and d.psize.isVisible() and not d.gsize.isVisible() and not d.sdir.isVisible()); pick(d, ground=True); o = d.options(); ok("Massefläche ohne Bohrungen", (o["pad_ground"], o["pad_gap"], o["mount"], d.gsize.isVisible(), d.psize.isVisible()) == (4, .5, False, True, False) and "135 Inseln" in d.result.text(), (o, d.result.text()))
pick(d, mount=True); ok("Mit Bohrungen", "131 Inseln" in d.result.text() and "vier Bohrungen" in d.result.text(), d.result.text()); pick(d, "strip"); o = d.options(); ok("Haken zählt beim Streifenraster nicht", o["pad_ground"] == 0 and o["kind"] == "strip" and d.sdir.isVisible()); pick(d, "pad", ground=False); ok("Spalt wieder 0,8", d.options()["pad_gap"] == .8)
# Größe
ok("Start mit Standardgröße Europakarte", d.std.isChecked() and d.fmt.isEnabled() and not d.sw.isEnabled() and (d.sw.value(), d.sh.value()) == (160, 100)); i = next(i for i in range(d.fmt.count()) if d.fmt.itemData(i) and d.fmt.itemData(i)[1:3] == (70, 50)); d.fmt.setCurrentIndex(i); d.fmt.activated.emit(i); ok("Format gewählt", (d.sw.value(), d.sh.value()) == (70, 50)); d.swap.click(); ok("Getauscht, bleibt Standard", (d.sw.value(), d.sh.value(), d.std.isChecked(), d.fmt.currentIndex()) == (50, 70, True, i))
d.own.setChecked(True); d.sw.setValue(83); ok("Eigene Größe", d.sw.isEnabled() and not d.fmt.isEnabled() and d.options()["w"] == 83); QInputDialog.getText = staticmethod(lambda *a: ("Testmaß", True)); d.b_save.click(); ok("Eigenes Format gemerkt und gewählt", d.std.isChecked() and "Testmaß" in d.fmt.currentText() and d.b_del.isEnabled(), d.fmt.currentText()); d.b_del.click(); ok("Gelöscht, Maße bleiben", d.own.isChecked() and d.sw.value() == 83 and not L.user_formats()); d.std.setChecked(True); ok("Zurück zur Standardgröße übernimmt sie", d.sw.value() == d.fmt.currentData()[1]); d.reject()
# HF-Anschlüsse auf jeder Platinenart
for kind, ground, can in (("dot", False, {SMA, BNC, PLUG}), ("strip", False, {SMA, BNC, PLUG}), ("pad", False, {BNC, KANTE}), ("pad", True, {BNC, KANTE})):
    for mount in (False, True):
        d = dlg(True); pick(d, kind, ground, mount); got = {t for t in L.RF_EDGE if d.rf["left"].model().item(d.rf["left"].findData(t)).isEnabled()}; hint = d.hint.text(); d.reject()
        ok(f"{kind} Masse={ground} Bohrungen={mount}: wählbar", got == can and bool(hint) == (kind == "pad"), (got, hint))
        for t in can:
            drive(True, kind=kind, ground=ground, mount=mount, left=t, right=t); r = rf(); cs = m.components
            ok(f"   {t}: beide gesetzt, mittig, nach außen", set(r) == {"left", "right"} and len(cs) == 2 and cs[0]["ref"] == "J1" and cs[1]["ref"] == "J2" and all(abs(q[2] - (m.rows - 1) / 2) <= 3 for q in r.values()) and L.comp_bbox(L.edge_parts(m)["left"])[0] * 2.54 < -m.board_mm(0, 0)[0] and (L.comp_bbox(L.edge_parts(m)["right"])[2] + 1) * 2.54 > m.cols * 2.54 + m.board_mm(0, 0)[0], (r, m.cols, m.rows))
            ok("   kein roter Ring", not L.find_pad_clashes(m) and not L.find_mount_clashes(m), (L.find_pad_clashes(m), L.find_mount_clashes(m)))
ok("Neue Platine gilt als unverändert", not w.is_dirty() and not m.can_undo())
drive(True, kind="strip", ground=False, mount=False, left=SMA, right=SMA); c = L.edge_parts(m); d = dlg(); ok("Hinweis auf Trennstelle", "Trennstelle" in d.hint.text(), d.hint.text()); ok("Mittelkontakte verbunden, Trennstelle hilft", L.comp_pins(c["right"])[0] in L.compute_net(m, L.comp_pins(c["left"])[0])[0]); d.reject(); m.cuts = [[30, c["left"]["y"]]]; ok("Getrennt", L.comp_pins(c["right"])[0] not in L.compute_net(m, L.comp_pins(c["left"])[0])[0])
# Vorhandene Platine ändern
drive(True, kind="dot", mount=False, left=SMA, right=BNC); L.edge_parts(m)["right"].update(ref="J7", value="Antenne"); m.commit(); s = m.dump(); d = dlg(); ok("Auswahl erkennt die Anschlüsse", d.wish == {"left": SMA, "right": BNC} and d.rf["right"].currentData() == BNC); d.reject(); drive(); ok("OK ohne Änderung ändert nichts", m.dump() == s)
asked = []; QMessageBox.question = staticmethod(lambda *a: (asked.append(a[2]), QMessageBox.Yes)[1]); drive(size=(100, 80)); r = L.edge_parts(m); ok("Kleiner: rechter Anschluss rückt mit, ohne Rückfrage", not asked and len(m.components) == 2 and (r["right"]["ref"], r["right"]["value"]) == ("J7", "Antenne") and max(x for x, _y in L.comp_pins(r["right"])) == m.cols - 1, (asked, r)); drive(size=(160, 100)); r = L.edge_parts(m); ok("Größer: wieder am Rand", max(x for x, _y in L.comp_pins(r["right"])) == m.cols - 1 and len(m.components) == 2)
drive(right=PLUG); r = L.edge_parts(m); ok("Getauscht, Bezeichnung bleibt", r["right"]["type"] == PLUG and r["right"]["ref"] == "J7" and len({c["id"] for c in m.components}) == 2, r); v.undo(); ok("Rückgängig", L.edge_parts(m)["right"]["type"] == BNC); drive(right=None); ok("Entfernt", set(rf()) == {"left"} and len(m.components) == 1); v.undo()
r = next(e for e in L.LIB if e[2] == "widerstand_0207_0_25_0_6_w_liegend"); c = v.make_comp(r, 1, 19, 0); drive(left=None); m.next_id += 1; m.components.append(c); m.commit(); drive(left=SMA); a = L.edge_parts(m)["left"]; ok("Weicht vorhandenen Bauteilen aus", not set(L.comp_pins(a)) & set(L.comp_pins(c)) and a["y"] != 19, (a, c))
drive(kind="pad", ground=False); ok("Zur Pad-Platine: SMA entfällt, BNC bleibt", rf().get("left") is None and rf()["right"][0] == BNC, rf())
d = dlg(True); pick(d, "dot", left=SMA); pick(d, "pad"); a = d.rf["left"].currentData(), d.hint.text(); pick(d, "dot"); ok("Wunsch kommt zurück", a[0] is None and "SMA" in a[1] and d.rf["left"].currentData() == SMA, a); pick(d, size=(10, 10), right=BNC); ok("Winzige Platine: kein Platz", d.options()["rf"]["right"] is None and "Kein Platz" in d.hint.text(), (d.options()["rf"], d.hint.text())); d.reject()
# Bohrungen auf Pad-Platinen, Speichern, alte Dateien
def new(**k): o = {"w": 160, "h": 100, "kind": "pad", "strip_dir": "h", "pad_n": 2, "pad_gap": .8, "pad_ground": 0, **k}; m.components, m.wires, m.cuts = [], [], []; m.set_kind(o); m.reset(*L.board_grid(o), o["w"], o["h"]); v.sel = None
for n, gap in ((1, .8), (2, .8), (2, .2), (3, .8), (4, .8)):
    new(pad_n=n, pad_gap=gap, mount=True); c, r = m.pad_grid(); near = min(__import__("math").hypot(max(m.board_mm(q.left(), 0)[0] - x, 0, x - m.board_mm(q.right(), 0)[0]), max(m.board_mm(0, q.top())[1] - y, 0, y - m.board_mm(0, q.bottom())[1])) for q in (m.pad_rect(*i) for i in m.pads()) for x, y in m.mount_holes())
    ok(f"Pads {n} × {n}: Inseln an den Bohrungen fehlen", len(m.pads()) < c * r and near >= 4.5 and m.lost_points() == {(x, y) for x in range(m.cols) for y in range(m.rows) if m.pad_at((x, y)) is None}, (len(m.pads()), c * r, near))
new(mount=True); m.commit(); s = m.dump(); ok("Feld mount steht da", json.loads(s)["mount"] is True); new(); ok("Ohne Bohrungen: Feld fehlt wie bisher", "mount" not in json.loads(m.dump()) and len(m.pads()) == 589); m.load_str(s); ok("Laden", m.mount and len(m.pads()) == 573 and "573 Pads" in m.pad_info(), m.pad_info())
new(pad_ground=4, pad_gap=.5); a = m.dump(); ok("Massefläche mit Bohrungen: Feld fehlt wie bisher", "mount" not in json.loads(a) and len(m.mount_holes()) == 4); new(pad_ground=4, pad_gap=.5, mount=False); b = m.dump(); ok("Ohne: mount false", json.loads(b)["mount"] is False and not m.mount_holes() and len(m.pads()) == 135); m.load_str(a); ok("Alte Massefläche hat Bohrungen", len(m.mount_holes()) == 4); m.load_str(b); ok("Neue ohne", not m.mount_holes() and m.dump() == b)
new(mount=True); L.write_board_zip(OUT + "/p.zip", m); z = zipfile.ZipFile(OUT + "/p.zip"); ok("Gerber: Bohrungen und 573 Pads", "T1C4.000" in z.read("p-NPTH.drl").decode() and z.read("p-F_Cu.gtl").decode().count("D03*") == 573, z.namelist()); L.write_etch_pdf(m, OUT + "/etch.pdf", "Test"); f = L.FabDialog(w); f.show(); app.processEvents(); ok("Fertigen: Bohrungen angeboten", f.holes.isVisible() and "4 × 4 mm" in f.result.text(), f.result.text()); f.grab().save(OUT + "/fab.png"); f.reject()
wire = {"a": [0, 0], "b": [6, 0], "color": "#e63946", "layer": "bot"}; m.wires = [wire]; ok("Lötbrücke auf der Bohrung gemeldet", bool(L.find_mount_clashes(m))); m.wires = []
drive(True, kind="dot", ground=False, mount=True, left=SMA, right=PLUG, size=(160, 100)); a = v.mapToScene(v.viewport().rect()).boundingRect(); ok("Einpassen zeigt die ganzen Anschlüsse", all(a.left() < L.comp_bbox(c)[0] * L.G and a.right() > L.comp_bbox(c)[2] * L.G for c in m.components)); o = {**w.print_opts, "plain": True}; q = w._make_printer(o); q.setOutputFormat(L.QPrinter.PdfFormat); q.setOutputFileName(OUT + "/druck.pdf"); w.paint_print(q, o)
# Tempo, Bilder
d = dlg(True); pick(d, "pad", True, True, BNC, BNC, (500, 500)); t0 = time.time(); d.sw.setValue(499); t1 = time.time(); d.preview.grab(); print(f"     500 × 500 mm: rechnen {t1 - t0:.2f} s, zeichnen {time.time() - t1:.2f} s"); ok("Schnell genug", time.time() - t0 < 3); d.reject()
drive(True, "dot", kind="dot", mount=True, left=SMA, right=PLUG); v.refresh(); v.fit(); app.processEvents(); w.grab().save(OUT + "/fenster.png"); drive(True, "strip", kind="strip", mount=False, left=SMA, right=SMA, size=(90, 70)); drive(True, "ground", kind="pad", ground=True, mount=True, left=BNC, right=BNC, size=(80, 50)); drive(True, "pad", kind="pad", ground=False, mount=True, left=None, right=BNC); v.refresh(); app.processEvents(); w.grab().save(OUT + "/fenster_pad.png")
d = dlg(True); d.resize(d.minimumSizeHint()); app.processEvents(); print("     kleinste Größe:", d.size().toTuple()); d.reject()
L.set_lang("en"); w2 = L.MainWindow(); d = L.BoardDialog(w2, True); d.show(); pick(d, "pad", True, True); d.grab().save(OUT + "/en.png"); t = " ".join([d.windowTitle(), d.ground.text(), d.mount.text(), d.hint.text(), d.std.text(), d.result.text(), *(c.text() + c.info for c in d.cards.values())]); ok("Englisch", not any(q in t for q in ("Platine", "Masse", "Kupfer", "ß", "ö", "ü")), t); d.reject()
ok("keine Fehler", not errs, errs); os._exit(0)
