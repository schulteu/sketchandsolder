"""Knopf „Hilfe“ (und F1) in allen Rechnern öffnet das passende Handbuchthema, DE/EN. Aufruf: python3 t214.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, faulthandler
faulthandler.dump_traceback_later(110, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt214"); shutil.rmtree("/tmp/cfgt214", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QDialog
from PySide6.QtTest import QTest
from PySide6.QtCore import Qt, QTimer
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a)); OUT = sys.argv[3] if len(sys.argv) > 3 else None
app = QApplication([]); L.init_library()
WANT = dict(ToroidDialog="coils", AirCoilDialog="coils", LCDialog="resonance", TrimmerDialog="resonance", LowpassDialog="filters", DiplexDialog="filters", DTCDialog="filters", BandfilterDialog="filters",
            ZverevDialog="zverev", LM317Dialog="lm317", CrystalDialog="crystal", MatchDialog="matching", FabDialog="fab", CarrierDialog="carrier", AntennaDialog="antenna", OscDialog="oscillator", AmpDialog="amplifier", ChokeDialog="choke", MixerDialog="mixer", AttDialog="attenuator")
ok("jeder Rechner mit Zurücksetzen hat Hilfe", open(L.__file__, encoding="utf-8").read().count("add_reset_button(self, bb)") == len(WANT))
for lang in ("de", "en"):
    L.QSettings(*L.SETTINGS).clear(); L.set_lang(lang); w = L.MainWindow(); w.resize(1200, 800); w.show(); tid = {t for t, *_ in L.manual_topics()}
    for cls, topic in WANT.items():
        z = getattr(L, cls)(w); z.show(); z.activateWindow(); QTest.qWait(30); m0 = getattr(w, "_manual", None)
        if m0: m0.show_topic("start"); m0.hide()
        z.help_btn.click(); a = w._manual.current; vis = w._manual.isVisible(); w._manual.show_topic("start"); w._manual.hide(); z.activateWindow(); QTest.qWait(30)
        QTest.keyClick(z, Qt.Key_F1); QTest.qWait(150); b = w._manual.current
        ok(f"{lang} {cls}: {topic}", topic in tid and a == topic and vis and b == topic and w._manual.isVisible() and z.isVisible() and z.help_btn.text() == ("Hilfe" if lang == "de" else "Help"), (a, vis, b, z.help_btn.text())); print("      Breite", z.width(), z.minimumSizeHint().width())
        if OUT and lang == "de" and cls in ("LowpassDialog", "ZverevDialog"): z.grab().save(f"{OUT}/{cls}.png")
        z.close()
    for cls in ("FabDialog", "CarrierDialog"):              # werden modal geöffnet: Handbuch muss trotzdem bedienbar sein
        z = getattr(L, cls)(w); got = []
        def step():
            z.help_btn.click(); QTest.qWait(100); m = z._manual; got.append(m.current); it = m.items["start"]; m.tree.scrollToItem(it); QTest.qWait(30)
            pt = m.tree.viewport().mapTo(m, m.tree.visualItemRect(it).center()); QTest.mouseClick(m.windowHandle(), Qt.LeftButton, Qt.NoModifier, pt); QTest.qWait(50); got.append(m.current); z.reject()
        QTimer.singleShot(100, step); z.exec(); ok(f"{lang} {cls} modal: Handbuch bedienbar", got == [WANT[cls], "start"] and not z._manual.isVisible(), got)
    w._manual.show_topic("start"); w._manual.hide(); w.activateWindow(); QTest.qWait(30); QTest.keyClick(w, Qt.Key_F1); QTest.qWait(50); ok(lang + ": F1 im Hauptfenster behält das Thema", w._manual.isVisible() and w._manual.current == "start")
ok("ohne Hauptfenster ausgegraut", not L.LCDialog().help_btn.isEnabled())
ok("keine Fehler", not errs); os._exit(0)
