"""Kopieren/Ausschneiden/Einfügen mit echten Tastendrücken. Aufruf: python3 <Test> <Testkopie> new"""
import sys,os,shutil,faulthandler
faulthandler.dump_traceback_later(90,exit=True)
os.environ["QT_QPA_PLATFORM"]="offscreen"; sys.path.insert(0,sys.argv[1]); os.environ["XDG_CONFIG_HOME"]="/tmp/cfgstrg"; shutil.rmtree("/tmp/cfgstrg",ignore_errors=True)
import SketchAndSolder as L
from PySide6.QtCore import Qt,QPointF
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication
def ok(n,c): print(("ok   " if c else "FAIL ")+n)
app=QApplication([]);w=L.MainWindow();w.resize(1300,850);w.show();w.activateWindow();app.processEvents()
m=w.model;v=w.view;G=L.G;m.reset(39,27,100,70);v.refresh();v.fit()
def put(t,x,y):
    c=v.make_comp(next(e for e in L.LIB if e[2]==t),x,y,0);m.next_id+=1;m.components.append(c);m.commit();v.refresh();return c
P=lambda x,y:v.mapFromScene(QPointF(x*G,y*G))
def move(x,y): QTest.mouseMove(v.viewport(),P(x,y));app.processEvents()
def click(x,y): move(x,y);QTest.mouseClick(v.viewport(),Qt.LeftButton,Qt.NoModifier,P(x,y));app.processEvents()
def key(k,mod=Qt.ControlModifier): QTest.keyClick(app.focusWidget() or w,k,mod);app.processEvents()
pos=lambda:[(c["x"],c["y"]) for c in m.components]
put("cap",10,8);v.set_tool("select");click(10,8)
key(Qt.Key_C);move(20,15);key(Qt.Key_V);ok("Strg+V an der Mausposition",pos()==[(10,8),(20,15)])
key(Qt.Key_V);ok("Zweites Strg+V liegt nicht deckungsgleich",pos()[2:]==[(22,17)])
ok("Neue Namen",len({c["ref"] for c in m.components})==3);key(Qt.Key_Z);ok("Strg+Z",len(pos())==2)
click(20,15);key(Qt.Key_X);ok("Strg+X",pos()==[(10,8)]);key(Qt.Key_V);ok("Nach Strg+X an dieselbe Stelle",pos()==[(10,8),(20,15)])
click(10,8);key(Qt.Key_C);key(Qt.Key_V);ok("Maus noch auf dem Original: versetzt",pos()[-1]==(12,10))
# Platinenecke: bleibt auf der Platine
move(38,26);key(Qt.Key_V);key(Qt.Key_V);ok("In der Ecke auf der Platine, nicht gestapelt",len(set(pos()))==len(pos()) and all(0<=x<39 and 0<=y<27 for c in m.components for x,y in L.comp_pins(c)))
# Gruppe mit Draht
m.reset(39,27,100,70);v.sels=[];put("cap",5,5);put("cap",5,8);m.wires.append({"a":[5,5],"b":[5,8],"color":"#e63946","layer":"top"});m.commit();v.refresh()
move(15,5);key(Qt.Key_A);key(Qt.Key_G);key(Qt.Key_C);key(Qt.Key_V)
ok("Gruppe mit Draht",len(m.components)==4 and m.wires[-1]["a"]==[15,5] and m.wires[-1]["g"]!=m.wires[0]["g"])
# Kontextmenü wie bisher
mn=None;a=len(m.components);v.cur=(25,5);v.paste((25,5));ok("Einfügen mit Ziel (Kontextmenü)",len(m.components)==a+2 and pos()[-2]==(25,5))
os._exit(0)
