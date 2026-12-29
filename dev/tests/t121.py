"""Unerwartete Programmfehler: Meldung und error_log.txt. Aufruf: python3 <Test> <Testkopie> new [Ausgabeordner]"""
import sys,os,shutil,faulthandler,subprocess
faulthandler.dump_traceback_later(60,exit=True)
D="/tmp/cfgerr"; shutil.rmtree(D,ignore_errors=True)
os.environ.update(QT_QPA_PLATFORM="offscreen",XDG_CONFIG_HOME=D+"/c",XDG_DATA_HOME=D+"/d"); sys.path.insert(0,sys.argv[1])
import SketchAndSolder as L
from PySide6.QtCore import QEventLoop
from PySide6.QtCore import Qt,QTimer,QPointF,QSettings
from PySide6.QtGui import QMouseEvent as L_ev
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication,QPushButton,QLabel,QMessageBox,QDialog
OUT=sys.argv[3] if len(sys.argv)>3 else "/tmp/t_err"; os.makedirs(OUT,exist_ok=True)
def ok(n,c): print(("ok   " if c else "FAIL ")+n,flush=True)
if len(sys.argv)>4:                                    # Unterprozess: Fehler beim Start bzw. laufendes Programm
    old=L.show_error_dialog; L.show_error_dialog=lambda *a,**k:print("START",k,flush=True)
    L.MainWindow=lambda:1/0; sys.argv=["x"]; L.main()
log=L.error_log_path(); sys.stderr=None                # wie unter pythonw
opened=[]; L.open_error_log=lambda:opened.append(1); seen=[]
def dialogs(): return [x for x in QApplication.topLevelWidgets() if x.objectName()=="error_dialog" and x.isVisible()]
def wait(ms=60):                                       # QTest.qWait reicht Fehler an den Aufrufer weiter, die echte Ereignisschleife nicht
    lp=QEventLoop(); QTimer.singleShot(ms,lp.quit); lp.exec()
def grab_and_close():
    d=dialogs(); 
    if not d: return QTimer.singleShot(50,grab_and_close)
    d=d[0]; seen.append(d.findChild(QLabel).text()); d.grab().save(f"{OUT}/meldung_{L.LANG}.png")
    b={x.text().replace("&",""):x for x in d.findChildren(QPushButton)}; seen.append(list(b))
    next(v for k,v in b.items() if k in("Bericht kopieren","Copy report")).click(); next(v for k,v in b.items() if k in("Protokoll öffnen","Open log")).click(); d.reject()
def boom(msg="kaputt"): raise ValueError(msg)
def go():
    w=next(x for x in QApplication.topLevelWidgets() if isinstance(x,L.MainWindow)); v=w.view
    ok("Ohne Fehler keine Protokolldatei",not log.exists()); info=[]
    q=QMessageBox.information; QMessageBox.information=lambda *a:info.append(a[2]); w.show_error_log(); QMessageBox.information=q; ok("Menü ohne Protokoll: Hinweis",len(info)==1 and not opened)
    a=w._act("x",lambda *_:boom()); QTimer.singleShot(0,grab_and_close); a.trigger(); wait(400)
    t=log.read_text(encoding="utf-8"); ok("Menüaktion: Meldung und Protokoll",len(seen)==2 and "ValueError: kaputt" in t and L.VERSION in t)
    ok("Kopieren und Öffnen",QApplication.clipboard().text() in t and "ValueError" in QApplication.clipboard().text() and opened==[1]); w.show_error_log(); ok("Menü öffnet Protokoll",opened==[1,1])
    ok("Kein Benutzerordner im Bericht",str(L.Path.home())+"/" not in t)
    a.trigger(); wait(); ok("Wiederholung: nur Statusleiste",not dialogs() and "erneut" in w.statusBar().currentMessage())
    for _ in range(20): a.trigger()
    wait(); ok("Protokoll läuft nicht voll",log.read_text(encoding="utf-8").count("ValueError: kaputt")==5)
    f=v.mouseMoveEvent; type(v).mouseMoveEvent,orig=(lambda s,e:{}["maus"]),type(v).mouseMoveEvent; seen.clear()
    c=QPointF(v.viewport().rect().center()); post=lambda ty,bt,bs:QApplication.postEvent(v.viewport(),L_ev(ty,c,v.viewport().mapToGlobal(c),bt,bs,Qt.NoModifier))
    from PySide6.QtCore import QEvent
    mb=QApplication.mouseButtons; QApplication.mouseButtons=staticmethod(lambda:Qt.LeftButton)          # Taste gilt als gedrückt
    for _ in range(3): post(QEvent.MouseMove,Qt.NoButton,Qt.LeftButton)
    wait(400); held=not dialogs(); QApplication.mouseButtons=mb; type(v).mouseMoveEvent=orig; QTimer.singleShot(0,grab_and_close); wait(700); ok("Mausereignis: Meldung nach dem Loslassen",held and len(seen)==2 and "KeyError: 'maus'" in log.read_text(encoding="utf-8"))
    bad.append(1); seen.clear(); v.resetCachedContent(); v.viewport().update(); QTimer.singleShot(0,grab_and_close); wait(400); bad.clear(); v.viewport().update(); ok("Fehler beim Zeichnen",len(seen)==2 and "zeichnen" in log.read_text(encoding="utf-8"))
    L.set_lang("en"); seen.clear(); QTimer.singleShot(0,grab_and_close); QTimer.singleShot(0,lambda:(_ for _ in ()).throw(RuntimeError("english"))); wait(400); L.set_lang("de")
    ok("Englisch",len(seen)==2 and "unexpected error" in seen[0] and "Protokoll" not in "".join(seen[1])+seen[0]); print("     ",seen[1:])
    p=type(w).paint_print; type(w).paint_print=lambda *a:boom("druck"); seen.clear(); QTimer.singleShot(0,grab_and_close); w._safe_paint(None,None); wait(400); type(w).paint_print=p; ok("Druckfehler im Protokoll",len(seen)==2 and "ValueError: druck" in log.read_text(encoding="utf-8"))
    log.write_text("alt\n"*200000,encoding="utf-8"); L.write_error_log("NEU\n"); ok("Große Datei wird gekürzt",log.stat().st_size<300000 and log.read_text(encoding="utf-8").endswith("NEU\n"))
    r=L.error_log_path; L.error_log_path=lambda:L.Path("/proc/nix/x.txt"); ok("Nicht beschreibbar: kein Folgefehler",L.write_error_log("x") is False); L.error_log_path=r
    th=L.threading.Thread(target=lambda:boom("thread")); th.start(); th.join(); wait(); ok("Fehler im Thread nur im Protokoll","ValueError: thread" in log.read_text(encoding="utf-8") and not dialogs())
    p=subprocess.run([sys.executable,os.path.abspath(__file__),sys.argv_[1],"new",OUT,"sub"],capture_output=True,text=True); ok("Fehler beim Start wird gemeldet","START {'starting': True}" in p.stdout and "ZeroDivisionError" in p.stderr)
    os._exit(0)
def safe():
    try: go()
    except BaseException as e: import traceback; print("FAIL Testfehler",traceback.format_exc(),flush=True); os._exit(1)
sys.argv_=sys.argv[:]; sys.argv=["SketchAndSolder.py"]; os.environ["PYTHONPATH"]=""
QTimer.singleShot(500,safe) if QApplication.instance() else None
bad=[]; _p=L.BoardScene.drawBackground              # vor dem ersten Fenster ersetzen, PySide merkt sich die Methode
L.BoardScene.drawBackground=lambda *a:boom('zeichnen') if bad else _p(*a)
_s=L.MainWindow.show
def show(self): _s(self); QTimer.singleShot(500,safe)
L.MainWindow.show=show; L.main()
