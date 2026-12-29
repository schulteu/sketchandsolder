import sys, os, json
os.environ["QT_QPA_PLATFORM"]="offscreen"; sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QTreeWidgetItemIterator
app = QApplication([]); print("errors:", L.LIB_ERRORS)
w = L.MainWindow(); w.show(); v = w.view; m = w.model; w.lib.expandAll()
it = QTreeWidgetItemIterator(w.lib); out = []
while it.value(): out.append(it.value().text(0)); it += 1
i = [k for k, s in enumerate(out) if s.startswith("Widerst")][0]; print(out[i:i + 22])
old = {"version": 3, "cols": 40, "rows": 12, "components": [{"id":1,"name":"Zementwiderstand 5 W (SQP)","prefix":"R","type":"zementwiderstand_5_w_sqp","ref":"R1","value":"2R2","x":2,"y":4,"rot":0,"mir":False,"p":{"span":11}}], "wires": [], "next_id": 2}
m.load_file(json.dumps(old)); print("old ok:", L.comp_pins(m.components[0]), L.DEFS[m.components[0]["type"]]["name"])
m.reset(40, 14, 105, 38)
ts = [t for t in L.LIB if "stehend" in t[0] and "Zement" in t[0]]
for k, t in enumerate(ts):
    c = v.make_comp(t, 3 + k * 9, 5, 0); c["value"] = "4R7"; m.components.append(c); m.next_id += 1
    if not m.pins_inside(c): print("OUT", t[0])
v.commit(); v.fit(); app.processEvents(); w.grab().save("/tmp/zs.png")
os._exit(0)
