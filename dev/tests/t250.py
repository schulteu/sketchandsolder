"""Werkzeugkasten: Fenster, Karten, Gruppen, Suche, Tastatur, Menü, Symbole, dunkles Design, Handbuch, DE/EN. Aufruf: python3 t250.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, faulthandler
faulthandler.dump_traceback_later(110, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt250"); shutil.rmtree("/tmp/cfgt250", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
from PySide6.QtTest import QTest
from PySide6.QtCore import Qt, QRect
from PySide6.QtGui import QPalette, QColor
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a)); OUT = sys.argv[3] if len(sys.argv) > 3 else None
app = QApplication([]); L.init_library(); light = app.palette(); TOOLS = [t for _g, ts in L.TOOLBOX for t in ts]
ok("alle Rechner im Werkzeugkasten", {t[1] for t in TOOLS} == {m for m in vars(L.MainWindow) if m.startswith("open_") and "nicht modal" in (getattr(L.MainWindow, m).__doc__ or "") and m != "open_toolbox"} and len(TOOLS) == 17, len(TOOLS))
ok("alle Texte übersetzt", not [x for g, ts in L.TOOLBOX for x in [g] + [y for t in ts for y in t[2:5]] if x not in L.EN])
imgs = [L.tool_pixmap(t[0], "#222222", 48).toImage() for t in TOOLS]; ok("Symbole gezeichnet und verschieden", all(sum(i.pixelColor(x, y).alpha() > 100 for x in range(48) for y in range(48)) > 150 for i in imgs) and all(imgs[a] != imgs[b] for a in range(len(TOOLS)) for b in range(a)))
dark = QPalette(); [dark.setColor(r, QColor(c)) for r, c in ((QPalette.Window, "#2b2b2b"), (QPalette.Button, "#333333"), (QPalette.ButtonText, "#f0f0f0"), (QPalette.WindowText, "#f0f0f0"), (QPalette.Base, "#1e1e1e"), (QPalette.Text, "#f0f0f0"), (QPalette.Mid, "#666666"))]
for lang in ("de", "en"):
    L.QSettings(*L.SETTINGS).clear(); L.set_lang(lang); w = L.MainWindow(); w.resize(1200, 850); w.show(); w.activateWindow(); QTest.qWait(30)
    menu = next(a.menu() for a in w.menuBar().actions() if a.text().replace("&", "") == L.T("Werkzeugkasten"))
    ok(f"{lang}: Menü = Werkzeugkasten", [a.text() for a in menu.actions() if not a.isSeparator()] == [L.T("Werkzeugkasten öffnen …")] + [L.T(t[3]) for t in TOOLS])
    QTest.keyClick(w, Qt.Key_F2); QTest.qWait(50); d = w._toolbox; ok(f"{lang}: F2 öffnet, Suche hat den Fokus", d.isVisible() and not d.isModal() and d.search.hasFocus())
    if OUT: d.grab().save(f"{OUT}/{lang}.png")
    cards = [c for _h, cs in d.groups for c in cs]; geo = lambda c: QRect(c.mapTo(d.box, c.rect().topLeft()), c.size())
    ok(f"{lang}: 17 Karten sichtbar", d.visible_cards() == cards and all(c.isVisible() for c in cards)); print("      Fenster", d.width(), d.height(), "Karte", cards[0].width(), cards[0].height(), "Rollweg", d.area.verticalScrollBar().maximum())
    for wd in (820, 560, 1300):
        d.resize(wd, 700); app.processEvents(); app.processEvents()
        ok(f"{lang}: {wd} px, Text passt, nichts überlappt", all(c.height() >= c.needed_height(c.width()) for c in cards) and not any(geo(a).intersects(geo(b)) for a in cards for b in cards if a is not b) and d.box.width() <= d.area.viewport().width(), (d.box.width(), d.area.viewport().width(), [(c.height(), c.needed_height(c.width())) for c in cards]))
        if OUT and wd == 560: d.grab().save(f"{OUT}/{lang}_schmal.png")
    d.resize(820, 700); app.processEvents()
    for q, want in (("antenne", ["open_antenna", "open_choke", "open_match"]), ("antenna", ["open_antenna", "open_choke", "open_match"]), ("netzteil", ["open_lm317"]), ("quarz", ["open_match", "open_osc", "open_crystal"]), ("bandpass", ["open_dtc", "open_bandfilter", "open_zverev"]), ("DREHKO", ["open_trimmer"]), ("spule wickeln", ["open_toroid", "open_aircoil"]), ("xyzzy", [])):
        d.search.setText(q); app.processEvents(); got = [c.tool[1] for c in d.visible_cards()]; ok(f"{lang}: Suche {q}", got == want and [c.tool[1] for c in cards if c.isVisible()] == want and d.empty.isVisible() == (not want) and [h.isVisible() for h, _c in d.groups] == [any(c.isVisible() for c in cs) for _h, cs in d.groups], got)
        if OUT and q in ("quarz", "xyzzy"): d.grab().save(f"{OUT}/{lang}_{q}.png")
    QTest.keyClick(d.search, Qt.Key_Return); ok(f"{lang}: Enter ohne Treffer", d.isVisible())
    QTest.keyClick(d.search, Qt.Key_Escape); ok(f"{lang}: Esc leert die Suche", d.isVisible() and not d.search.text() and len(d.visible_cards()) == 17)
    QTest.keyClick(d.search, Qt.Key_Return); ok(f"{lang}: Enter ohne Suche öffnet nichts", d.isVisible())
    QTest.keyClick(d.search, Qt.Key_Escape); ok(f"{lang}: Esc schließt", not d.isVisible())
    for c in cards:
        w.open_toolbox(); QTest.qWait(10); before = {id(x) for x in app.topLevelWidgets() if x.isVisible()}; d.area.ensureWidgetVisible(c); app.processEvents()
        QTest.mouseClick(c, Qt.LeftButton); QTest.qWait(10); new = [x for x in app.topLevelWidgets() if x.isVisible() and id(x) not in before]
        ok(f"{lang}: Klick {c.tool[2]}", not d.isVisible() and len(new) == 1 and new[0].help_topic == c.tool[5], [type(x).__name__ for x in new]); [x.close() for x in new]
    w.open_toolbox(); QTest.qWait(50); d.search.setText("lm317"); QTest.keyClick(d.search, Qt.Key_Return); ok(f"{lang}: Suche + Enter", w._lm317.isVisible() and not d.isVisible()); w._lm317.close()
    w.open_toolbox(); ok(f"{lang}: beim nächsten Öffnen leer", not d.search.text() and len(d.visible_cards()) == 17); cards[2].setFocus(); QTest.keyClick(cards[2], Qt.Key_Return); ok(f"{lang}: Enter auf Karte", w._lc.isVisible() and not d.isVisible()); w._lc.close()
    w.open_toolbox(); d.help_btn.click(); ok(f"{lang}: Hilfe", w._manual.current == "tools" and w._manual.text.toPlainText().count("\ufffc") >= 14, w._manual.text.toPlainText().count("\ufffc"))
    if OUT: w._manual.resize(1000, 1000); QTest.qWait(30); w._manual.grab().save(f"{OUT}/{lang}_handbuch.png"); w.grab().save(f"{OUT}/{lang}_haupt.png")
    w._manual.hide(); app.setPalette(dark); app.processEvents(); QTest.qWait(30)
    px = d.grab(QRect(cards[0].mapTo(d, cards[0].rect().center()), L.QSize(1, 1))).toImage().pixelColor(0, 0); ok(f"{lang}: dunkles Design", px.lightness() < 90, px.name())
    if OUT: d.grab().save(f"{OUT}/{lang}_dunkel.png")
    app.setPalette(light); f = app.font(); g = app.font(); g.setPointSizeF(f.pointSizeF() * 1.6); app.setFont(g); QTest.qWait(50)
    ok(f"{lang}: große Systemschrift", all(c.height() >= c.needed_height(c.width()) for c in cards), [(c.height(), c.needed_height(c.width())) for c in cards][:2]); app.setFont(f); QTest.qWait(20)
    d.close(); w.close()
ok("keine Fehler", not errs); os._exit(0)
