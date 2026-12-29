"""Ordner gerber/: vollständig, passend zur Bibliothek, im README genannt. Aufruf: python3 t291.py <Testkopie> new"""
import sys, os, re, zipfile, shutil
from pathlib import Path
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt291"); shutil.rmtree("/tmp/cfgt291", ignore_errors=True); sys.path[:0] = [sys.argv[1], str(Path(__file__).resolve().parent.parent)]
import SketchAndSolder as L, gen_gerber
from PySide6.QtWidgets import QApplication
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
app = QApplication([]); L.init_library(); G = Path(sys.argv[1]) / "gerber"; jobs = gen_gerber.jobs(L); tmp = Path("/tmp/t291"); tmp.mkdir(exist_ok=True)
ok("50 Datensätze, jede Größe auch im Nutzen", {p.name for p in G.glob("*.zip")} == set(jobs) and len(jobs) == 50 and {"carrier_" + c for p in gen_gerber.IC_PANELS.values() for c in p[0]} == {d["id"] for ds in L.carrier_types().values() for d in ds}, sorted(p.name for p in G.glob("*.zip")))
def read(p): z = zipfile.ZipFile(p); return {n: re.sub(rb"%TF.GenerationSoftware.*", b"", z.read(n)) for n in z.namelist()}      # Versionsnummer zählt nicht
for name, panel in jobs.items():
    L.write_carrier_zip(tmp / name, panel); ok(f"{name}: wie aus der Bibliothek", (G / name).is_file() and len(read(G / name)) == (9 if name.startswith("tube") else 7) and read(G / name) == read(tmp / name), "python dev/gen_gerber.py ausführen")
for name, q in jobs.items(): z = zipfile.ZipFile(G / name); edge = z.read(next(n for n in z.namelist() if n.endswith("Edge_Cuts.gm1"))); ok(f"{name}: Umrisslage", edge.count(b"D02*") - sum(h[3] > 5.6 for h in q["npth"]) == 1 if "panel" not in name or "_saw" in name else edge.count(b"D02*") > 5, edge.count(b"D02*"))
text = (G / "README.md").read_text(encoding="utf-8")
for name, q in jobs.items(): s = f"{q['w']:.2f} × {q['h']:.2f} mm"; ok(f"{name}: Nutzen lassen sich ritzen, höchstens 100 mm", "panel" not in name or 75 <= min(q["w"], q["h"]) and max(q["w"], q["h"]) <= 100, s); ok(f"{name}: im README mit Maßen", text.count(name) == 2 and all(re.search(re.escape(name) + r" \| " + re.escape(t), text) for t in (s, s.replace(".", ","))))
os._exit(0)
