"""Handbuch: Platzhalter, Verweise, Suche, Tasten, Sprache. Aufruf: python3 t150.py <Testkopie> new [Bildordner]"""
import sys, os, shutil, re, faulthandler
faulthandler.dump_traceback_later(120, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt150"); shutil.rmtree("/tmp/cfgt150", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
from PySide6.QtTest import QTest
from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QAction
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a))
app = QApplication([]); shots = sys.argv[3] if len(sys.argv) > 3 else None
ids = [t[0] for s in L.MANUAL for t in s[2]]; ok("Kennungen eindeutig", len(ids) == len(set(ids)))
for sec in L.MANUAL:
    for tid, _d, _e, de, en in sec[2]:
        f = lambda t, p: sorted(re.findall(p, t))
        ok(f"{tid}: gleiche Platzhalter und Verweise in beiden Sprachen", all(set(f(de, p)) == set(f(en, p)) for p in (r"\{[mktu]:[^{}]+\}", r"\[\[\w+\]\]")), set(f(de, r"\{[mktu]:[^{}]+\}")) ^ set(f(en, r"\{[mktu]:[^{}]+\}")))
        ok(f"{tid}: gleich viele Zwischenüberschriften, Punkte, Tabellenzeilen", all(len(re.findall(p, de, re.M)) == len(re.findall(p, en, re.M)) for p in (r"^## ", r"^- ", r"^\d\. ", r"^\| ", r"^    ")))
for lang in ("de", "en"):
    L.set_lang(lang); L.install_qt_translator(app); L.init_library(); w = L.MainWindow(); w.show(); app.processEvents(); miss = []
    for tid, _s, title, text in L.manual_topics(): L.manual_html(text, w, miss)
    ok(f"{lang}: alle Platzhalter gefunden", not miss, miss)
    f1 = next(a for a in w.findChildren(QAction) if a.shortcut().toString() == "F1"); ok(f"{lang}: F1 = Handbuch", f1.text() == L.T("Handbuch …"))
    keys = [a.shortcut().toString() for a in w.findChildren(QAction) if a.shortcut().toString()]; ok(f"{lang}: kein Kürzel doppelt", len(keys) == len(set(keys)), sorted(k for k in keys if keys.count(k) > 1))
    f1.trigger(); app.processEvents(); d = w._manual; ok(f"{lang}: offen, nicht modal", d.isVisible() and not d.isModal() and d.current == "start")
    raw = [t for t in d.topics if re.search(r"\{[mktu]:|\[\[[a-z]|\*\*|\{shortcuts", re.sub(r"<[^>]+>", "", d.topics[t][1]))]; ok(f"{lang}: keine rohe Auszeichnung", not raw, raw)
    body = d.topics["keys"][1]; text_keys = [a for a in w.findChildren(QAction) if a.shortcut().toString()]
    lost = [a.text() for a in text_keys if f">{L.html.escape(a.shortcut().toString(L.QKeySequence.NativeText), quote=False)}" not in body and a.shortcut().toString(L.QKeySequence.NativeText) not in body]; ok(f"{lang}: alle Kürzel in der Tabelle", not lost, lost)
    n0 = sum(not i.isHidden() for i in d.items.values())
    for q, want in {"de": (("kurzschluss", "check"), ("LOETSEITE", "view"), ("Tastenkürzel", "keys"), ("LM317", "lm317"), ("drucken", "print"), ("strg+k", None)), "en": (("short circuit", "check"), ("printing", "print"), ("toroid", "coils"))}[lang]:
        d.search.setText(q); app.processEvents(); ok(f"{lang}: Suche „{q}“ → {want}", (want is None or d.current == want) and d.hits and d.text.extraSelections(), (d.current, len(d.hits)))
    a = d.hit_no; QTest.keyClick(d.search, Qt.Key_Return); ok(f"{lang}: Enter = nächste Fundstelle, bleibt offen", d.isVisible() and (d.hit_no != a or len(d.hits) == 1))
    d.search.setText("xyzzy"); ok(f"{lang}: nichts gefunden", d.note.text() == L.T("Nichts gefunden.") and all(i.isHidden() for i in d.items.values()))
    d.search.clear(); ok(f"{lang}: Suche leer zeigt alles", sum(not i.isHidden() for i in d.items.values()) == n0 == len(ids) and not d.hits)
    d.show_topic("start"); d.text.anchorClicked.emit(QUrl("topic:check")); ok(f"{lang}: Verweis öffnet Thema", d.current == "check" and d.tree.currentItem() is d.items["check"])
    before = w.model.dump(); d.reject(); w.show_manual("print"); ok(f"{lang}: erneut öffnen mit Thema, Platine unverändert", d.isVisible() and d.current == "print" and w.model.dump() == before)
    if shots:
        for t in ("start", "keys", "filters", "json"): d.show_topic(t); app.processEvents(); d.grab().save(f"{shots}/{lang}_{t}.png")
        d.search.setText("Kurzschluss" if lang == "de" else "short circuit"); app.processEvents(); d.grab().save(f"{shots}/{lang}_suche.png")
    w.close()
ok("keine Fehler", not errs); os._exit(0)
