"""Warnhinweis Hochspannung: Menü, Projektdaten, Speichern, Druck, PNG. Aufruf: python3 t440.py <Testkopie> new [Bildordner]"""
import sys, os, json, shutil, faulthandler
faulthandler.dump_traceback_later(90, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt440"); shutil.rmtree("/tmp/cfgt440", ignore_errors=True); sys.path.insert(0, sys.argv[1])
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t440"; os.makedirs(OUT, exist_ok=True)
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a))
import SketchAndSolder as L
from PySide6.QtGui import QImage
from PySide6.QtWidgets import QApplication
from PySide6.QtPrintSupport import QPrinter
import pymupdf
app = QApplication([]); w = L.MainWindow(); w.resize(1300, 850); w.show(); m = w.model; v = w.view; app.processEvents()
flat = lambda s: " ".join("".join(c if c.isalnum() else " " for c in s).split())      # manche Schriften liefern Klammern im PDF als Sonderzeichen
def pdf(win, name, **kw):
    o = dict(L.MainWindow.print_opts, **kw); pr = win._make_printer(o); pr.setOutputFormat(QPrinter.PdfFormat); pr.setOutputFileName(f"{OUT}/{name}.pdf")
    win.paint_print(pr, o); d = pymupdf.open(f"{OUT}/{name}.pdf"); r = pr.pageRect(QPrinter.DevicePixel); pt = pr.resolution() / 72
    for i, pg in enumerate(d): pg.get_pixmap(dpi=100).save(f"{OUT}/{name}_{i + 1}.png")
    return d, r, pt, win.print_layout(r.width(), r.height(), pt, o, win.print_sheets(o)[0]) if win.print_sheets(o) else None
def board(kind, W, H, n=3):
    m.reset(L.holes_for(W), L.holes_for(H), W, H); m.kind, m.strip_dir = kind, "h"
    for i in range(n):
        c = v.make_comp(next(t for t in L.LIB if t[2] == "tube_pcl82"), 10 + 12 * (i % 3), 10 + 10 * (i // 3), 0); m.next_id += 1; m.components.append(c)
    m.hist = [m.dump()]; m.hi = 0; v.refresh(); w.update_title()
title, lines = L.hv_texts()
board("dot", 160, 100)
ok("Aus: nichts zu sehen, kein Feld in der Datei", not w.hv_banner.isVisible() and not w.hv_act.isChecked() and "hv_warning" not in m.dump() and "hv_warning" not in L.norm_meta({"hv_warning": "ja"}))
off = pdf(w, "aus"); ok("Aus: nicht im Ausdruck", flat(title) not in flat("".join(p.get_text() for p in off[0])))
w.mark_saved(); w.hv_act.trigger(); app.processEvents()
ok("Menü schaltet ein", w.hv_banner.isVisible() and w.hv_act.isChecked() and m.meta["hv_warning"] is True and w.is_dirty())
t = w.hv_banner.text; ok("Alle Sätze, nichts abgeschnitten", all(x in L.html.unescape(t.text()) for x in [title] + lines) and t.height() >= t.heightForWidth(t.width()), (t.height(), t.heightForWidth(t.width())))
ok("Fachkundig, spannungsfrei, Elkos", "fachkundigen" in lines[0] and "spannungsfrei" in lines[1] and "Elkos" in lines[2] and "Trenntrafo" in lines[3] and "schützt nicht" in lines[3])
w.grab().save(OUT + "/fenster_de.png"); w.resize(900, 700); app.processEvents(); app.processEvents(); ok("Schmales Fenster: Text passt", t.height() >= t.heightForWidth(t.width())); w.resize(1300, 850)
w.undo(); ok("Rückgängig", not w.hv_banner.isVisible() and not w.hv_act.isChecked()); w.redo(); ok("Wiederholen", w.hv_banner.isVisible() and w.hv_act.isChecked())
for plain in (True, False):
    d, r, pt, (s, s11, pl) = pdf(w, f"druck_{int(plain)}", plain=plain); pages = [flat(p.get_text()) for p in d]
    ok(f"Druck plain={plain}: auf Platinenblatt und erster Listenseite", all(all(flat(x) in p for x in [title] + lines) for p in pages[:2]))
    hv = L.hv_height(m.meta, r.width(), pt); ok("  Kasten über den Ansichten", pl[0][0] >= 30 * pt + hv - 1 and pl[-1][1].bottom() <= r.height() - 26 * pt - L.title_block_height(pt, m.meta), (pl, hv))
    inner = L.QRectF(0, 0, r.width(), hv); ok("  Text bleibt im Kasten", all(inner.contains(q[0]) for q in L.hv_layout(r.width(), pt)[2]))
    print(f"     Maßstab {s / s11 * 100:.0f} %, ohne Hinweis {off[3][0] / off[3][1] * 100:.0f} %, Kasten {hv / pt * 0.3528:.1f} mm")
    px = d[0].get_pixmap(dpi=100); box = d[0].search_for(title)[0]; k = 100 / 72
    ok("  Farbe des Kastens", px.pixel(int((box.x1 + 40) * k), int((box.y0 + 3) * k)) == ((255, 255, 255) if plain else (255, 212, 0)), px.pixel(int((box.x1 + 40) * k), int((box.y0 + 3) * k)))
board("dot", 100, 80, 9); w.hv_act.trigger(); m.wires += [{"a": [i % 30, 1 + i // 30], "b": [i % 30, 2 + i // 30], "color": "#e63946", "layer": "bot"} for i in range(140)]
d, *_ = pdf(w, "listen", top=False, bottom=False); ok("Lange Listen: Blattzahl stimmt, nur erste Seite mit Hinweis", len(d) > 2 and all(f"Blatt {i + 1}/{len(d)}" in p.get_text() for i, p in enumerate(d)) and [flat(title) in flat(p.get_text()) for p in d] == [True] + [False] * (len(d) - 1), len(d))
for kind in ("strip", "pad"):
    board(kind, 100, 80, 0); w.hv_act.trigger(); d, *_ = pdf(w, kind, lists=False); ok(f"Druck {kind}", len(d) == 1 and flat(lines[1]) in flat(d[0].get_text()))
for on in (True, False):                                  # Stückliste und Liste der neuen Nummern
    board("dot", 100, 80, 9)
    if on: w.hv_act.trigger()
    for mode in ("grouped", "single"):
        pr = QPrinter(QPrinter.HighResolution); pr.setPageSize(L.QPageSize(L.QPageSize.A4)); pr.setOutputFormat(QPrinter.PdfFormat); f = f"{OUT}/bom_{mode}_{int(on)}.pdf"; pr.setOutputFileName(f); w.paint_bom(pr, mode)
        d = pymupdf.open(f); t1 = flat(d[0].get_text()); d[0].get_pixmap(dpi=100).save(f[:-3] + "png"); ok(f"Stückliste {mode}, Hinweis {on}", all((flat(x) in t1) == on for x in [title] + lines) and "PCL82" in t1, t1[:300])
    r = flat(w.renumber_doc([]).toPlainText()); ok(f"Neue Nummern, Hinweis {on}", all((flat(x) in r) == on for x in [title] + lines))
board("dot", 100, 80); v.export_png(OUT + "/ohne.png"); w.hv_act.trigger(); v.export_png(OUT + "/mit.png"); a, b = QImage(OUT + "/ohne.png"), QImage(OUT + "/mit.png")
ok("PNG: Streifen darüber, Platine unverändert", b.width() == a.width() and b.height() > a.height() and b.copy(0, b.height() - a.height(), a.width(), a.height()) == a and b.pixelColor(b.width() - 20, 12).name() == "#ffd400", b.pixelColor(b.width() - 20, 12).name())
# Projektdaten-Fenster, Speichern, Öffnen, alte Dateien
dlg = L.ProjectDialog(m.meta, w); ok("Projektdaten: Haken gesetzt", dlg.hv.isChecked() and dlg.meta()["hv_warning"] is True); dlg.grab().save(OUT + "/projektdaten.png"); dlg.hv.setChecked(False); ok("Projektdaten: Haken weg", dlg.meta()["hv_warning"] is False)
p = OUT + "/test.lrp"; w.path = p
for f in (p, str(L.project_json_path(p))):
    if os.path.exists(f): os.remove(f)
w.save_file(); ok("Gespeichert in .lrp und _projekt.json", json.load(open(p))["meta"]["hv_warning"] is True and json.load(open(L.project_json_path(p), encoding="utf-8"))["hv_warning"] is True and not w.is_dirty())
w.load_project(os.path.join(sys.argv[1], "examples", "power_supply_5v.lrp")); ok("Altes Projekt: kein Hinweis, nichts geändert", not w.hv_banner.isVisible() and not w.is_dirty())
w.load_project(p); ok("Wieder geöffnet: Hinweis da", w.hv_banner.isVisible() and w.hv_act.isChecked() and not w.is_dirty())
w.switch_language("en"); e = app._main_window; app.processEvents(); ok("Englisch", e.hv_banner.isVisible() and "lethal voltage" in e.hv_banner.text.text() and "qualified persons" in e.hv_banner.text.text() and e.hv_act.text() == "High voltage warning")
d, *_ = pdf(e, "druck_en", plain=False); ok("Englischer Druck", all(flat(x) in flat(d[0].get_text()) for x in L.hv_texts()[1])); e.resize(1300, 850); app.processEvents(); e.grab().save(OUT + "/fenster_en.png")
e.mark_saved(); e.hv_act.trigger(); ok("Ausschalten", not e.hv_banner.isVisible() and e.model.meta["hv_warning"] is False and e.is_dirty())
ok("Keine Fehler", not errs); sys.stdout.flush(); os._exit(0)
