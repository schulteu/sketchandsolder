"""Kennwerte für Trafos (je Bestellnummer), Tonnenspulen, Drehkondensatoren und Mikrocontroller-Boards.
Aufruf: python3 t301.py <Testkopie> new [Ausgabeordner]"""
import sys, os, re, shutil, faulthandler
faulthandler.dump_traceback_later(90, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt301"); shutil.rmtree("/tmp/cfgt301", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication, QLabel, QSpinBox
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/t301"; os.makedirs(OUT, exist_ok=True)
def ok(n, c): print(("ok   " if c else "FAIL ") + n, flush=True)
app = QApplication([]); w = L.MainWindow(); w.resize(1400, 1100); w.show(); m, v = w.model, w.view; m.reset(60, 40, 156, 105)
def pump(n=8):
    for _ in range(n): app.processEvents()
def put(tid, x, y):
    e = next(e for e in L.LIB if e[2] == tid); c = v.make_comp(e, x, y, 0, value=L.type_value(tid)); m.next_id += 1; m.components.append(c); m.commit(); v.refresh(); return c
def table(): return w.param_w.findChild(QLabel, "specs_table")
def show(c): v.sels = [("c", c["id"])]; w.update_props(); pump(20); return table()
def num(x): return float(x.replace("−", "-").replace(",", ".").replace("±", ""))
def T(tid): return next(t for t, d in L.DEFS.items() if d.get("id") == tid or t == tid)
cats = {"Transformers", "Microcontroller boards"}
ids = [t for t, d in L.DEFS.items() if L.category_of(t) in cats or "Trimmkondensator" in d.get("name", "") or "Tonnenspule" in d.get("name", "")]
ok(f"71 Bauteile mit Kennwerten ({len(ids)})", len(ids) == 71 and all(L.DEFS[t].get("specs") for t in ids))
bad = []
for lang in ("de", "en"):
    L.LANG = lang
    for t in ids:
        d = L.DEFS[t]; values = [L.type_value(t)] + [n for n in d.get("specs_by_order", {})]
        for val in values:
            note, rows = L.specs_of(t, val, {}); names = [r[0] for r in rows]
            if len(set(names)) != len(names) or ("Quelle: " if lang == "de" else "Source: ") not in note: bad.append((t, val, note))
            if ("genauen Typ" in note or "exact type" in note): bad.append((t, val, note))
            for r in rows:
                z = [num(x) for x in r[1:4] if x]
                if not z or z != sorted(z): bad.append((t, val, r))
        for no, o in d.get("specs_by_order", {}).items():      # Leerlauf über Nennspannung, Sicherung passt zum Strom, nur die eigenen Zeilen
            q = {r["name"]: float(r.get("typ") or r.get("max")) for r in o["rows"]}; fuse = q.get("Sicherung sekundär, träge")
            if "Leerlaufspannung" in q and not 1.1 < q["Leerlaufspannung"] / float(o["u"]) < 1.9: bad.append((no, q))
            if fuse and not 0.7 < fuse / q["Sekundärstrom"] < 1.35: bad.append((no, q))
            rows = [r[0] for r in L.specs_of(t, no, {})[1]]
            if sum(no in r for r in rows) != len(o["rows"]) or any(n2 != no and re.search(re.escape(n2) + r"(?!\.?\d)", r) for n2 in d["specs_by_order"] for r in rows): bad.append((no, rows))
L.LANG = "de"
ok(f"Werte stimmig {bad[:5]}", not bad)
def rows(tid, value="", p=None): return L.specs_of(T(tid), value, p or {})
def has(res, start, val): return any(r[0].startswith(start) and val in r[1:4] for r in res[1])
a = rows("gerth_304", "304.12", {"sek": 1}); ok("304.12", has(a, "Leerlaufspannung (304.12)", "19,8") and has(a, "Sekundärstrom", "150") and not any("304.12.2" in r[0] for r in a[1]))
ok("304.12 mit T/K am Ende und Text", rows("gerth_421", "Gerth 421.12T", {})[1] == rows("gerth_421", "421.12", {})[1])
ok("Spannung mit Wicklungszahl aus dem Bauteil", has(rows("gerth_304", "230 V / 12 V", {"sek": 2}), "Leerlaufspannung (304.24.2, je Wicklung)", "19,8"))
ok("2 × im Wert geht vor", has(rows("gerth_421", "230V / 2x12V", {"sek": 1}), "Sicherung sekundär, träge (421.24.2", "200"))
ok("7,5 V", has(rows("gerth_480", "2 × 7,5 V"), "Leerlaufspannung (480.15.2", "9,4"))
b = rows("gerth_304", "", {"sek": 1}); ok("Ohne Wert: Übersicht und Hinweis", sum("Leerlauf" in r[0] for r in b[1]) == 8 and "304.06" in b[0] and "Trage" in b[0])
ok("Unbekannte Spannung", "nicht im Datenblatt" in rows("gerth_304", "13 V", {"sek": 1})[0]); ok("Nur 230 V ist keine Sekundärspannung", "nicht im" not in rows("gerth_304", "230 V", {"sek": 1})[0])
ok("Zwei Reihen in einem Bauteil", {"152.12", "153.12"} == {x for x in ("152.12", "153.12", "150.12") if any(x in r[0] for r in rows("gerth_152_153", "12 V", {"sek": 1})[1])})
ok("FT-Trafo 1.333-Rundung", has(rows("gerth_ft_24", "FL 24.24"), "Sekundärstrom", "1000") and has(rows("gerth_541", "541.12"), "Sekundärstrom", "1333"))
ok("Fastron und Würth getrennt", has(rows("drum_we_ti_744743101"), "Nennstrom (Würth)", "1,5") and has(rows("drum_we_ti_744743101"), "Nennstrom (Fastron)", "0,9"))
c = put(T("gerth_304"), 16, 8); s = show(c); ok("Übersicht sichtbar", s.isVisible() and "304.12" in s.text() and "304.12.2" not in s.text()); w.grab().save(OUT + "/trafo_uebersicht.png")
box = next(b for b in w.param_w.findChildren(QSpinBox) if b.value() == 1 and b.maximum() == 2); box.setValue(2); pump(); ok("Wicklungszahl geändert: Tabelle folgt", "304.12.2" in table().text() and "304.21" not in table().text())
box.setValue(1); w.val_edit.setText("230 V / 12 V"); w.apply_props(); pump(20); ok("Wert 230 V / 12 V: nur 304.12", "19,8" in table().text() and "304.15" not in table().text()); w.grab().save(OUT + "/trafo_wert.png")
for i, (tid, x, y) in enumerate((("drum_we_ti_744743101", 30, 8), ("mcu_raspberry_pi_pico", 40, 8))): s = show(put(tid, x, y)); ok("Tabelle sichtbar: " + tid, s is not None and s.isVisible() and s.height() >= s.heightForWidth(s.width())); w.grab().save(f"{OUT}/{i}.png")
t = next(t for t in ids if "7,5 mm stehend 1,4" in L.DEFS[t]["name"]); s = show(put(t, 30, 20)); ok("Drehkondensator", "850" in s.text() and "85" in s.text()); w.grab().save(OUT + "/drehko.png")
os._exit(0)
