"""Letzte Aktionen im Fehlerbericht. Aufruf: python3 <Test> <Testkopie> new"""
import sys,os,shutil,faulthandler
faulthandler.dump_traceback_later(60,exit=True); D="/tmp/cfglog"; shutil.rmtree(D,ignore_errors=True)
os.environ.update(QT_QPA_PLATFORM="offscreen",XDG_CONFIG_HOME=D+"/c",XDG_DATA_HOME=D+"/d"); sys.path.insert(0,sys.argv[1])
import SketchAndSolder as L
from PySide6.QtCore import Qt,QPointF
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication
OUT=sys.argv[3] if len(sys.argv)>3 else "/tmp/t_log"; os.makedirs(OUT,exist_ok=True)
def ok(n,c): print(("ok   " if c else "FAIL ")+n,flush=True)
app=QApplication([]); w=L.MainWindow(); w.resize(1300,850); w.show(); w.activateWindow(); app.processEvents()
m=w.model; v=w.view; G=L.G; m.reset(39,27,100,70); v.refresh(); v.fit(); P=lambda x,y:v.mapFromScene(QPointF(x*G,y*G)); vp=v.viewport()
def click(x,y,b=Qt.LeftButton): QTest.mouseMove(vp,P(x,y)); QTest.mouseClick(vp,b,Qt.NoModifier,P(x,y)); app.processEvents()
def report(msg="x"):
    try: raise ValueError(msg)
    except ValueError: return L.error_report(*sys.exc_info())
A=lambda:[a[1] for a in L._actions]; L._actions.clear()
ok("Ohne Aktionen keine Liste","Letzte Aktionen" not in report())
v.set_template(next(i for i,e in enumerate(L.LIB) if e[2]=="cap")); click(9,7); ok("Setzen mit Bauteilart und Loch",A()==["Klick auf Loch (10, 8), Werkzeug Setzen (cap)"])
w.tool_acts["select"].trigger(); click(9,7); QTest.mousePress(vp,Qt.LeftButton,Qt.NoModifier,P(9,7)); QTest.mouseMove(vp,P(12,7)); QTest.mouseRelease(vp,Qt.LeftButton,Qt.NoModifier,P(12,7)); ok("Werkzeug und Ziehen",A()[1]=="Auswahl" and A()[-1]=="Gezogen bis Loch (13, 8)")
QTest.keyClick(v,Qt.Key_C,Qt.ControlModifier); QTest.keyClick(v,Qt.Key_V,Qt.ControlModifier); ok("Strg+C und Strg+V",A()[-2:]==["Kopieren","Einfügen"])
for _ in range(3): QTest.keyClick(v,Qt.Key_Right)
ok("Wiederholungen gezählt",L._actions[-1][2]==3 and "(3×)" in L.action_lines()[-1] and A()[-1].startswith("Taste "))
mn=v.context_menu(); a=next(a for a in mn.actions() if a.text().startswith("Drehen 90")); a.trigger(); ok("Kontextmenü",A()[-1]=="Kontextmenü: Drehen 90° rechts")
w.val_edit.setText("GEHEIM"); w.apply_props(); ok("Eigenschaft ohne Wert",A()[-1]=="Eigenschaft geändert: Bezeichnung / Wert")
c=v.make_comp(next(e for e in L.LIB if e[2]==L.CONN_ID),20,20,0,value="GEHEIM"); m.next_id+=1; m.components.append(c); m.commit(); v.refresh(); v.sels=[("c",c["id"])]; v.cur=(20,20)
fa=next(a for a in v.context_menu().actions() if "GEHEIM" in a.text()); fa.trigger(); ok("Pin ohne Projektangaben",A()[-1]=="Kontextmenü: Pin absichtlich frei")
# Aktion, die selbst scheitert, steht schon im Bericht
got=[]; sys.excepthook=lambda *e:got.append(L.error_report(*e)); x=w._act("&Testaktion …\tStrg+9",lambda *_:1/0); x.trigger(); sys.excepthook=sys.__excepthook__
r=got[0]; print("\n".join("      "+z for z in r.splitlines()[:20])); ok("Scheiternde Aktion steht als letzte",r.index("Testaktion")<r.index("Traceback") and A()[-1]=="Testaktion"); ok("Keine Projektinhalte","GEHEIM" not in "\n".join(A()))
for i in range(40): L.log_action(f"a{i}")
ok("Höchstens 15",len(L._actions)==15 and A()[-1]=="a39")
L.set_lang("en"); w2=L.MainWindow(m); L._actions.clear(); w2.view.set_tool("wire"); w2.show(); w2.view.fit(); app.processEvents(); QTest.mouseClick(w2.view.viewport(),Qt.LeftButton,Qt.NoModifier,w2.view.mapFromScene(QPointF(4*G,4*G)))
t=report(); ok("Englisch","Last actions (most recent last):" in t and "Click on hole (5, 5), tool Wire (top)" in t or print(t))
L.set_lang("de"); L._actions.clear()
for q in ("Klick auf Loch (10, 8), Werkzeug Setzen (cap)","Auswahl","Kopieren","Einfügen"): L.log_action(q)
from PySide6.QtCore import QTimer
def shot(): d=next(x for x in app.topLevelWidgets() if x.objectName()=="error_dialog"); d.grab().save(OUT+"/meldung.png"); d.reject()
QTimer.singleShot(200,shot); L.show_error_dialog(report("Beispiel"),True); os._exit(0)
