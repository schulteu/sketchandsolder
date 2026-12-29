"""Baut Hashcodes der Sprachdateien, SBOM, ZIP und die Prüfsummen einer Version in einem Schritt.
Builds the language file hashes, the SBOM, the ZIP and the checksums of a release in one step.

Dateien im ZIP bekommen feste Zeitstempel aus der Versionsnummer: gleiche Dateien und gleiche Python-/zlib-Version
ergeben dasselbe ZIP. Nicht aufgenommen werden eigene Dateien des Anwenders und Datenblätter.

Aufruf: python dev/build_release.py <Zielordner>
  <Zielordner>/sketchandsolder_weitergabe.zip   das Programm mit Bibliothek und Beispielen
  <Zielordner>/SHA256SUMS.txt               Prüfsummen, prüfen mit: sha256sum -c SHA256SUMS.txt
"""
import hashlib
import re
import sys
import zipfile
from pathlib import Path

import gen_languages
import gen_sbom

ROOT = gen_sbom.ROOT
FILES = ("SketchAndSolder.py", "SketchAndSolder.bat", "SketchAndSolder.sh", "SketchAndSolder.ico", "SketchAndSolder.png", "requirements.txt",
         "LICENSE", "NOTICE", "SECURITY.md", "CHANGELOG.md", "sbom.cdx.json")


def collect():
    """Liste (Name im ZIP, Quelldatei) für das ZIP. Datenblätter kommen nie hinein, auch keine eigenen."""
    out = [(n, ROOT / n) for n in FILES]
    # alle Beispiele samt Unterordnern, wie auf GitHub: .lrp und _projekt.json, keine Sicherungen (.bak)
    out += [(p.relative_to(ROOT).as_posix(), p) for p in (ROOT / "examples").rglob("*") if p.name.endswith((".lrp", "_projekt.json"))]
    out += [(f"library/{p.name}", p) for p in (ROOT / "library").glob("*.json") if not re.match(r"(own|eigene)_", p.name)]
    out += [(f"languages/{n}", ROOT / "languages" / n) for n in gen_languages.FILES]
    out += [(f"gerber/{p.name}", p) for p in (ROOT / "gerber").glob("*.zip") if p.name.startswith(("tube_pad_", "carrier_"))] + [("gerber/README.md", ROOT / "gerber" / "README.md")]
    missing = [n for n, p in out if not p.is_file()]
    if missing:
        raise SystemExit("Dateien fehlen: " + ", ".join(missing))
    return sorted(out)


def write_zip(path, files, stamp):
    """ZIP schreiben. path: Zieldatei; files: Liste aus collect(); stamp: (Jahr, Monat, Tag, 0, 0, 0) für alle Einträge."""
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name, src in files:
            info = zipfile.ZipInfo("SketchAndSolder/" + name, stamp)
            info.compress_type, info.create_system = zipfile.ZIP_DEFLATED, 3
            info.external_attr = (0o100755 if name.endswith(".sh") else 0o100644) << 16
            z.writestr(info, src.read_bytes())


def main():
    """Baut alles in den Zielordner aus der Befehlszeile. Rückgabe: Rückgabewert für das Betriebssystem."""
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    target = Path(sys.argv[1])
    target.mkdir(parents=True, exist_ok=True)
    del sys.argv[1:]
    if gen_languages.main():                          # vor der SBOM, denn es ändert SketchAndSolder.py
        return 1
    gen_sbom.main()
    stamp = tuple(int(x) for x in re.match(r"(\d{4})-(\d\d)-(\d\d)", gen_sbom.versions()[0]).groups()) + (0, 0, 0)
    name = "sketchandsolder_weitergabe.zip"
    write_zip(target / name, collect(), stamp)
    print(name, (target / name).stat().st_size, "Bytes")
    (target / "SHA256SUMS.txt").write_text(f"{hashlib.sha256((target / name).read_bytes()).hexdigest()}  {name}\n", encoding="ascii", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
