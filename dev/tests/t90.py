"""Textbeschriftung: Setzen, Größe, Ziehen, Doppelklick, Drehen, Spiegeln, Kopieren, Gruppe, Rückgängig, Speichern/Laden,
Druck, PNG, Stückliste, Lötseite, Englisch. Aufruf: python3 t90.py <Testkopie> new [Ausgabeordner]"""
import sys, os, faulthandler
faulthandler.dump_traceback_later(60, exit=True)          # hängender Dialog bricht den Test ab
os.environ["QT_QPA_PLATFORM"] = "offscreen"; sys.path.insert(0, sys.argv[1])
os.environ["XDG_CONFIG_HOME"] = "/tmp/cfg90"
import shutil; shutil.rmtree("/tmp/cfg90", ignore_errors=True)
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QInputDialog, QSpinBox, QDialogButtonBox
from PySide6.QtCore import Qt, QPointF, QTimer
from PySide6.QtTest import QTest
from PySide6.QtPrintSupport import QPrinter
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t90"; os.makedirs(OUT, exist_ok=True)
app = QApplication([]); w = L.MainWindow(); w.show(); v, m = w.view, w.model
m.reset(L.holes_for(100), L.holes_for(70), 100, 70); v.commit(); app.processEvents(); v.fit(); app.processEvents()
vp = v.viewport()
def pos(x, y): return v.mapFromScene(QPointF(x * L.G, y * L.G))
def click(x, y): QTest.mouseMove(vp, pos(x, y)); QTest.mouseClick(vp, Qt.LeftButton, Qt.NoModifier, pos(x, y)); app.processEvents()
def drag(a, b):
    QTest.mousePress(vp, Qt.LeftButton, Qt.NoModifier, pos(*a)); QTest.mouseMove(vp, pos((a[0]+b[0])/2, (a[1]+b[1])/2)); QTest.mouseMove(vp, pos(*b))
    QTest.mouseRelease(vp, Qt.LeftButton, Qt.NoModifier, pos(*b)); app.processEvents()
def ok(name, cond): print(("ok   " if cond else "FAIL ") + name)
seen = []
def answer(text, pt=None, cancel=False):
    """Echten Dialog beim Öffnen ausfüllen."""
    def go():
        d = app.activeModalWidget()
        if d is None: QTimer.singleShot(5, go); return
        seen.append((d.edit.toPlainText(), d.size.value(), d.findChild(QDialogButtonBox).button(QDialogButtonBox.Ok).isEnabled()))
        if cancel: d.reject(); return
        d.edit.setPlainText(text)
        if pt: d.size.setValue(pt)
        d.findChild(QDialogButtonBox).button(QDialogButtonBox.Ok).click()
    QTimer.singleShot(0, go)
near = lambda a, b, e=.26: abs(a[0]-b[0]) < e and abs(a[1]-b[1]) < e
LB = [t for t in L.LIB if not t[2].startswith("eska")]            # feste Auswahl, unabhängig von später ergänzten Haltern
w.place_parts([(LB[i], "1k", None) for i in range(0, 90, 15)]); n0 = len(m.components)
QTest.keyClick(w, Qt.Key_T); app.processEvents(); ok("Taste T", v.tool == "place" and w.tool_acts["label"].isChecked())
v.cur = (10, 20); v.update_preview(); ok("Vorschau", any(isinstance(i, L.LabelItem) for i in v.preview))
answer("", cancel=True); click(10, 20); ok("Abbrechen, OK bei leer gesperrt", len(m.components) == n0 and not seen[-1][2] and seen[-1][1] == 8)
answer("Netzteil 12 V", 14); click(10, 20)
answer("DL9UWE\n2 m Endstufe"); click(25, 25); ok("letzte Groesse gemerkt", seen[-1][1] == 14)
answer("klein", 5); click(3, 14)
a, b, k = cs = [c for c in m.components if L.is_label(c)]
ok("3 Texte", len(cs) == 3 and [c["p"]["pt"] for c in cs] == [14, 14, 5] and b["value"].count("\n") == 1 and not a["ref"])
ok("Eigenschaften", not w.ref_edit.isVisible() and w.param_w.findChild(QSpinBox).value() == 5)
answer("", cancel=True); click(3.3, 14); ok("Klick auf Text aendert ihn", seen[-1][:2] == ("klein", 5) and len(m.components) == n0 + 3)
v.set_tool("select"); drag((10, 20), (13.5, 17.25)); ok(f"Ziehen {L.label_center(a)}", near(L.label_center(a), (13.5, 17.25)))
z = L.label_center(a); hist = m.hi; click(*z); ok("Klick verschiebt nicht", L.label_center(a) == z and m.hi == hist)
QTest.mousePress(vp, Qt.LeftButton, Qt.NoModifier, pos(*z)); QTest.mouseMove(vp, pos(z[0]+4, z[1])); QTest.keyClick(v, Qt.Key_Escape)
QTest.mouseRelease(vp, Qt.LeftButton, Qt.NoModifier, pos(z[0]+4, z[1])); ok("Esc", L.label_center(m.comp(a["id"])) == z)
v.select(("c", a["id"])); v.rotate(2); x0, y0, x1, y1 = L.comp_bbox(a); ok("R dreht um die Mitte", y1-y0 > x1-x0 and L.label_center(a) == z)
ok("Treffer gedreht", v.hit(z[0], z[1]+2.5) == ("c", a["id"]) and v.hit(z[0]+2.5, z[1]) != ("c", a["id"]))
v.mirror_sel(); v.mirror_sel(True); ok("Spiegeln laesst Text stehen", a["rot"] == 2 and not a["mir"]); [v.rotate(2) for _ in range(3)]
ok("4x90", a["rot"] == 0 and L.label_center(a) == z)
sp = w.param_w.findChild(QSpinBox); wd = L.label_size(a)[0]; sp.setValue(20); app.processEvents(); ok("Groesse in Eigenschaften", a["p"]["pt"] == 20 and L.label_size(a)[0] > wd * 1.3)
w.undo(); a = m.comp(a["id"]); ok("Rueckgaengig", a["p"]["pt"] == 14); w.redo(); a = m.comp(a["id"])
answer("Netzteil 13,8 V", 16); QTest.mouseDClick(vp, Qt.LeftButton, Qt.NoModifier, pos(*z)); ok("Doppelklick", a["value"] == "Netzteil 13,8 V" and a["p"]["pt"] == 16 and v.box_drag is None)
r = m.components[0]; before = dict(r); click(r["x"], r["y"]); ok("Feld Bezeichnung wieder da", w.ref_edit.isVisible() and w.ref_edit.text() == r["ref"])
w.ref_edit.setFocus(); click(*z); ok("Auswahlwechsel laesst Text heil", a["value"] == "Netzteil 13,8 V" and a["ref"] == "" and r["ref"] == before["ref"])
v.copy_selected(); v.paste((5, 24)); n = m.components[-1]; ok("Einfuegen", n["value"] == a["value"] and n["ref"] == ""); v.delete_selected()
v.sels = [("c", r["id"]), ("c", b["id"])] ; v.group_selected(); b = m.comp(b["id"]); o = (r["x"], r["y"]); q = L.label_center(b); drag(q, (q[0]-1, q[1]-1))
ok("Gruppe wandert gemeinsam", L.label_center(b) == (q[0]-1, q[1]-1) and (r["x"], r["y"]) == (o[0]-1, o[1]-1) or print(L.label_center(b), q, (r["x"], r["y"]), o)); v.ungroup_selected()
ok("nicht in Stueckliste", len(w.bom_table("single")[1]) == n0 and not any("Netzteil" in x or "DL9" in x for x in w.list_lines()))
v.set_tool("select"); v.select(None)
QInputDialog.getItem = staticmethod(lambda *a, **k: ("+12 V", True)); w.start_conn(); click(1, 25); v.set_tool("select"); v.select(("c", a["id"])); v.fit(); app.processEvents(); w.grab().save(f"{OUT}/oben.png"); v.select(None)
w.path = f"{OUT}/text.lrp"; L.MainWindow.ask_change_note = lambda s: True; st = m.board_state(); w.save_file()
ok("Speichern/Laden gleich", w.load_project(w.path, True) in (True, None) and w.model.board_state() == st); m = w.model
v.set_mirror(True); v.fit(); app.processEvents(); w.grab().save(f"{OUT}/loet.png"); v.export_png(f"{OUT}/export_loet.png"); v.set_mirror(False); v.fit(); v.export_png(f"{OUT}/export_oben.png")
for plain in (1, 0):
    pr = w._make_printer(); pr.setOutputFormat(QPrinter.PdfFormat); pr.setOutputFileName(f"{OUT}/druck_{plain}.pdf")
    w.paint_print(pr, {"top": True, "bottom": True, "lists": True, "plain": bool(plain), "scale": "1:1", "titleblock": True})
w.fill_lib(); names = [w.lib.topLevelItem(i) for i in range(w.lib.topLevelItemCount())]
ok("unter Sonstiges", any(t.text(0).startswith("Sonstiges") and "Textbeschriftung" in [t.child(j).text(0) for j in range(t.childCount())] for t in names))
w.switch_language("en"); w2 = app._main_window; w2.view.select(("c", a["id"])); app.processEvents(); w2.grab().save(f"{OUT}/en.png")
ok("Englisch", w2.tool_acts["label"].text() == "Text" and "Text label" in w2.info.text() and w2.view.label_pt == 16)
L.QSettings(*L.SETTINGS).setValue("lang", "de"); sys.stdout.flush(); os._exit(0)
