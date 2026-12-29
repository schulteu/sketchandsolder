"""Zustimmung zur Update-Prüfung: echtes main() fragt beim ersten Start, vor dem Ja geht keine Anfrage hinaus. Dazu Info-Fenster, NOTICE, CHANGELOG.
Aufruf: python3 t402.py <Testkopie> new [Bildordner]"""
import os, shutil, sys
from pathlib import Path
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt402"); shutil.rmtree("/tmp/cfgt402", ignore_errors=True)
sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtCore import QSettings, QTimer
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QDialog, QLabel, QScrollArea
OUT = sys.argv[3] if len(sys.argv) > 3 else None
RUNS = []
L.LibrariesDialog.start_check = lambda self: RUNS.append(1)      # statt einer Anfrage ins Internet nur zählen
sys.argv = [sys.argv[0]]


def ok(name, good, extra=""):
    """Ergebnis einer Prüfung ausgeben. name: Bezeichnung; good: bestanden; extra: Einzelheiten bei einem Fehler."""
    print(("ok   " if good else "FAIL ") + name, extra if not good else "", flush=True)


def st():
    """Frische Einstellungen."""
    return QSettings(*L.SETTINGS)


def go():
    """Läuft im gestarteten Programm, gut 3 s nach dem Start (dann wäre die Prüfung schon gelaufen)."""
    try:
        w = next(x for x in QApplication.topLevelWidgets() if isinstance(x, L.MainWindow))
        b = w._lib_ask
        ok("erster Start: Frage sichtbar und sperrt nicht", b is not None and b.isVisible() and not b.isModal())
        ok("ohne Antwort keine Anfrage", not RUNS and not st().contains("libs_auto"))
        w.stop_library_check()
        ok("Programmende ohne Antwort speichert nichts", w._lib_ask is None and not st().contains("libs_auto"))
        for lang in ("de", "en"):
            L.set_lang(lang)
            for answer in ("Nein, nicht prüfen", "Ja, wöchentlich prüfen", None):
                st().remove("libs_auto"); st().remove("libs_last"); RUNS.clear(); w.stop_library_check()
                w.ask_library_check()
                b = w._lib_ask
                ok(f"{lang}: Frage nennt Server und IP-Adresse", all(x in b.informativeText() for x in ("pypi.org", "nuget.org", "IP")))
                if OUT:
                    QTest.qWait(50); b.grab().save(f"{OUT}/frage_{lang}.png")
                if answer:
                    next(x for x in b.buttons() if x.text() == L.T(answer)).click()
                else:
                    b.close()
                QTest.qWait(50)
                yes = bool(answer) and answer.startswith("Ja")
                ok(f"{lang}: {answer or 'Fenster geschlossen'}", st().value("libs_auto", type=bool) == yes and len(RUNS) == yes, RUNS)
                w.stop_library_check(); RUNS.clear(); w.ask_library_check()
                ok(f"{lang}: danach keine zweite Frage", w._lib_ask is None)
                d = L.LibrariesDialog(w)
                ok(f"{lang}: Häkchen passt zur Antwort", d.auto.isChecked() == yes); d.deleteLater()
            texts = []

            def fake(dlg):
                """Info-Fenster nicht anzeigen, nur Texte merken."""
                texts.extend(x.text() for x in dlg.findChildren(QLabel))
                dlg.show(); QTest.qWait(50)
                area = dlg.findChild(QScrollArea)
                cut = area.widget().heightForWidth(area.viewport().width()) - area.widget().height()
                ok(f"{lang}: Info-Text nicht abgeschnitten", cut <= 0, cut)
                if OUT:
                    dlg.grab().save(f"{OUT}/info_{lang}.png")
                return 0
            old, QDialog.exec = QDialog.exec, fake
            w.show_about(); QDialog.exec = old
            ok(f"{lang}: Info-Fenster mit LGPL und Marken", any("LGPL" in x and L.T("Marken") + ":" in x for x in texts))
        root = Path(L.__file__).resolve().parent
        for name in ("NOTICE", "CHANGELOG.md", "README.md"):
            if (root / name).is_file():
                t = (root / name).read_text(encoding="utf-8")
                ok(f"{name}: kein alter Name", not any(x in t for x in L.OLD_APP_NAMES))
    except Exception:
        import traceback; traceback.print_exc()
    finally:
        sys.stdout.flush(); os._exit(0)


_show = L.MainWindow.show
L.MainWindow.show = lambda self: (_show(self), QTimer.singleShot(3600, go))
L.main()
