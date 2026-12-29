"""Leistungsprüfung für bifilare und trifilare Ringkerne: Ströme und Spannungen je Schaltung, Vergleich mit dem Übertrager aus zwei Wicklungen, Windungszugabe,
Stapel, Anzeige, Ablegen, DE/EN. Aufruf: python3 t392.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, math, re, itertools, faulthandler
faulthandler.dump_traceback_later(200, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt392"); shutil.rmtree("/tmp/cfgt392", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a)); OUT = sys.argv[3] if len(sys.argv) > 3 else None
app = QApplication([]); L.init_library(); L.QMessageBox.warning = staticmethod(lambda *a, **k: errs.append(a[2]))
near = lambda a, b, t=1e-9: abs(a - b) <= t * max(1, abs(a), abs(b))
# Ströme aus der Verdrahtung: R führt 1, der übersetzte Widerstand 1/√q; Knotenregel an der Verbindung, Summe der Durchflutungen null
i = {k: v[1] for k, v in L.MULTI_LOAD.items()}; q = {c[0]: c[4] for c in L.MULTI_CIRCUITS}
ok("Durchflutung hebt sich auf", all(near(sum(i[k]), 0) for k in ("cur", "unun4", "bal4", "volt", "unun9")))
ok("Knotenregel: 1:4, Balun 1:4, 1:9, Spannungsbalun", near(i["unun4"][0] - i["unun4"][1], 1) and near(-i["unun4"][1], 1 / 2) and near(-i["bal4"][1], 1 - 1 / 2) and near(i["bal4"][0], 1 / 2)
   and near(i["unun9"][0] - i["unun9"][1], 1) and near(-i["unun9"][2], 1 / 3) and near(i["unun9"][1], i["unun9"][2]) and near(i["volt"][1] - i["volt"][2], 1) and near(i["volt"][0], 1) and near(-i["volt"][2], 1))
ok("Spannung je Draht passt zur X_L-Regel", all(near(L.MULTI_LOAD[c[0]][0] ** 2 * 4, c[3]) for c in L.MULTI_CIRCUITS if c[0] != "cur") and L.MULTI_LOAD["cur"][0] == next(x[2] for x in L.CHOKE_LOADS if x[0] == "some"))
P = (100, .2, 3.5, 30); bad = []
for cid, k, _n, x, _q, *_ in L.MULTI_CIRCUITS:
    for core, mat, st in itertools.product(("FT114A", "FT240"), (43, 61), (1, 2)):
        R = 50; l = x * R / (2 * math.pi * 3.5e6) * 1e9; r = L.toroid_multi(l, core, mat, .5, k, True, st, (cid, R), P)
        if r is None: continue
        n = r["n"]; u, amps = L.MULTI_LOAD[cid]; da, di, h = L.core_dims(core); h *= st; area = (da - di) / 2 * h * 1e-6; best = (-1,)
        for j in range(12):                          # unabhängig nachgerechnet
            f = 3.5 * (30 / 3.5) ** (j / 11); b = math.sqrt(2 * 100 * R) * u / (2 * math.pi * f * 1e6 * n * area) * 1e3; m1, m2 = L.ferrite_mu(mat, f)
            pv = math.pi * f * 1e6 * (b * 1e-3) ** 2 * m2 / (4e-7 * math.pi * (m1 ** 2 + m2 ** 2)) + L.FERRITE_HYST[mat] * f * b ** 3 * 1e3; dp = min(.066 / math.sqrt(f), .25)
            cu = sum(100 / R * a * a for a in amps) * 1.75e-5 / (math.pi * dp * (.5 - dp)) * (n * (2 * h + da - di + 4 * L.wire_outer(.5)) + 60); best = max(best, (pv * math.pi / 4 * (da ** 2 - di ** 2) * h * 1e-9 + cu,))
        if not near(best[0], r["heat"]["loss"], 1e-6) or not near(r["al"], L.core_al(core, mat) * st) or not near(r["l_real"], r["al"] * n * n) or r["l_real"] < l * (1 - 1e-9): bad.append((cid, core, mat, st, best, r))
ok("Verluste unabhängig nachgerechnet, AL und L mit Stapel", not bad, bad[:2])
a = L.toroid_multi(9094.6, "FT114A", 43, .5, 2, True); b = L.toroid_multi(9094.6, "FT114A", 43, .5, 2, True, 1, ("bal4", 50), None); ok("Ohne Leistung wie bisher", a == b and a["heat"] is None and not a["more"])
seen = []
for core, st, pep in itertools.product(("FT82", "FT114", "FT140"), (1, 2), (20, 40, 60, 80, 100, 150)):
    l = 200 / (2 * math.pi * 3.5e6) * 1e9; base = L.toroid_multi(l, core, 43, .3, 2, True, st); r = L.toroid_multi(l, core, 43, .3, 2, True, st, ("bal4", 50), (pep, .4, 3.5, 30))
    if r["more"]: seen.append((r["n"] > base["n"] and r["heat"]["ok"] and r["n"] <= r["n_max"], core, st, pep, base["n"], r["n"]))
    elif r["n"] != base["n"]: seen.append((False, core, st, pep))
ok("Mehr Windungen nur, wenn der Kern dadurch reicht", seen and all(x[0] for x in seen), seen)
sel = lambda cb, x: cb.setCurrentIndex(cb.findData(x))
for lang in ("de", "en"):
    L.QSettings(*L.SETTINGS).clear(); L.set_lang(lang); w = L.MainWindow(); w.resize(1200, 900); w.show(); w.model.reset(60, 40, 156, 105); w.open_toroid(); d = w._toroid; v = w.view; txt = ""
    sel(d.multi, 2); app.processEvents(); ok(f"{lang}: Eisenpulver: keine Leistung, Hinweis", not d.power.isVisible() and ("nur bei Ferrit" if lang == "de" else "only for ferrite") in d.result.text())
    sel(d.kind, "ferrite"); sel(d.circ[2], "bal4"); d.f_val.setValue(3.5); d.f_hi.setValue(30); app.processEvents(); ok(f"{lang}: Leistung und Stapel wählbar", d.power.isVisible() and d.stack.isVisible() and d.r["heat"] is None)
    d.power.setValue(100); ok(f"{lang}: 100 W SSB: mehr Windungen", d.r["more"] and d.r["heat"]["ok"]); txt += d.result.text(); sel(d.mode, "fm"); t = d.result.text(); txt += t; ok(f"{lang}: 100 W Dauerträger auf FT50-43 reicht nicht, Vorschlag", not d.r["heat"]["ok"] and "c0392b" in t and ("Ausreichend" if lang == "de" else "ufficient") in t and "100 V" in t and "200 V" in t, t)
    rows = [d.alt.topLevelItem(k) for k in range(d.alt.topLevelItemCount())]; ok(f"{lang}: Tabelle mit Erwärmung, alle höchstens 60 K", rows and not d.alt.isColumnHidden(7) and all(int(x.text(7).split()[0]) <= 60 and x.text(3).startswith("2 × ") for x in rows), [x.text(7) for x in rows])
    if OUT: os.makedirs(OUT, exist_ok=True); d.resize(780, 900); app.processEvents(); d.grab().save(f"{OUT}/nein_{lang}.png")
    pick = next((x for x in rows if "×" in x.text(0)), rows[0]); core, mat = pick.data(0, L.Qt.UserRole); st = pick.data(0, L.Qt.UserRole + 1); d._take_alt(pick); t = d.result.text(); txt += t
    ok(f"{lang}: Vorschlag übernommen, reicht", d.values()[2:4] == (core, mat) and d.r["heat"]["ok"] and d.r["fits"] and d.r["stack"] == st and "✓" in t, t); d.place(); e = v.template
    ok(f"{lang}: Ablegen mit Stapel im Wert", e[2] == "ringkern_ferrit_amidon_multifilar" and v.tpl_value.startswith((f"{st}× " if st > 1 else "") + f"{core}-{mat}, 2 × ") and any(r[0].startswith("AL") for r in L.specs_of(e[2], v.tpl_value, e[3])[1]), v.tpl_value)
    if OUT: app.processEvents(); d.grab().save(f"{OUT}/ja_{lang}.png")
    p = L.ToroidDialog(); ok(f"{lang}: Eingaben gemerkt", p.power.value() == 100 and p.result.text() == d.result.text()); p.close()
    sel(d.circ[2], "cur"); t = d.result.text(); txt += t; ok(f"{lang}: Strombalun: Annahme genannt", ("1,5-fachen" if lang == "de" else "1.5 times") in t and "200 V" not in t)
    for k, use, mat_, pep in itertools.product((2, 3), ("wide", "res", "choke"), (43, 98), (0.1, 5000)):
        sel(d.multi, k); sel(d.use, use); d.power.setValue(pep); sel(d.core_fe, "FT240"); d.mat.setCurrentIndex(max(0, d.mat.findData(mat_)))
        for n in range(d.circ[k].count()): d.circ[k].setCurrentIndex(n); txt += d.result.text()
    ok(f"{lang}: Randwerte ohne Fehler", not errs, errs[:2]); app.processEvents(); ok(f"{lang}: ohne Schaltung keine Leistung", d.circuit() is None and not d.power.isVisible() and d.r["stack"] == 1 and d.r["heat"] is None)
    sel(d.multi, 1); sel(d.use, "wide"); d.power.setValue(100); sel(d.core_fe, "FT240"); ok(f"{lang}: Übertrager mit zwei Wicklungen wie bisher", "n1" in d.r and d.r["heat"] and ("Wicklung 1" if lang == "de" else "winding 1") in d.result.text())
    if lang == "en": rest = re.sub("<[^>]*>", "", txt); ok("en: kein deutscher Rest", not re.search("[äöüß]|Windung|Wdg|Draht| mit |Spannung|Kern", rest), re.findall(".{20}(?:[äöüß]|Windung|Wdg|Draht| mit |Spannung|Kern).{20}", rest)[:4])
    w.confirm_discard = lambda *a, **k: True; w.close()
ok("keine Programmfehler", not errs, errs[:2]); os._exit(0)
