"""Maße nach Herstellerzeichnungen: Lötflächen der SMD-Klebeplatinen, Körper der Brückengleichrichter (Vishay), Lochbild der SMA-Buchsen.
Aufruf: python3 t405.py <Testkopie> new"""
import json, sys
from pathlib import Path
LIB, MM = Path(sys.argv[1]) / "library", 2.54


def ok(name, good, extra=""):
    """Ergebnis einer Prüfung ausgeben. name: Bezeichnung; good: bestanden; extra: Einzelheiten bei einem Fehler."""
    print(("ok   " if good else "FAIL ") + name, extra if not good else "", flush=True)


def load(name):
    """Bauteile einer Bibliotheksdatei. name: Dateiname ohne Endung."""
    return json.loads((LIB / f"{name}.json").read_text(encoding="utf-8"))


def pads(part):
    """Lötflächen einer Klebeplatine als (x links, y oben, x rechts, y unten) in mm ab der Platinenmitte."""
    x0, y0, w, h = part["glued"]
    cx, cy = x0 + w / 2, y0 + h / 2
    return [((s["x"] - cx) * MM, (s["y"] - cy) * MM, (s["x"] + s["w"] - cx) * MM, (s["y"] + s["h"] - cy) * MM)
            for s in part["shapes"] if s["shape"] == "rect" and s.get("layer") == "copper"]


def covers(part, land):
    """True, wenn eine Lötfläche der Platine die Fläche land des Herstellers ganz enthält (0,01 mm Rundung)."""
    return any(a <= land[0] + .01 and b <= land[1] + .01 and c >= land[2] - .01 and d >= land[3] - .01 for a, b, c, d in pads(part))


C = {p["id"]: p for p in load("ic_carriers")}
# Empfohlene Lötflächen von onsemi: Pinzahl, Raster, Breite, innerer und äußerer Rand ab der Mitte (Case 751, 751A, 751B, 751D, 751E, 751F, 846AE)
for key, (n, pitch, w, a, b) in {"sop8": (8, 1.27, .6, 2.0, 3.5), "sop14": (14, 1.27, .58, 2.07, 3.25), "sop16": (16, 1.27, .58, 2.08, 3.2),
                                 "sop20": (20, 1.27, .52, 4.2, 5.5), "sop24": (24, 1.27, .52, 3.88, 5.5), "sop28": (28, 1.27, .52, 4.2, 5.5),
                                 "msop10": (10, .5, .29, 1.825, 2.675)}.items():
    lands = [((i - (n / 2 - 1) / 2) * pitch, s) for i in range(n // 2) for s in (1, -1)]
    ok(f"Lötflächen {key}", all(covers(C["carrier_" + key], (x - w / 2, min(s * a, s * b), x + w / 2, max(s * a, s * b))) for x, s in lands))
# SOT-223: onsemi 318E; SOT-89: Diodes Incorporated (X 0,9, Y 1,3, X1 1,733, C 1,5, Gesamtlänge 4,6 mm)
sot = {"sot223": [(x - .75, 2.15, x + .75, 4.15) for x in (-2.3, 0, 2.3)] + [(-1.9, -4.15, 1.9, -2.15)],
       "sot89": [(x - .45, 1.3, x + .45, 2.6) for x in (-1.5, 0, 1.5)] + [(-.8665, -2.0, .8665, 1.1)]}
for key, lands in sot.items():
    ok(f"Lötflächen {key}", all(covers(C["carrier_" + key], q) for q in lands))
# Vishay: Breite, Tiefe, Abstand Pin 1 zur Seite hinten (y nach unten) als (kleinster, größter) Wert in mm
R = load("rectifiers")
for case, wide, deep, back in (("KBL", (18.5, 19.5), (6.0, 6.5), (1.95, 2.4)), ("GBU", (21.8, 22.3), (3.3, 3.56), (1.9, 2.16)), ("KBU", (22.7, 23.7), (6.6, 7.1), (4.7, 5.2))):
    p = next(q for q in R if f"{case} (" in q["name"])
    xs, ys = ([v[i] * MM for v in p["shapes"][0]["pts"]] for i in (0, 1))
    got = (max(xs) - min(xs), max(ys) - min(ys), max(ys))
    ok(f"Gleichrichter {case}", all(lo - .01 <= g <= hi + .01 for g, (lo, hi) in zip(got, (wide, deep, back))), got)
    size = f"{got[0]:.1f} mm × {got[1]:.1f} mm"
    ok(f"Maße im Text {case}", size in p["info_en"] and size.replace(".", ",") in p["info"], size)
ok("Gleichrichter rund", 8.84 <= R[0]["shapes"][0]["r"] * 2 * MM <= 9.86)
for p in load("rf_connectors")[:2]:                              # Amphenol 901-144 und 901-143-6RFX: Quadrat 5,08 mm, Körper 7,0 mm
    ok(p["name"], sorted((q["x"], q["y"]) for q in p["pins"]) == [(-1, -1), (-1, 1), (0, 0), (1, -1), (1, 1)] and abs(p["shapes"][0]["w"] * MM - 7) < .02)
# Amphenol 31-5539: S und M 2,54 mm nebeneinander, Haltestifte ±5,08 mm diagonal, Gehäuse 14,5 × 15,6 mm samt Füßen
p = next(q for q in load("rf_connectors") if q["name"] == "BNC-Buchse stehend")
box = [s for s in p["shapes"] if s["shape"] == "rect"]
got = [(max(s[a] + s[b] for s in box) - min(s[a] for s in box)) * MM for a, b in (("x", "w"), ("y", "h"))]
ok("BNC-Buchse stehend", [(q["x"], q["y"]) for q in p["pins"]] == [(0, 0), (1, 0), (-2, 2), (2, -2)] and abs(got[0] - 14.5) < .02 and abs(got[1] - 15.6) < .02, got)
# Amphenol 132289: Beine, Mittelkontakt, Flansch, Gewinde als (Breite, Länge) in mm; Beine mittig bei ±4,25 mm, Buchse 12,7 mm vor der Kante
p = next(q for q in load("rf_connectors") if q.get("id") == "sma_jack_edge")
box = [s for s in p["shapes"] if s["shape"] == "rect"]
got = [(round(s["w"] * MM, 2), round(s["h"] * MM, 2)) for s in box]
ok("SMA-Buchse Platinenkante", all(abs(a - c) < .02 and abs(b - d) < .02 for (a, b), (c, d) in
                                   zip(got, ((1.02, 4.75), (1.02, 4.75), (.76, 4.75), (9.52, 1.65), (6.35, 11.05)))), got)
ok("Beine auf den Lötflächen", all(abs(abs(s["x"] + s["w"] / 2 - .5) * MM - 4.25) < .02 for s in box[:2]))
# TE C-1478035: Gehäuse 11 mm, Buchse Ø 9,6 mm und 11,4 mm lang, Bajonettstifte außen 11 mm; Massepins 10,05 mm (im Raster 10,16 mm)
p = next(q for q in load("rf_connectors") if q["name"] == "BNC-Buchse liegend")
b = [{k: s[k] * MM for k in "xywh"} for s in p["shapes"]]
got = (b[0]["w"], b[1]["w"], b[1]["h"], b[3]["x"] + b[3]["w"] - b[2]["x"])
ok("BNC-Buchse liegend", all(abs(a - c) < .02 for a, c in zip(got, (11, 9.6, 11.4, 11))) and {(q["x"], q["y"]) for q in p["pins"][1:]} == {(-2, -2), (2, -2), (2, 2), (-2, 2)}, got)
