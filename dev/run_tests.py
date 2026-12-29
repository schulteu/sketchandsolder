"""Startet alle Regressionstests von SketchAndSolder und meldet Fehler wirklich als Fehler.
Runs all SketchAndSolder regression tests and really reports failures as failures.

Warum nötig: Die einzelnen Testskripte (tests/tNN.py) beenden sich mit os._exit(0), auch wenn eine
Prüfung fehlschlägt. Dieses Skript liest deshalb ihre Ausgabe und wertet als Fehler:
  - eine Zeile, die mit "FAIL" beginnt        - "Traceback" oder eine Qt-Meldung "QFatal"
  - einen Rückgabewert ungleich 0             - Zeitüberschreitung
Jeder Test bekommt eine frische Kopie des Programms und ein eigenes Heimatverzeichnis, damit weder
der Arbeitsordner noch die Einstellungen des Anwenders verändert werden.

Beispiele: Die Tests benutzen nur die feste Vorlage in dev/tests/data/examples/, nie den Ordner examples/. Dort darf der
Anwender also beliebig Beispiele ablegen, ändern oder löschen. Nach allen Tests wird jedes echte Beispiel einmal geöffnet;
geht das nicht, erscheint ein Hinweis, der Testlauf bleibt aber grün.

Aufruf (aus dem Programmordner):
  python dev/run_tests.py                 alle Tests der Zeile "Regression:" in dev/README.md
  python dev/run_tests.py t72 t150        nur diese Tests
  python dev/run_tests.py smoke           nur der Kurztest, läuft auch unter Windows
  python dev/run_tests.py --jobs 1        nacheinander statt gleichzeitig
  python dev/run_tests.py --log ordner    Ausgaben aller Tests in diesen Ordner schreiben
Rückgabewert: 0 = alles in Ordnung, 1 = mindestens ein Test fehlgeschlagen, 2 = falscher Aufruf.
"""
import argparse
import concurrent.futures
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

DEV = Path(__file__).resolve().parent                 # Ordner dev/
ROOT = DEV.parent                                     # Programmordner mit SketchAndSolder.py
TESTS = DEV / "tests"
APP_FILES = ("SketchAndSolder.py", "LICENSE", "NOTICE", "requirements.txt", "SketchAndSolder.png", "SketchAndSolder.ico")
APP_DIRS = ("library", "languages", "gerber")
TEST_EXAMPLES = TESTS / "data" / "examples"          # feste Beispiele nur für die Tests
BAD = re.compile(r"^\s*FAIL\b.*|^Traceback .*|.*\bQFatal\b.*", re.M)


def regression_list():
    """Liest die Testnamen aus der Zeile "Regression:" in dev/README.md (einzige Stelle, die gepflegt wird).

    Rückgabe: Liste wie ["t31", "t45", ...] in der Reihenfolge der Zeile."""
    for line in (DEV / "README.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("Regression:"):
            return re.findall(r"\bt\d+\b", line.split("(")[0])
    raise SystemExit("Zeile 'Regression:' fehlt in dev/README.md")


def make_copy(target, examples=TEST_EXAMPLES):
    """Legt eine Testkopie des Programms an.

    target: Zielordner (Path), wird neu angelegt. Eigene Dateien des Anwenders (own_*.json) bleiben draußen.
    examples: Ordner, der als examples/ in die Kopie kommt (Vorgabe: feste Vorlage der Tests)."""
    target.mkdir(parents=True)
    for name in APP_FILES:
        if (ROOT / name).exists():
            shutil.copy2(ROOT / name, target / name)
    for name in APP_DIRS:
        if (ROOT / name).is_dir():
            shutil.copytree(ROOT / name, target / name, ignore=shutil.ignore_patterns("own_*", "eigene_*", "_old_*"))
        else:
            (target / name).mkdir()
    shutil.copytree(examples, target / "examples")


def test_env(home):
    """Umgebung für einen Testprozess: offscreen, UTF-8, eigenes Heimatverzeichnis home (Path)."""
    return dict(os.environ, QT_QPA_PLATFORM="offscreen", HOME=str(home), USERPROFILE=str(home),
                XDG_CONFIG_HOME=str(home / ".config"), PYTHONIOENCODING="utf-8", PYTHONUTF8="1",
                PYTHONUNBUFFERED="1")                    # sonst verschluckt os._exit(0) gepufferte FAIL-Zeilen


def check_examples():
    """Öffnet jedes Beispiel aus examples/ einmal und druckt Hinweise. Beeinflusst den Rückgabewert nie."""
    folder = ROOT / "examples"
    count = len(list(folder.rglob("*.lrp"))) if folder.is_dir() else 0
    if not count:
        print("Keine Beispiele in examples/.")
        return
    with tempfile.TemporaryDirectory(prefix="sb_examples_", ignore_cleanup_errors=True) as tmp:
        tmp = Path(tmp)
        try:
            make_copy(tmp / "app", folder)
            (tmp / "home").mkdir()
            p = subprocess.run([sys.executable, str(TESTS / "check_examples.py"), str(tmp / "app")], cwd=TESTS, env=test_env(tmp / "home"),
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120)
            out = p.stdout.decode("utf-8", "replace").splitlines()
            hints = [x[8:] for x in out if x.startswith("HINWEIS ")]
            if len(hints) + sum(x.startswith("geht ") for x in out) < count:
                hints.append("Prüfung abgebrochen: " + (out or ["keine Ausgabe"])[-1])
        except (OSError, shutil.Error, subprocess.SubprocessError) as ex:
            hints = [f"Prüfung nicht möglich: {ex}"]
    print(f"Beispiele in examples/: {count}, " + ("alle lassen sich öffnen." if not hints else "bitte ansehen (kein Testfehler):"))
    for h in hints:
        h = " ".join(h.split())[:300]
        print(("::warning title=Beispiel::" if os.environ.get("GITHUB_ACTIONS") else "  Hinweis: ") + h, flush=True)


def run_one(name, timeout, log_dir):
    """Führt einen Test in eigener Kopie aus.

    name: Testname ohne Endung ("t72"); timeout: Sekunden bis zum Abbruch; log_dir: Ordner für die Ausgabe oder None.
    Rückgabe: (name, Sekunden, Liste der Fehlerzeilen, Anzahl der ok-Zeilen)."""
    start = time.monotonic()
    with tempfile.TemporaryDirectory(prefix=f"sb_{name}_", ignore_cleanup_errors=True) as tmp:
        tmp = Path(tmp)
        app, home = tmp / "app", tmp / "home"
        make_copy(app)
        home.mkdir()
        env = test_env(home)
        try:
            p = subprocess.run([sys.executable, str(TESTS / f"{name}.py"), str(app), "new"], cwd=TESTS, env=env,
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout)
            out, code = p.stdout.decode("utf-8", "replace"), p.returncode
            bad = [m.group(0).strip() for m in BAD.finditer(out)]
            if code:
                bad.append(f"Rückgabewert {code}: " + (out.strip().splitlines() or ["keine Ausgabe"])[-1])
        except subprocess.TimeoutExpired as e:
            out = (e.stdout or b"").decode("utf-8", "replace")
            bad = [f"Abbruch nach {timeout} s"]
    if log_dir:
        (log_dir / f"{name}.log").write_text(out, encoding="utf-8")
    return name, time.monotonic() - start, bad, len(re.findall(r"^\s*ok\b", out, re.M | re.I))


def main():
    """Wertet die Aufrufparameter aus, startet die Tests und druckt die Zusammenfassung."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="SketchAndSolder-Regressionstests / regression tests")
    ap.add_argument("tests", nargs="*", help="Testnamen, z. B. t72 (leer = alle)")
    ap.add_argument("--jobs", type=int, default=min(4, os.cpu_count() or 1), help="gleichzeitige Tests")
    ap.add_argument("--timeout", type=int, default=240, help="Sekunden je Test")
    ap.add_argument("--log", type=Path, help="Ordner für die Ausgaben")
    a = ap.parse_args()
    names = a.tests or regression_list()
    missing = [n for n in names if not (TESTS / f"{n}.py").exists()]
    if missing:
        print("Test nicht gefunden:", ", ".join(missing))
        return 2
    if a.log:
        a.log.mkdir(parents=True, exist_ok=True)
    start, failed = time.monotonic(), {}
    with concurrent.futures.ThreadPoolExecutor(max(1, a.jobs)) as pool:
        for name, secs, bad, good in pool.map(lambda n: run_one(n, a.timeout, a.log), names):
            print(f"{'FAIL' if bad else 'ok  '} {name:6} {secs:5.1f} s  {good:3} Prüfungen", flush=True)
            for line in bad[:10]:
                print("       ", line[:300], flush=True)
            if bad:
                failed[name] = bad
    print(f"\n{len(names) - len(failed)} von {len(names)} Tests in Ordnung, {time.monotonic() - start:.0f} s"
          + (f". Fehlgeschlagen: {' '.join(failed)}" if failed else ""))
    if not a.tests:
        check_examples()
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
