"""Kurztest für Windows und Linux: Programm startet, Bibliothek lädt, Beispiel öffnen, speichern, wieder öffnen, PDF drucken.

Benutzt nur einen Temp-Ordner und eigene Einstellungen, keine festen Pfade wie /tmp. Die Einstellungen des Anwenders
(unter Windows in der Registrierung) bleiben unberührt. Aufruf: python smoke.py <Testkopie>"""
import json
import os
import sys
import tempfile
import traceback
from pathlib import Path

import faulthandler
faulthandler.dump_traceback_later(120, exit=True)
os.environ["QT_QPA_PLATFORM"] = "offscreen"
sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtCore import QSettings
from PySide6.QtPrintSupport import QPrinter
from PySide6.QtWidgets import QApplication

failed = []


def ok(name, cond, extra=""):
    """Ergebnis einer Prüfung ausgeben. name: Beschreibung; cond: bestanden ja/nein; extra: Zusatz bei Fehler."""
    print(("ok   " if cond else "FAIL ") + name, "" if cond else extra, flush=True)
    if not cond:
        failed.append(name)


def hook(*a):
    """Unerwartete Fehler aus Qt-Signalen als FAIL zählen. a: Typ, Fehler, Traceback wie bei sys.excepthook."""
    ok("keine unerwarteten Fehler", False, repr(a[1]))
    traceback.print_exception(*a)


L.SETTINGS = ("SketchAndSolder-Test", "smoke")            # eigene Einstellungen, vor dem ersten Fenster setzen
QSettings(*L.SETTINGS).clear()
app = QApplication([])
sys.excepthook = hook
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    tmp = Path(tmp)
    L.autosave_dir = lambda: tmp / "autosave"
    ok("Bauteilbibliothek ohne Fehler", len(L.LIB) > 200 and not L.LIB_ERRORS, L.LIB_ERRORS)
    ok("Sprachdateien vorhanden und unverändert", not L.LANG_ERRORS and len(L.EN) > 1000 and len(L.MANUAL) > 3, L.LANG_ERRORS)
    for lang in ("de", "en"):
        L.set_lang(lang)
        ok(f"{lang}: Sprache eingestellt", L.LANG == lang)
        w = L.MainWindow()
        w.confirm_discard = lambda: True
        w.show()
        app.processEvents()
        ok(f"{lang}: Hauptfenster offen", w.isVisible() and w.lib.topLevelItemCount() > 10)
        example = Path(sys.argv[1]) / "examples" / "power_supply_5v.lrp"
        ok(f"{lang}: Beispiel öffnen", w.open_example(str(example)) and len(w.model.components) > 5)
        before = w.model.dump()
        w.path = str(tmp / f"Prüfung_{lang}.lrp")
        w.save_file()
        ok(f"{lang}: gespeichert", Path(w.path).is_file())
        ok(f"{lang}: wieder geöffnet, Bauteile gleich",
           w.load_project(w.path) and json.loads(w.model.dump())["components"] == json.loads(before)["components"])
        for plain in (False, True):                   # normal und Tinte sparen
            pdf, o = tmp / f"druck_{lang}_{plain}.pdf", dict(top=True, bottom=True, lists=True, plain=plain, scale="1:1", titleblock=True)
            pr = w._make_printer(o)
            pr.setOutputFormat(QPrinter.PdfFormat)
            pr.setOutputFileName(str(pdf))
            w.paint_print(pr, o)
            del pr
            ok(f"{lang}: PDF gedruckt, Tinte sparen={plain}", pdf.is_file() and pdf.read_bytes()[:5] == b"%PDF-" and pdf.stat().st_size > 5000)
        w.hide()
QSettings(*L.SETTINGS).clear()
sys.stdout.flush()
os._exit(1 if failed else 0)                          # ohne Qt-Abbau beenden, aber mit ehrlichem Rückgabewert
