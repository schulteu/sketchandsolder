"""Knopfleiste mit Symbolen: Symbole, Hinweise mit Taste, Breite, dunkles Design, Menüs, Handbuch, DE/EN. Aufruf: python3 t208.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, re, faulthandler
faulthandler.dump_traceback_later(60, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt208"); shutil.rmtree("/tmp/cfgt208", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QToolBar, QToolButton
from PySide6.QtGui import QPalette, QColor
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a)); OUT = sys.argv[3] if len(sys.argv) > 3 else None
app = QApplication([]); L.init_library(); light = app.palette()
def lum(ic, on=False):
    im = ic.pixmap(48, 48, state=L.QIcon.On if on else L.QIcon.Off).toImage(); px = [im.pixelColor(x, y) for x in range(im.width()) for y in range(im.height())]; px = [c.lightness() for c in px if c.alpha() > 200]
    return sum(px) / max(1, len(px)), len(px)
for lang, bridge in (("de", "Lötbrücke (B)"), ("en", "Solder bridge (B)")):
    L.set_lang(lang); w = L.MainWindow(); w.resize(1000, 800); w.show(); app.processEvents(); app.processEvents(); T = w.icon_targets(); tbs = w.findChildren(QToolBar)
    ok(lang + ": jedes Symbol gezeichnet", all(lum(t.icon())[1] > 60 for t in T.values()), {k: lum(t.icon())[1] for k, t in T.items()})
    ok(lang + ": passt bei 1000 px", all(t.widgetForAction(a).isVisible() for t in tbs for a in t.actions() if t.widgetForAction(a) and not a.isSeparator()), [t.sizeHint().width() for t in tbs])
    ok(lang + ": Hinweis nennt Name und Taste", all(re.search(r"\((.+)\)", t.toolTip()) for k, t in T.items() if k != "sheet") and w.tool_acts["wire"].toolTip() == L.T("Draht oben") + " (W)" and L.T("HF-Abschirmung") in w.sheet_btn.toolTip(), [t.toolTip() for t in T.values()])
    ok(lang + ": Zähler bleibt Text", w.open_btn.text() == L.T("Offene Pins: {n}", n=0) and w.open_act.icon().isNull())
    ok(lang + ": Menüs ohne Symbole, Aufklappmenü mit", not w.act_undo.isIconVisibleInMenu() and w.tool_acts["wall"].isIconVisibleInMenu())
    w.model.kind = "pad"; w.update_title(); ok(lang + ": Pad-Platine", w.tool_acts["wire_bot"].toolTip().startswith(bridge) and "\n" in w.tool_acts["wire_bot"].toolTip(), w.tool_acts["wire_bot"].toolTip()); w.model.kind = "dot"; w.update_title(); ok(lang + ": zurück", w.tool_acts["wire_bot"].toolTip() == L.T("Lötbahn unten") + " (B)")
    if OUT: w.resize(1350, 860); app.processEvents(); w.tool_acts["wire"].setChecked(True); w.mirror_act.setChecked(True); app.processEvents(); w.grab(L.QRectF(0, 0, 1350, 70).toRect()).save(f"{OUT}/{lang}_hell.png"); w.mirror_act.setChecked(False)
    a = lum(w.tool_acts["select"].icon())[0]; d = QPalette(); [d.setColor(r, QColor(c)) for r, c in ((QPalette.Window, "#2b2b2b"), (QPalette.Button, "#333333"), (QPalette.ButtonText, "#f0f0f0"), (QPalette.WindowText, "#f0f0f0"), (QPalette.Base, "#1e1e1e"), (QPalette.Text, "#f0f0f0"))]
    app.setPalette(d); app.processEvents(); b = lum(w.tool_acts["select"].icon())[0]; ok(lang + ": dunkles Design, helle Striche", a < 90 and b > 170, (a, b))
    if OUT: w.grab(L.QRectF(0, 0, 1350, 70).toRect()).save(f"{OUT}/{lang}_dunkel.png")
    app.setPalette(light); app.processEvents(); ok(lang + ": wieder hell", lum(w.tool_acts["select"].icon())[0] < 90)
    w.show_manual("window"); app.processEvents(); app.processEvents(); html = L.manual_html(next(t[3] for t in L.manual_topics() if t[0] == "window"), w); ok(lang + ": Handbuch mit allen Symbolen", html.count("<img") == len(T) and "{i:" not in html)
    if OUT: w._manual.resize(1000, 900); w._manual.text.verticalScrollBar().setValue(300); app.processEvents(); w._manual.grab().save(f"{OUT}/{lang}_handbuch.png")
    w._manual.reject(); w.close()
ok("keine Fehler", not errs); os._exit(0)
