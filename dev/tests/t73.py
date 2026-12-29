import sys, os, json, zipfile
os.environ["QT_QPA_PLATFORM"]="offscreen"; sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
app = QApplication([])
open("/tmp/x_test.pdf","wb").write(b"%PDF xx")
tid = [t for t in L.DEFS if not L.is_generic(t) and L.category_of(t) == "Relays"][0]
ref = L.copy_datasheet("/tmp/x_test.pdf", L.category_of(tid)); print("kopiert:", ref, L.datasheet_url(ref)[1])
L.add_datasheet(tid, ref); L.init_library()
print("zugeordnet:", L.DEFS[tid].get("datasheet"))
gen = [t for t in L.DEFS if L.is_generic(t) and L.category_of(t) == "Transistors and FETs" and t not in L.BUILTIN_IDS][0]
nid = L.create_own_type(gen, {k: s["default"] for k, s in L.DEFS[gen]["params"].items()}, "TO-xx", "TESTTYP", ref)
L.init_library(); print("eigener Typ:", nid, L.is_own_type(nid), L.category_of(nid), L.DEFS[nid]["category"])
print(L.export_user_data("/tmp/own.zip"), sorted(zipfile.ZipFile("/tmp/own.zip").namelist()))
# alte Sicherung (deutsche Namen, PDF ohne Unterordner)
with zipfile.ZipFile("/tmp/own_old.zip","w") as z:
    z.writestr("library/eigene_typen.json", json.dumps([{"id":"alt_x","name":"ALT, TO-92","prefix":"T","category":"Transistoren und FETs","pins":[[0,0]],"shapes":[]}]))
    z.writestr("library/eigene_datenblaetter.json", json.dumps({"zuordnungen":{tid:["datasheets/alt.pdf"]}}))
    z.writestr("datasheets/alt.pdf", b"%PDF alt")
print(L.import_user_data("/tmp/own_old.zip")); L.init_library()
print("alt importiert:", "alt_x" in L.DEFS, L.category_of("alt_x"), L.DEFS[tid].get("datasheet"), [L.datasheet_url(r)[1] for r in L._ds_list(L.DEFS[tid].get("datasheet"))])
os._exit(0)
