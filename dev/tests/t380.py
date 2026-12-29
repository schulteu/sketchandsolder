"""Sprachdateien in languages/: Hashcodes, fehlende und veränderte Dateien, CRLF, Meldung, Werkzeug gen_languages.py.
Aufruf: python3 t380.py <Testkopie> new [Bildordner]"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

APP = Path(sys.argv[1])
DEV = Path(__file__).resolve().parent.parent
SHOTS = sys.argv[3] if len(sys.argv) > 3 else ""


def ok(name, cond, extra=""):
    """Ergebnis einer Prüfung ausgeben. name: Beschreibung; cond: bestanden ja/nein; extra: Zusatz bei Fehler."""
    print(("ok   " if cond else "FAIL ") + name, "" if cond else extra, flush=True)


# Startet das echte main() mit gespeicherter Sprache argv[2] und druckt am Ende von startup() den Zustand als JSON.
RUN = r'''
import json, os, sys
os.environ["QT_QPA_PLATFORM"] = "offscreen"
sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QMessageBox
QSettings(*L.SETTINGS).setValue("lang", sys.argv[2])
said = []
QMessageBox.warning = staticmethod(lambda *a: said.append(a[2]))
def done(w):
    if len(sys.argv) > 3:
        b = QMessageBox(QMessageBox.Warning, "Sprachdateien / Language files", L.lang_message(), QMessageBox.Ok, w); b.show(); L.QApplication.processEvents(); b.grab().save(sys.argv[3])
    r = {"lang": L.LANG, "said": list(said), "menu": w.menuBar().actions()[0].text(), "saved": QSettings(*L.SETTINGS).value("lang")}
    said.clear(); w.lang_acts["en"].setChecked(True)
    if not L.EN:
        w.switch_language("en")
        r["refused"] = len(said) == 1 and L.LANG == "de" and w.lang_acts["de"].isChecked() and QSettings(*L.SETTINGS).value("lang") == sys.argv[2]
    said.clear(); w.show_manual("print"); m = getattr(w, "_manual", None)
    r["manual"] = m.topics["print"][0] if m else None
    r["manual_said"] = len(said)
    print("RESULT" + json.dumps(r), flush=True)
    os._exit(0)
L.MainWindow.open_last_project = done
L.main()
'''


def start(job):
    """Programm in einer veränderten Kopie starten. job: (Name, gespeicherte Sprache, Funktion(Ordner languages/)).
    Rückgabe: (Name, Ergebnis als dict oder Ausgabe als str bei Absturz)."""
    name, lang, change = job
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        app, home = Path(tmp, "app"), Path(tmp, "home")
        shutil.copytree(APP, app, ignore=shutil.ignore_patterns("gerber", "examples", "__pycache__"))
        home.mkdir()
        change(app / "languages")
        Path(tmp, "run.py").write_text(RUN, encoding="utf-8")
        env = dict(os.environ, HOME=str(home), XDG_CONFIG_HOME=str(home / ".config"), XDG_DATA_HOME=str(home / ".local"))
        shot = [str(Path(SHOTS, f"{name}.png"))] if SHOTS else []
        p = subprocess.run([sys.executable, str(Path(tmp, "run.py")), str(app), lang, *shot], env=env, capture_output=True, text=True, encoding="utf-8", timeout=90)
        line = next((x for x in p.stdout.splitlines() if x.startswith("RESULT")), None)
        return name, json.loads(line[6:]) if line else p.stdout[-500:] + p.stderr[-1500:]


def edit(name, old, new):
    """Liefert eine Funktion, die in der Sprachdatei name die Bytes old durch new ersetzt."""
    def run(folder):
        raw = (folder / name).read_bytes()
        assert old in raw, (name, old)
        (folder / name).write_bytes(raw.replace(old, new))
    return run


JOBS = (("unveraendert", "en", lambda f: None),
        ("crlf", "en", lambda f: [edit(n, b"\n", b"\r\n")(f) for n in ("en.json", "manual_de.json", "manual_en.json")]),
        ("en_veraendert", "en", edit("en.json", b"python.org", b"example.org")),
        ("en_fehlt_deutsch", "de", lambda f: (f / "en.json").unlink()),
        ("en_kaputt", "en", lambda f: (f / "en.json").write_bytes(b"\xff{")),
        ("handbuch_de_fehlt", "de", lambda f: (f / "manual_de.json").unlink()),
        ("handbuch_en_veraendert", "en", edit("manual_en.json", b"solder", b"glue")),
        ("ordner_fehlt", "en", shutil.rmtree))
with ThreadPoolExecutor(4) as pool:
    res = dict(pool.map(start, JOBS))
for name, r in res.items():
    ok(f"{name}: Programm startet", isinstance(r, dict), r)
res = {k: v if isinstance(v, dict) else dict.fromkeys(("lang", "menu", "saved", "manual", "manual_said", "refused"), "-") | {"said": ["-"]} for k, v in res.items()}
for name in ("unveraendert", "crlf"):
    r = res[name]
    ok(f"{name}: englisch, ohne Meldung", r["lang"] == "en" and not r["said"] and "Print" in r["manual"], r)
for name in ("en_veraendert", "en_kaputt"):
    r = res[name]
    ok(f"{name}: deutsch mit einer Meldung in beiden Sprachen", r["lang"] == "de" and r["menu"] == "&Datei" and len(r["said"]) == 1
       and "languages/en.json: verändert" in r["said"][0] and "languages/en.json: modified" in r["said"][0], r)
    ok(f"{name}: Umschalten abgelehnt, Einstellung bleibt", r["refused"] is True and r["saved"] == "en", r)
r = res["en_fehlt_deutsch"]
ok("en.json fehlt, deutsch eingestellt: Meldung", len(r["said"]) == 1 and "languages/en.json: fehlt" in r["said"][0] and "missing" in r["said"][0] and "Handbuch" not in r["said"][0], r)
r = res["handbuch_de_fehlt"]
ok("Handbuch deutsch fehlt: englischer Text, Meldung", r["lang"] == "de" and "Print" in r["manual"] and "nur auf Englisch" in r["said"][0], r)
r = res["handbuch_en_veraendert"]
ok("Handbuch englisch verändert: Oberfläche englisch, Handbuch deutsch", r["lang"] == "en" and "ruck" in r["manual"] and "only available in German" in r["said"][0], r)
r = res["ordner_fehlt"]
ok("Ordner fehlt: deutsch, alle drei Dateien genannt, F1 zeigt die Meldung", r["lang"] == "de" and r["said"][0].count(": fehlt") == 3
   and "nicht verfügbar" in r["said"][0] and r["manual"] is None and r["manual_said"] == 1, r)

# Werkzeug dev/gen_languages.py an einer eigenen Kopie
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    tmp = Path(tmp)
    (tmp / "dev").mkdir()
    shutil.copy2(DEV / "gen_languages.py", tmp / "dev")
    shutil.copy2(APP / "SketchAndSolder.py", tmp)
    shutil.copytree(APP / "languages", tmp / "languages")
    en, src = tmp / "languages/en.json", tmp / "SketchAndSolder.py"

    def tool(*args):
        """gen_languages.py mit args starten. Rückgabe: (Rückgabewert, Ausgabe)."""
        p = subprocess.run([sys.executable, str(tmp / "dev/gen_languages.py"), *args], capture_output=True, text=True, encoding="utf-8", timeout=60)
        return p.returncode, p.stdout + p.stderr

    r = tool("--check")
    ok("Hashcodes passen zu den Sprachdateien, alles übersetzt", r[0] == 0, r[1])
    good, before = en.read_bytes(), src.read_bytes()
    en.write_bytes(good.replace(b'"Library"', b'"Libraries"'))
    r = tool("--check")
    ok("--check merkt eine Änderung und schreibt nichts", r[0] == 1 and "gen_languages.py" in r[1] and src.read_bytes() == before, r)
    ok("Eintragen, danach passt es", tool()[0] == 0 and src.read_bytes() != before and tool("--check")[0] == 0)
    ok("zurück: Programm wieder wie vorher", en.write_bytes(good) and tool()[0] == 0 and src.read_bytes() == before)
    line = next(x for x in good.split(b"\n") if b'"Kopieren": ' in x)
    for what, raw, want in (("doppelter Text", good.replace(line, line + b"\n" + line), "doppelter Eintrag"),
                            ("fehlende Übersetzung", good.replace(line + b"\n", b""), "nicht übersetzt: Kopieren"),
                            ("falscher Platzhalter", good.replace(b"{n} topics", b"{m} topics"), "andere Platzhalter")):
        en.write_bytes(raw)
        r = tool()
        ok(f"{what} wird abgelehnt, Programm unverändert", r[0] == 1 and want in r[1] and src.read_bytes() == before, r)
