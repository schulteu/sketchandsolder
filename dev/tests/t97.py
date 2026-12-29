"""Druck: Bestückungsseite und Lötseite untereinander auf einem Blatt (Option "stacked").
Aufruf: python3 t97.py <Testkopie> new [Ausgabeordner]"""
import sys, os, shutil, faulthandler
faulthandler.dump_traceback_later(60, exit=True)
os.environ["QT_QPA_PLATFORM"] = "offscreen"; sys.path.insert(0, sys.argv[1])
os.environ["XDG_CONFIG_HOME"] = "/tmp/cfg97"; shutil.rmtree("/tmp/cfg97", ignore_errors=True)
import SketchAndSolder as L
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QCheckBox, QDialog, QDialogButtonBox
from PySide6.QtPrintSupport import QPrinter
import pymupdf as fitz
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t97"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n)
app = QApplication([]); w = L.MainWindow(); w.show(); m = w.model
ok("Standard: untereinander", w.print_opts["stacked"] is True)
def pdf(win, name, **kw):
    o = dict(L.MainWindow.print_opts, lists=False, **kw)
    pr = win._make_printer(o); pr.setOutputFormat(QPrinter.PdfFormat); pr.setOutputFileName(f"{OUT}/{name}.pdf")
    win.paint_print(pr, o); d = fitz.open(f"{OUT}/{name}.pdf")
    r = pr.pageRect(QPrinter.DevicePixel); s, s11, pl = win.print_layout(r.width(), r.height(), pr.resolution() / 72, o, win.print_sheets(o)[0])
    d[0].get_pixmap(dpi=110).save(f"{OUT}/{name}.png")
    return d, s / s11, pl, r, pr
def check(name, res, n, one=None):
    d, k, pl, r, pr = res
    pt = pr.resolution() / 72; low = r.height() - 26 * pt - L.title_block_height(pt, m.meta) - 6 * pt
    inside = all(t.right() <= r.width() + 1 and t.bottom() <= low + 1 and t.left() >= 0 for _, t in pl)
    apart = len(pl) < 2 or pl[0][1].bottom() < pl[1][0]
    print(f"     {name}: {len(d)} Blatt, {k*100:.0f} %, {d[0].rect.width:.0f}x{d[0].rect.height:.0f}")
    lim = [pl[0][0] - 30 * pt] + [b - a for a, b in ((pl[0][1].bottom(), pl[1][0] - 8 * pt),)] if len(pl) > 1 else []
    if "boxen" not in name and "Textboxen" not in name:
        ok(name + ": waagerecht mittig", all(abs(t.center().x() - r.width() / 2) < 1 or t.left() <= 26 * pt + 1 for _, t in pl))
        ok(name + ": senkrecht verteilt", not lim or max(lim) - min(lim) < 0.02 * r.height())
    ok(name, len(d) == n and inside and apart and (one is None or (abs(k - 1) < 1e-6) == one))
def load(win, f="examples/power_supply_5v.lrp"):
    win.load_project(os.path.join(sys.argv[1], f)) if hasattr(win, "load_project") else None
load(w); m = w.model; st = m.board_state()
for plain in (True, False):
    res = pdf(w, f"netzteil_{int(plain)}", plain=plain); check(f"Netzteil plain={plain}", res, 1)
t = res[0][0].get_text(); ok("Logo-Feld mit Programmname", "SketchAndSolder" in t)
ok("Beide Ueberschriften", "Ansicht von oben)" in t and "Lötseite (gespiegelt" in t and "Beide Seiten" in t)
check("getrennte Blaetter", pdf(w, "getrennt", stacked=False), 2)
check("nur Loetseite", pdf(w, "nur_loet", top=False), 1)
check("einpassen", pdf(w, "fit", scale="fit"), 1)
ok("Projekt und Ansicht unveraendert", m.board_state() == st and w.view.mirror is False)
seen = {}                                            # Optionsdialog
def dlg():
    d = app.activeModalWidget(); cb = {c.text(): c for c in d.findChildren(QCheckBox)}
    st = cb["Beide Ansichten untereinander auf ein Blatt"]; bot = next(c for t, c in cb.items() if t.startswith("Lötseite"))
    seen["a"] = st.isEnabled() and st.isChecked(); bot.setChecked(False); seen["b"] = not st.isEnabled(); bot.setChecked(True); st.setChecked(False)
    d.grab().save(f"{OUT}/dialog.png"); d.findChild(QDialogButtonBox).accepted.emit()
QTimer.singleShot(200, dlg); o = w.ask_print_options()
ok("Dialog", seen == {"a": True, "b": True} and o["stacked"] is False and w.print_sheets(o) == [[False], [True]])
for a, b, one in ((70, 50, True), (80, 100, True), (160, 100, None), (100, 160, None), (80, 20, True), (250, 40, None)):
    m.reset(L.holes_for(a), L.holes_for(b), a, b); check(f"{a}x{b}", pdf(w, f"p{a}x{b}"), 1, one)
load(w); m = w.model                                 # Textboxen weit neben der Platine
for c in m.components:
    if L.is_conn(c): c["box"] = [c["box"][0] + (-6 if c["x"] < 10 else 3), c["box"][1]]
w.view.refresh(); check("Textboxen neben der Platine", pdf(w, "boxen"), 1, True)
check("Textboxen, eingepasst", pdf(w, "boxen_fit", scale="fit"), 1)
w.switch_language("en"); w2 = app._main_window; load(w2)
d = pdf(w2, "en")[0]; t = d[0].get_text(); ok("Englisch", "Component side and solder side" in t and "Solder side (mirrored" in t and "Lötseite" not in t)
L.QSettings(*L.SETTINGS).setValue("lang", "de"); sys.stdout.flush(); os._exit(0)
