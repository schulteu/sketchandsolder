"""Schreibt die fertigen Fertigungsdaten der Röhrenpads und IC-Klebeplatinen nach gerber/: je Größe ein ZIP für eine einzelne Platine, dazu Nutzen.
Writes the ready-made production data of the tube pads and stick-on IC boards to gerber/: one ZIP per single board, plus panels.

Grundlage sind library/tube_pads.json, library/ic_carriers.json und dieselben Funktionen wie Datei > Röhrenpads fertigen und Datei > IC-Klebeplatinen fertigen im Programm. Nach jeder Änderung an
den Pads neu ausführen, t291 vergleicht den Ordner mit der Bibliothek. gerber/README.md wird von Hand gepflegt.
Aufruf: python dev/gen_gerber.py [Programmordner]
"""
import os
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ["XDG_CONFIG_HOME"] = tempfile.mkdtemp()              # eigene Einstellungen des Anwenders nicht anfassen
PANELS = {"tube_pad_b7g": (3, 3), "tube_pad_loctal": (2, 2), "tube_pad_noval": (2, 2), "tube_pad_octal": (2, 2)}      # Spalten, Reihen
# Gemischte Nutzen der IC-Klebeplatinen: Name -> (Spalten ohne "carrier_", Reihen). Jede Größe kommt vor, alle Maße 75 bis 100 mm (Ritzen bei PCBWay, Preis).
# Jeder Nutzen entsteht zweimal: mit Ritzlinien und als _saw.zip mit aufgedruckten Schnittlinien und reinem Umriss (AISLER ritzt nicht)
IC_PANELS = {"dip8-20": (("dip8", "dip14", "dip16", "dip20"), 4), "dip18": (("dip18",) * 3, 4), "dip24-28": (("dip24", "dip28"), 4),
             "dip24-32_wide": (("dip24_wide", "dip32_wide"), 3), "dip28-40_wide": (("dip28_wide", "dip40_wide"), 3),
             "sop8-16": (("sop8", "sop8", "sop14", "sop16"), 4), "msop10_sot": (("msop10", "msop10", "sot89", "sot89", "sot223", "sot223"), 4),
             "sop20": (("sop20",) * 3, 3), "sop24-28": (("sop24", "sop28"), 3)}


def jobs(sb):
    """Alle Datensätze als {Dateiname: Nutzen aus carrier_panel}. sb: das Modul SketchAndSolder mit geladener Bibliothek."""
    out = {}
    for did, (cols, rows) in PANELS.items():
        d = sb.DEFS[did]
        out[f"{did}.zip"] = sb.carrier_panel([d], 1)
        out[f"{did}_panel_{cols}x{rows}.zip"] = sb.carrier_panel([d] * cols, rows)
        out[f"{did}_panel_{cols}x{rows}_saw.zip"] = sb.carrier_panel([d] * cols, rows, False)
    for defs in sb.carrier_types().values():
        out.update({f"{d['id']}.zip": sb.carrier_panel([d], 1) for d in defs})
    for name, (cols, rows) in IC_PANELS.items():
        defs = [sb.DEFS["carrier_" + c] for c in cols]
        out[f"carrier_panel_{name}.zip"] = sb.carrier_panel(defs, rows)
        out[f"carrier_panel_{name}_saw.zip"] = sb.carrier_panel(defs, rows, False)
    return out


def main():
    """Schreibt alle ZIPs. Rückgabe: Rückgabewert für das Betriebssystem."""
    root = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent)
    sys.path.insert(0, str(root))
    import SketchAndSolder as sb
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])
    sb.init_library()
    (root / "gerber").mkdir(exist_ok=True)
    for name, panel in jobs(sb).items():
        sb.write_carrier_zip(root / "gerber" / name, panel)
        print(f"{name}: {panel['w']:.2f} x {panel['h']:.2f} mm")
    del app
    return 0


if __name__ == "__main__":
    sys.exit(main())
