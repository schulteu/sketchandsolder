"""Obere Grenzfrequenz bifilarer und trifilarer Ringkerne aus der Drahtlänge: Formeln gegen ein Netzwerk aus gekoppelten Leitungen, Ruthroff, Anzeige,
Warnung, Alternativen, DE/EN. Aufruf: python3 t393.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, math, re, faulthandler
faulthandler.dump_traceback_later(200, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt393"); shutil.rmtree("/tmp/cfgt393", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a)); OUT = sys.argv[3] if len(sys.argv) > 3 else None
app = QApplication([]); L.init_library(); L.QMessageBox.warning = staticmethod(lambda *a, **k: errs.append(a[2]))
def solve(rows, rhs):
    """Lineares Gleichungssystem (auch mit überzähligen, verträglichen Zeilen) nach Gauß-Jordan."""
    m = [list(map(complex, r)) + [complex(b)] for r, b in zip(rows, rhs)]; n = len(rows[0])
    for c in range(n):
        p = max(range(c, len(m)), key=lambda k: abs(m[k][c])); m[c], m[p] = m[p], m[c]; assert abs(m[c][c]) > 1e-12
        for k in range(len(m)):
            if k != c: f = m[k][c] / m[c][c]; m[k] = [a - f * b for a, b in zip(m[k], m[c])]
    return [m[c][n] / m[c][c] for c in range(n)]
# Knoten je Schaltung: a0 = Anfang Draht 1, e0 = Ende Draht 1, G = Masse; dann Last (Knoten, Knoten, Ω/R), Quelle (Knoten, Knoten), Sollwiderstand/R
NET = {"cur": (["a0", "a1 G", "e0", "e1"], (2, 3, 1), (0, 1), 1), "unun4": (["a0 G", "e0 a1", "e1"], (2, 0, 4), (1, 0), 1), "bal4": (["a0", "e0 a1 G", "e1"], (0, 2, 4), (2, 1), 1),
       "volt": (["a0", "e0 a1 G", "e1 a2", "e2"], (0, 2, 1), (3, 1), 1), "unun9": (["a0 G", "e0 a1", "e1 a2", "e2"], (3, 0, 9), (1, 0), 1), "pp": (["a0", "e0 a1 G", "e1", "a2", "e2"], (3, 4, 1), (0, 2), 4)}
def net_swr(cid, R, x):
    nodes, (p, q, zl), src, zi = NET[cid]; n = 3 if any("2" in t for t in nodes) else 2; c, s, zm = math.cos(2 * math.pi * x), math.sin(2 * math.pi * x), L.MULTI_Z0 / 2; A, B = [], []
    idx = lambda t: (0 if t[0] == "a" else n) + int(t[1])
    def row(b=0, **k): r = [0] * (4 * n); [r.__setitem__(int(a[1:]), r[int(a[1:])] + v) for a, v in k.items()]; A.append(r); B.append(b); return r
    for k in range(n - 1):                          # Gegentaktwellen auf den Drähten, die Ströme heben sich auf
        r, t = row(), row(); r[3 * n + k] = -1j * zm * s; t[2 * n + k] = 1; t[3 * n + k] = -c
        for j in range(n): u = (j == k) - 1 / n; r[j] += u; r[n + j] -= c * u; t[n + j] = -1j * s / zm * u
    for o in (2 * n, 3 * n): r = row(); r[o:o + n] = [1] * n
    rep = [idx(t.split()[0]) for t in nodes]
    for j, t in enumerate(nodes):
        t = t.split()
        for u in t[1:]:
            if u != "G": r = row(); r[idx(u)] = 1; r[rep[j]] = -1
        if "G" in t: r = row(); r[rep[j]] = 1; continue
        r = row(1 if j == src[0] else -1 if j == src[1] else 0)
        for u in t: r[2 * n + idx(u)] += 1 if u[0] == "a" else -1
        if j in (p, q): r[rep[j]] += 1 / (zl * R); r[rep[q if j == p else p]] -= 1 / (zl * R)
    if cid == "cur": r = row(); r[rep[-1]] = 1       # die Last ist potenzialfrei: ein Bezugspunkt
    v = solve(A, B); z = v[rep[src[0]]] - v[rep[src[1]]]; g = abs((z - zi * R) / (z + zi * R)); return (1 + g) / (1 - g)
bad = [(c, R, x, a, b) for c in NET for R in (5, 50, 300) for x in (.01, .04, .09, .124) for a, b in [(L.multi_swr(c, R, x), net_swr(c, R, x))] if abs(a - b) > 1e-6 * b]
ok("Formeln gegen das Leitungsnetzwerk", not bad, bad[:4])
z0, L.MULTI_Z0 = L.MULTI_Z0, 100
def ruth(b): g = lambda q: 1 - ((q - 1) / (q + 1)) ** 2; return g(L.multi_swr("unun4", 50, b / 2 / math.pi))
ok("Ruthroff: Leistung 1:4 bei bestem Wellenwiderstand, 1 dB bei Viertelwelle", all(abs(ruth(b) - 4 * (1 + math.cos(b)) ** 2 / ((1 + 3 * math.cos(b)) ** 2 + 4 * math.sin(b) ** 2)) < 1e-9 for b in (.1, .5, 1, 1.5)) and abs(10 * math.log10(ruth(math.pi / 2)) + .97) < .01)
L.MULTI_Z0 = z0; ok("Kurz gegen die Wellenlänge: SWR 1", all(L.multi_swr(c[0], 50, 1e-4) < 1.02 for c in L.MULTI_CIRCUITS))
bad = []
for cid in NET:
    for R in (10, 50, 200):
        top, q = L.multi_fmax(cid, R, 300, 30); wave = 299.792458 * L.MULTI_VF / .3
        if top is None: bad += [] if cid == "cur" and max(L.multi_swr(cid, R, k / 100) for k in range(1, 26)) <= 2 else [(cid, R)]
        elif not (L.multi_swr(cid, R, top / wave * .98) <= 2 and (L.multi_swr(cid, R, top / wave) > 2 or abs(top / wave - 1 / 8) < 1e-9)) or abs(L.multi_fmax(cid, R, 600, 30)[0] * 2 - top) > 1e-6 or (q > 2) > (top <= 30): bad.append((cid, R, top, q))
ok("Grenze bei SWR 2 oder Achtelwelle, halb so hoch bei doppelter Länge", not bad and L.multi_fmax("cur", 50, 300, 30)[0] is None and L.multi_fmax("cur", 200, 300, 30)[0], bad[:3])
sel = lambda cb, x: cb.setCurrentIndex(cb.findData(x))
for lang in ("de", "en"):
    L.QSettings(*L.SETTINGS).clear(); L.set_lang(lang); d = L.ToroidDialog(); d.show(); txt = ""; long = "zu lang" if lang == "de" else "too long"; up = "Obere Grenze" if lang == "de" else "Upper limit"
    ok(f"{lang}: ein Draht: keine Grenze", up not in d.result.text() and d.alt.isColumnHidden(8)); sel(d.multi, 2); sel(d.kind, "ferrite"); sel(d.circ[2], "bal4"); d.f_val.setValue(3.5); d.f_hi.setValue(30); t = d.result.text(); txt += t
    ok(f"{lang}: Balun 1:4 bis 30 MHz in Ordnung", up in t and long not in t and not d.alt.isColumnHidden(8), t); d.power.setValue(100); t = d.result.text(); txt += t; ok(f"{lang}: mit 100 W mehr Windungen, Grenze sinkt", up in t and d.r["more"], t); print("     ", re.findall(up + "[^<]*<b>[^<]*</b>[^<]*", t)); d.power.setValue(0)
    sel(d.multi, 3); sel(d.circ[3], "unun9"); sel(d.core_fe, "FT114"); d.f_val.setValue(1.8); t = d.result.text(); txt += t; ok(f"{lang}: 1:9 von 1,8 bis 30 MHz zu lang", long in t and "c0392b" in t, t); print("     ", re.findall(up + "[^<]*<b>[^<]*</b>[^<]*", t))
    rows = [d.alt.topLevelItem(k) for k in range(d.alt.topLevelItemCount())]; val = [float(x.text(8).replace(",", ".")) for x in rows]; ok(f"{lang}: Spalte bis MHz, zu niedrige rot", rows and all((v < 30) == (x.foreground(8).color().name() == "#c0392b") for v, x in zip(val, rows)), val); print("     ", [(x.text(0), x.text(1), x.text(3), x.text(8)) for x in rows])
    if OUT: os.makedirs(OUT, exist_ok=True); d.resize(780, 860); app.processEvents(); d.grab().save(f"{OUT}/grenze_{lang}.png")
    sel(d.multi, 2); sel(d.circ[2], "cur"); t = d.result.text(); txt += t; ok(f"{lang}: Strombalun 50 Ω ohne Grenze", ("keine obere Grenze" if lang == "de" else "no upper limit") in t and long not in t)
    sel(d.kind, "iron"); sel(d.circ[2], "unun4"); d.f_val.setValue(28); t = d.result.text(); txt += t; ok(f"{lang}: auch bei Eisenpulver", up in t)
    sel(d.circ[2], "l"); ok(f"{lang}: ohne Schaltung keine Grenze", up not in d.result.text() and d.alt.isColumnHidden(8))
    for k in (2, 3):
        sel(d.multi, k)
        for kind in ("iron", "ferrite"):
            sel(d.kind, kind)
            for n in range(d.circ[k].count() - 1):
                d.circ[k].setCurrentIndex(n)
                for R, f in ((.1, .001), (1e5, 1000)): d.r_multi.setValue(R); d.f_val.setValue(f); d.f_hi.setValue(f); txt += d.result.text()
    ok(f"{lang}: Randwerte ohne Fehler", not errs, errs[:2])
    if lang == "en": rest = re.sub("<[^>]*>", "", txt); ok("en: kein deutscher Rest", not re.search("[äöüß]|Windung|Wdg|Draht| mit |Grenze|Kern", rest), re.findall(".{20}(?:[äöüß]|Windung|Wdg|Draht| mit |Grenze|Kern).{20}", rest)[:4])
    d.close()
ok("keine Programmfehler", not errs, errs[:2]); os._exit(0)
