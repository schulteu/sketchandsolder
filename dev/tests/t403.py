"""Ringkern-Daten der Hersteller: Tabellen stimmig, berechnete Werte gekennzeichnet, alte Projekte behalten ihre Kennwerte, DE/EN.
Aufruf: python3 t403.py <Testkopie> new"""
import math, os, shutil, sys
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt403"); shutil.rmtree("/tmp/cfgt403", ignore_errors=True)
sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
app = QApplication([])


def ok(name, good, extra=""):
    """Ergebnis einer Prüfung ausgeben. name: Bezeichnung; good: bestanden; extra: Einzelheiten bei einem Fehler."""
    print(("ok   " if good else "FAIL ") + name, extra if not good else "", flush=True)


# Stichproben: (Kern, Material, AL laut Micrometals 2023 bzw. Fair-Rite)
for core, mat, al in (("T-37", 6, 3), ("T-50", 2, 4.9), ("T-68", 2, 5.7), ("T-80", 17, 2.2), ("T-106", 2, 13.5), ("T-130", 2, 11), ("T-200", 6, 10.4),
                      ("FT37", 43, 350), ("FT50", 61, 69), ("FT140", 77, 2400), ("FT240", 43, 1075), ("FT240", 61, 170)):
    ok(f"{core}-{mat}: {al} nH, nicht berechnet", L.core_al(core, mat) == al and not L.al_is_calc(core, mat), L.core_al(core, mat))
bad = [(c, m, al) for c, r in L.AMIDON_AL.items() for m, al in r.items() if m
       and abs(al / (0.2 * L.AMIDON_MATERIALS[m][4] * L.AMIDON_CORES[c][2] * math.log(L.AMIDON_CORES[c][0] / L.AMIDON_CORES[c][1])) - 1) > 0.35]
ok("Eisenpulver: AL passt zu Maßen und Permeabilität", not bad, bad)
ok("Material 12 wie der Nachfolger 17", all(r[12] == r[17] for r in L.AMIDON_AL.values() if 12 in r) and L.materials_for_freq(90)[-1] == 12, L.materials_for_freq(90))
old = {"ringkern_amidon": (L.AMIDON_CORES, "T-37", (95, 52, 33)), "ringkern_ferrit_amidon": (L.FERRITE_CORES, "FT50", (127, 71, 48))}
for did, (cores, core, size) in old.items():
    now = tuple(round(x * 10) for x in cores[core])
    a, b = (L.specs_of(did, "", dict(zip(("da", "di", "h"), s), windings=1)) for s in (size, now))
    ok(f"{core}: alte und neue Maße, dieselben Kennwerte", a == b and len(a[1]) > 6, (a, b))
for c, size in L.CORE_OLD_SIZES.items():
    ok(f"{c}: frühere Maße erkannt", L.core_by_size(L.FERRITE_CORES if c in L.FERRITE_CORES else L.AMIDON_CORES, dict(zip(("da", "di", "h"), size))) == c)
w = L.MainWindow()
for lang, word, hint, src in (("de", "berechnet", "nennt der Hersteller keinen AL-Wert", "Quelle der Kerndaten: Micrometals 2023, Fair-Rite 2026"), ("en", "calculated", "does not specify an AL value", "Core data source: Micrometals 2023, Fair-Rite 2026")):
    L.set_lang(lang)
    d = L.ToroidDialog(w); d.show(); d.core.setCurrentIndex(d.core.findData("T-50"))
    seen = {}
    for m in (2, 12):
        d.mat.setCurrentIndex(d.mat.findData(m)); d.recalc(); seen[m] = hint in d.result.text()
    ok(f"{lang}: Hinweis nur beim berechneten AL-Wert", seen == {2: False, 12: True}, seen)
    ok(f"{lang}: Quelle", src in d.src.text(), d.src.text())
    ok(f"{lang}: Eigenschaften kennzeichnen berechnete Werte", [word in r[0] for r in L.specs_of("ringkern_amidon", "T-50-12", dict(da=127, di=77, h=48))[1] if r[0].startswith("AL")] == [True])
    if len(sys.argv) > 3:
        d.adjustSize(); d.grab().save(f"{sys.argv[3]}/ringkern_{lang}.png")
    d.close()
sys.stdout.flush(); os._exit(0)
