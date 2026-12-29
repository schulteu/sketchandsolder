"""Prüft die Sprachdateien in languages/ und trägt ihre Hashcodes in SketchAndSolder.py ein.
Checks the language files in languages/ and writes their hashes into SketchAndSolder.py.

SketchAndSolder benutzt eine Sprachdatei nur, wenn ihr SHA-256 mit LANG_HASHES übereinstimmt. Nach jeder Änderung in languages/
muss dieses Skript laufen; dev/build_release.py ruft es selbst auf. Geprüft wird vorher:
  - gültiges JSON (UTF-8) im erwarteten Aufbau, kein Text doppelt
  - gleiche Platzhalter wie {n} im deutschen und im übersetzten Text
  - jeder Text T("…") aus SketchAndSolder.py ist übersetzt
  - beide Handbücher haben dieselben Abschnitte und Themen in derselben Reihenfolge

Aufruf (aus dem Programmordner):
  python dev/gen_languages.py            prüfen und Hashcodes eintragen, wenn sich etwas geändert hat
  python dev/gen_languages.py --check    nur prüfen; Rückgabewert 1, wenn etwas nicht passt
"""
import ast
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = ("en.json", "manual_de.json", "manual_en.json")
BLOCK = re.compile(r"^LANG_HASHES = \{\n(?:    .*\n)*\}\n", re.M)


def digest(raw):
    """SHA-256 wie lang_digest() in SketchAndSolder.py (Zeilenenden zählen nicht mit). raw: Dateiinhalt als bytes."""
    return hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest()


def unique(pairs):
    """Hilfe für json.loads: meldet doppelte Schlüssel, die JSON sonst stillschweigend verwirft. pairs: Liste (Schlüssel, Wert)."""
    out = {}
    for k, v in pairs:
        if k in out:
            raise ValueError(f"doppelter Eintrag: {k}")
        out[k] = v
    return out


def problems(data, source):
    """Inhalt der Sprachdateien prüfen. data: Dateiname -> gelesener Inhalt; source: Quelltext von SketchAndSolder.py.
    Rückgabe: Liste der Fehler als Text, leer wenn alles stimmt."""
    out = []
    texts = data["en.json"]["texts"]
    holes = lambda s: set(re.findall(r"\{[^{}]*\}", s))
    for de, en in texts.items():
        if not isinstance(en, str) or not en:
            out.append(f"en.json: Übersetzung fehlt: {de}")
        elif holes(de) != holes(en):
            out.append(f"en.json: andere Platzhalter: {de}")
    used = {n.args[0].value for n in ast.walk(ast.parse(source)) if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "T"
            and n.args and isinstance(n.args[0], ast.Constant)}
    out += [f"en.json: nicht übersetzt: {t}" for t in sorted(used) if t and t not in texts]
    shape = {}
    for name in FILES[1:]:
        shape[name] = [[t["id"] for t in s["topics"]] for s in data[name]["sections"]]
        for s in data[name]["sections"]:
            for t in s["topics"]:
                if not (s["title"] and t["title"] and isinstance(t["text"], list) and all(isinstance(x, str) for x in t["text"])):
                    out.append(f"{name}: Thema {t['id']} unvollständig, \"text\" muss eine Liste von Zeilen sein")
    if shape[FILES[1]] != shape[FILES[2]]:
        out.append("manual_de.json und manual_en.json haben nicht dieselben Themen in derselben Reihenfolge")
    return out


def main():
    """Prüft die Sprachdateien und schreibt oder vergleicht die Hashcodes. Rückgabe: Rückgabewert für das Betriebssystem."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    program = ROOT / "SketchAndSolder.py"
    source = program.read_bytes().decode("utf-8").replace("\r\n", "\n")
    raw, data = {}, {}
    try:
        for name in FILES:
            raw[name] = (ROOT / "languages" / name).read_bytes()
            data[name] = json.loads(raw[name].decode("utf-8"), object_pairs_hook=unique)
        bad = problems(data, source)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as ex:
        bad = [f"{name}: {type(ex).__name__}: {ex}"]
    if bad:
        print("Sprachdateien fehlerhaft:", *bad[:30], sep="\n  ")
        return 1
    block = "LANG_HASHES = {\n" + "".join(f'    "{n}": "{digest(raw[n])}",\n' for n in FILES) + "}\n"
    old = BLOCK.findall(source)
    if len(old) != 1:
        print("LANG_HASHES in SketchAndSolder.py nicht gefunden")
        return 1
    if old[0] == block:
        print("Sprachdateien sind aktuell:", len(data["en.json"]["texts"]), "Texte")
        return 0
    if "--check" in sys.argv[1:]:
        print("Sprachdateien passen nicht zum Programm. Bitte ausführen: python dev/gen_languages.py")
        return 1
    program.write_bytes(BLOCK.sub(lambda _m: block, source).encode("utf-8"))
    print("Hashcodes der Sprachdateien eingetragen. Danach python dev/gen_sbom.py ausführen.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
