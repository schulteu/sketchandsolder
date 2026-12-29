"""Hilfe > Bibliotheken und Updates: Liste, Versionsvergleich, Auswertung mit lokalem Testserver, DE/EN.
Aufruf: python3 t280.py <Testkopie> new [Bildordner]; mit LIVE=1 zusätzlich echte Abfrage bei pypi.org und nuget.org"""
import sys, os, shutil, faulthandler, json, ast, threading, http.server
from datetime import date
faulthandler.dump_traceback_later(110, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt280"); shutil.rmtree("/tmp/cfgt280", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
from PySide6.QtTest import QTest
from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QAction
def ok(n, c, x=""): print(("ok   " if c else "FAIL ") + n, x if not c else "", flush=True)
errs = []; sys.excepthook = lambda *a: (errs.append(a), sys.__excepthook__(*a)); OUT = sys.argv[3] if len(sys.argv) > 3 else None
tree = ast.parse(open(L.__file__, encoding="utf-8").read())
mods = {(a.name if isinstance(n, ast.Import) else n.module).split(".")[0] for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom)) for a in n.names}
ok("Liste passt zu den Importen im Quelltext", mods == set(L.STDLIB_USED) | {"PySide6", "shiboken6"}, mods ^ (set(L.STDLIB_USED) | {"PySide6", "shiboken6"}))
K = L.lib_version_key
ok("Versionen", K("6.10.0") > K("6.9.3") and K("6.12") == K("6.12.0") and K("6.8.2.1") > K("6.8.2") and K("6.12.0rc1") is None and K("3.15.0-b1") is None and K("") is None)
S = L.lib_spec_ok
ok("Bedingungen", S("<3.16,>=3.10", "3.13.2") and not S("<3.14,>=3.9", "3.14.0") and not S("<3.14", "3.14.3") and S("", "3.9") and S(None, "3.9") and S("!=3.9.0, >=3.8", "3.9.1") and S("==3.*", "3.9") and not S("!=3.9.*", "3.9.4")
   and S("~=3.10", "3.13") and not S("~=3.10", "4.0") and not S("~=3.10.2", "3.11") and not S("quatsch", "3.13") and S("<4", "3.13.2"))
f = lambda r=">=3.10", y=False: [{"yanked": y, "requires_python": r}]
rel = {"6.9.0": f(), "6.13.0": f(">=3.99"), "6.14.0": f(y=True), "6.15.0rc1": f(), "6.16.0": [], "6.12.1": f("<3.99,>=3.10")}
ok("Neueste passende", L.lib_latest({"releases": rel}, "3.13.2") == ("6.12.1", "<3.99,>=3.10"))
vul = [{"id": "PYSEC-1", "aliases": ["CVE-2030-1"], "details": "<b>böse</b>\n" + "x" * 300, "fixed_in": ["99.0"], "link": "https://osv.dev/x'y", "summary": None, "withdrawn": None},
       {"id": "GHSA-1", "aliases": ["CVE-2030-1", "PYSEC-1"], "details": "doppelt"}, {"id": "GHSA-2", "withdrawn": "2030"}, {"id": "GHSA-3", "link": "javascript:x"}]
v = L.lib_vulns({"vulnerabilities": vul}); ok("Lücken: doppelte und zurückgezogene fehlen", [x[0][0] for x in v] == ["CVE-2030-1", "GHSA-3"] and v[1][3] == "" and len(v[0][1]) < 210, v)
P = L.python_support; d = date(2026, 12, 25)
ok("Python-Pflege", [P(x, d, True)[0] for x in ("3.10.11", "3.12.10", "3.13.2", "3.14.3", "3.15.0", "3.16.0")] == ["eol", "source", "source", "ok", "ok", ""] and P("3.12.3", d, False) == ("ok", "10/2028") and P("3.10.1", date(2026, 10, 31), True)[0] == "source")
base, pre = (sys.prefix, sys.base_prefix); exe = sys.executable
sys.prefix = "/venv"; sys.executable = "/a b/pythonw.exe"; ok("Befehl", L.lib_update_command(["x", "y"]) == '"/a b/python.exe" -m pip install --upgrade x y'); sys.prefix, sys.executable = base, exe

REPLY = {}
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        code, body = REPLY.get(self.path, (404, "{}")); SEEN.append((self.path, self.headers.get("User-Agent"))); b = body.encode()
        self.send_response(code); self.send_header("Content-Length", str(len(b))); self.end_headers()
        try: self.wfile.write(b)
        except OSError: pass                                # Fenster wurde während der Abfrage geschlossen
    def log_message(self, *a): pass
SEEN = []; srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
real = L.PYPI_URL, L.PYTHON_VERSIONS_URL; u = f"http://127.0.0.1:{srv.server_port}/"; L.PYPI_URL, L.PYTHON_VERSIONS_URL = u, u + "py"
app = QApplication([]); L.init_library(); ES, SH = "PySide6-Essentials", "shiboken6"; ver = dict((n, v) for n, v, _ in L.lib_rows()); plat = sys.platform
ok("Bibliotheken gefunden", list(ver)[:3] == ["Python", ES, SH] and ver[ES] == L.PySide6.__version__, ver)
def serve(name, newest, vulns=()):
    REPLY[f"/{name}/json"] = (200, json.dumps({"releases": {ver[name]: f(), newest: f(">=3.10,<3.99")}})); REPLY[f"/{name}/{ver[name]}/json"] = (200, json.dumps({"vulnerabilities": list(vulns)}))
def run(dlg):
    dlg.check.click(); n = 0
    while dlg.replies and n < 600: QTest.qWait(50); n += 1
    return [dlg.tab.item(r, 3).data(Qt.UserRole) for r in range(3)], dlg.info.toPlainText()
L.platform.python_version = lambda: PY
for lang in ("de", "en"):
    L.set_lang(lang); w = L.MainWindow(); w.show(); T = L.T; got = []; before = w.model.dump(); PY = "3.14.3"
    act = next(a for a in w.findChildren(QAction) if a.text() == T("Bibliotheken und Updates …")); SEEN.clear()
    def look():
        z = app.activeModalWidget(); got.append((type(z).__name__, z.tab.rowCount(), z.tab.item(0, 1).text())); z.help_btn.click(); got.append(z._manual.current); z.reject()
    QTimer.singleShot(200, look); act.trigger(); ok(f"{lang}: Menü, Hilfe", got[0][0] == "LibrariesDialog" and got[0][2] == "3.14.3" and got[1] == "updates", got); ok(f"{lang}: ohne Knopfdruck keine Abfrage", not SEEN)
    REPLY.clear(); REPLY["/py"] = (200, json.dumps({"versions": ["3.13.17", "3.14.3", "3.14.10", "3.14.11-rc1", "3.15.3", "3.16.0-a3"]}))
    def case(name, py, platf, kinds, words=(), cmd=False, absent=()):
        global PY
        PY = py; sys.platform = platf; z = L.LibrariesDialog(w); z.show(); k, t = run(z); sys.platform = plat
        ok(f"{lang}: {name}", k == kinds and all(T(x) in t for x in words) and not any(T(x) in t for x in absent) and z.cmd.isVisible() == cmd and z.check.isEnabled(), (k, t, z.cmd.isVisible()))
        QTest.qWait(30); (z.grab().save(f"{OUT}/{lang}_{name.replace(' ', '_')}.png") if OUT else None); return z
    allok = "Alles ist aktuell, es sind keine Sicherheitslücken gemeldet."
    for n in (ES, SH): serve(n, ver[n])
    case("alles aktuell", "3.14.10", "win32", ["ok"] * 3, [allok]); case("Linux", "3.14.3", "linux", ["ok"] * 3, [allok])
    ok(f"{lang}: Kennung nennt nur das Programm", {a for _p, a in SEEN} == {f"SketchAndSolder/{L.VERSION}"}, SEEN)
    z = case("Python-Update", "3.14.3", "win32", ["update", "ok", "ok"], absent=[allok]); ok(f"{lang}: 3.14.10, keine Vorabversion", z.tab.item(0, 2).text() == "3.14.10")
    case("Python nur Quelltext", "3.13.17", "win32", ["update", "ok", "ok"]); z = case("Python ohne Pflege", "3.10.11", "win32", ["bad", "ok", "ok"], absent=[allok]); ok(f"{lang}: 3.15.3 empfohlen", "3.15.3" in z.info.toPlainText())
    case("Python unbekannt", "3.16.0", "win32", ["error", "ok", "ok"], absent=[allok])
    serve(ES, "98.1"); sys.prefix = "/venv"; z = case("Modul-Update", "3.14.10", "win32", ["ok", "update", "ok"], cmd=True, absent=[allok]); z.copy.click()
    ok(f"{lang}: Befehl kopiert", app.clipboard().text() == z.cmd.text() and z.cmd.text().endswith(f"--upgrade {ES} {SH}") or len(ver) > 3, z.cmd.text())
    serve(ES, "98.1", vul); z = case("Luecke", "3.14.10", "win32", ["ok", "bad", "ok"], ["Gemeldete Sicherheitslücken"], cmd=True, absent=[allok]); ok(f"{lang}: fremder Text bleibt Text", "<b>böse</b>" in z.info.toPlainText() and "javascript" not in z.info.toHtml()); sys.prefix = base
    serve(ES, ver[ES], vul); case("Luecke ohne Update", "3.14.10", "win32", ["ok", "bad", "ok"], ["Gemeldete Sicherheitslücken"], absent=[allok])
    serve(ES, ver[ES]); del REPLY[f"/{ES}/{ver[ES]}/json"]; case("Luecken nicht abrufbar", "3.14.10", "win32", ["ok", "error", "ok"], absent=[allok])
    for bad in ("<html>", "[]", '{"releases": 5, "vulnerabilities": 5}', '{"releases": {"1.0": [5]}, "vulnerabilities": [{}]}', '{"releases": null, "versions": null}'):
        for n in (ES, SH): REPLY[f"/{n}/json"] = REPLY[f"/{n}/{ver[n]}/json"] = (200, bad)
        case("Unsinn " + bad[:8].strip("<{>"), "3.14.10", "win32", ["ok", "error", "error"], absent=[allok])
    save = dict(REPLY); REPLY.clear(); case("offline", "3.14.10", "win32", ["error"] * 3, absent=[allok]); REPLY.update(save)
    z = L.LibrariesDialog(w); z.show(); z.check.click(); z.reject(); QTest.qWait(200); ok(f"{lang}: Schließen während der Prüfung", not z.replies)
    ok(f"{lang}: Platine unverändert", w.model.dump() == before); w.close()
if os.environ.get("LIVE"):
    from PySide6.QtNetwork import QNetworkProxyFactory
    QNetworkProxyFactory.setUseSystemConfiguration(True); L.PYPI_URL, L.PYTHON_VERSIONS_URL = real; L.set_lang("de"); PY = "3.14.3"; sys.platform = "win32"; z = L.LibrariesDialog(); z.show(); print("LIVE", *run(z)); print([z.tab.item(r, 2).text() for r in range(z.tab.rowCount())])
    if OUT: z.grab().save(f"{OUT}/live.png")
ok("keine Fehler", not errs); sys.stdout.flush(); os._exit(0)
