"""Umbenennungen SolderBench -> SolderCraft (v2026-12-28a) -> SketchAndSolder (v2026-12-29a): Einstellungen, alte Sicherungen, alte Projekte, Aufdruck, Dateien.
Aufruf: python3 t400.py <Testkopie> new"""
import json, os, re, sys, tempfile, zipfile
from pathlib import Path
os.environ["QT_QPA_PLATFORM"] = "offscreen"
APP = Path(sys.argv[1]); sys.path.insert(0, str(APP))
DATA = Path(tempfile.mkdtemp(prefix="sb_t400_")); os.environ["XDG_DATA_HOME"] = str(DATA)
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
def ok(name, cond, info=""): print("ok  " if cond else "FAIL", name, "" if cond else info)
app = QApplication([]); L.set_lang("de"); L.init_library()
ok("Name", L.APP_NAME == "SketchAndSolder")
ok("Einstellungen bleiben am alten Ort", L.SETTINGS == ("Lochraster", "Lochraster-Editor"), L.SETTINGS)
# Automatische Sicherungen: neuer und alter Ordner, neues und altes Format; Fremdes bleibt draußen
root = Path(L.QStandardPaths.writableLocation(L.QStandardPaths.GenericDataLocation)); L.autosave_dir = lambda: root / "SketchAndSolder" / "autosave"
if DATA in root.parents or root == DATA:
    ok("Ohne Ordner keine Sicherung", L.orphaned_autosaves() == [])
    for folder, name, fmt, time in (("SolderBench", "alt", "solderbench-autosave", "2026-12-27T10:00:00"), ("SolderCraft", "mittel", "soldercraft-autosave", "2026-12-28T10:00:00"), ("SketchAndSolder", "neu", "sketchandsolder-autosave", "2026-12-29T10:00:00"),
                                    ("SketchAndSolder", "fremd", "anderes", "2026-12-28T11:00:00")):
        d = root / folder / "autosave"; d.mkdir(parents=True, exist_ok=True)
        (d / f"{name}.json").write_text(json.dumps({"format": fmt, "project": "{}", "time": time}), encoding="utf-8")
    ok("Alte und neue Sicherung gefunden, neueste zuerst", [f.stem for f, _d, _l in L.orphaned_autosaves()] == ["neu", "mittel", "alt"])
else:
    print("     Sicherungsordner lässt sich hier nicht umlenken, übersprungen")
# Aufdruck: jedes Zeichen vorhanden, kein alter Name in der Bibliothek
ok("Zeichen für den Aufdruck", set("www.sketchandsolder.de") <= set(L.STROKES), set("www.sketchandsolder.de") - set(L.STROKES))
prints = {x["text"] for d in L.DEFS.values() for x in d.get("shapes", ()) if x.get("shape") == "print"}
ok("Aufdruck Webadresse", "www.sketchandsolder.de" in prints and not {"SolderCraft", "SolderBench"} & prints, prints)
ok("Alter Name nicht in Bibliothek und Texten", not [f.name for n in ("library", "languages") for f in (APP / n).glob("*.json") if re.search("solderbench|soldercraft", f.read_text(encoding="utf-8"), re.I)])
bad = [f"{z.name}/{n}" for z in (APP / "gerber").glob("*.zip") for n in zipfile.ZipFile(z).namelist() if re.search(b"solderbench|soldercraft", zipfile.ZipFile(z).read(n), re.I)]
ok("Fertige Gerber-Dateien ohne alten Namen", not bad, bad[:5])
# Ein Projekt mit Bauteilen aus der Zeit davor: Kennungen unverändert
m = L.Model(); f = next((APP / "examples").glob("power_supply_5v.lrp")); m.load_str(f.read_text(encoding="utf-8"))
ok("Altes Projekt öffnet", len(m.components) > 5 and all(c["type"] in L.DEFS for c in m.components))
ok("Kennungen der Klebeplatinen unverändert", {"carrier_dip8", "carrier_dip40_wide", "carrier_sop8", "tube_pad_noval"} <= set(L.DEFS))
ok("Aufdruck hoch genug für AISLER und PCBWay (0,8 mm)", all(x["size"] * L.PITCH_MM >= 0.8 for d in L.DEFS.values() for x in d.get("shapes", ()) if x.get("shape") == "print"))
src = (APP / "SketchAndSolder.py").read_text(encoding="utf-8")
rest = [ln for ln in src.splitlines() if re.search("solderbench|soldercraft", ln, re.I) and not re.search("OLD_APP_NAMES|bis 2026-12-27w|solderbench-autosave", ln)]
ok("Alter Name nur, wo er gebraucht wird", not rest, rest)
sys.stdout.flush(); os._exit(0)
