"""Fassung drehen und spiegeln: eingestecktes IC geht mit. Aufruf: python3 t146.py <Testkopie> new"""
import sys, os, shutil, faulthandler
faulthandler.dump_traceback_later(90, exit=True)
os.environ.update(QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME="/tmp/cfgt146"); shutil.rmtree("/tmp/cfgt146", ignore_errors=True); sys.path.insert(0, sys.argv[1])
import SketchAndSolder as L
from PySide6.QtWidgets import QApplication
def ok(n, c): print(("ok   " if c else "FAIL ") + n, flush=True)
app = QApplication([]); w = L.MainWindow(); w.show(); app.processEvents(); m, v = w.model, w.view
def put(tid, x, y, p=None, rot=0):
    c = v.make_comp((tid, "XIC" if "socket" in tid else "IC", tid, p or {}), x, y, rot, value="X"); m.next_id += 1; m.components.append(c); return c["id"]
def fresh(n=8, ic="opamp_ne5532_dip8", x=18, y=12, dx=0, rot=0):
    m.reset(39, 27, 100, 70); s = put("ic_socket_narrow", x, y, {"n": n}, rot); i = put(ic, x + dx, y, None, rot); m.commit(); v.sels = [("c", s)]; v.refresh(); return s, i
def st(c): c = m.comp(c); return c["x"], c["y"], c["rot"], bool(c.get("mir"))
def seated(s, i): return L.seated_ics(m, m.comp(s)) == [m.comp(i)]
def pins(c): return L.comp_pins(m.comp(c))
s, i = fresh(); a = st(s); seq = []
for _ in range(4): v.rotate(2); seq.append(st(s) == st(i) and seated(s, i) and pins(s) == pins(i))
ok("Vier Vierteldrehungen: immer eingesteckt, zurück am Start", all(seq) and st(s) == a)
s, i = fresh(); v.rotate(2); x = pins(s); m.reset(39, 27, 100, 70); s = put("ic_socket_narrow", 18, 12, {"n": 8}); m.commit(); v.sels = [("c", s)]; v.rotate(2); ok("Fassung dreht wie ohne IC", pins(s) == x)
s, i = fresh(); seq = [(v.rotate(1), seated(s, i))[1] for _ in range(8)]; ok("Acht 45°-Schritte: eingesteckt und zurück", all(seq) and st(s) == st(i) == a)
s, i = fresh(); v.rotate(-2); ok("Gegen den Uhrzeigersinn", st(s) == st(i) and st(s)[2] == 6 and seated(s, i)); v.undo(); ok("Ein Rückgängig-Schritt", st(s) == st(i) == a)
for dx in (0, 3):
    s, i = fresh(14, "opamp_tl072_dip8", dx=dx); b = st(i); seq = [(v.rotate(2), seated(s, i))[1] for _ in range(4)]; ok(f"Kleineres IC, Versatz {dx}: Vierteldrehungen", all(seq) and st(i) == b)
    s, i = fresh(14, "opamp_tl072_dip8", dx=dx); [v.rotate(1) for _ in range(8)]; ok(f"Kleineres IC, Versatz {dx}: acht 45°-Schritte zurück am Start", st(i) == b and seated(s, i))
    for vert in (False, True):
        s, i = fresh(14, "opamp_tl072_dip8", dx=dx); p = set(pins(s)); v.mirror_sel(vert); q = seated(s, i) and set(pins(s)) == p and st(s)[3] and st(i)[3]; v.mirror_sel(vert); ok(f"Kleineres IC, Versatz {dx}: Spiegeln {'senkrecht' if vert else 'waagerecht'} und zurück", q and seated(s, i) and st(i)[:3] == b[:3] and not st(i)[3])
for rot in range(8):
    s, i = fresh(rot=rot)
    for vert in (False, True): v.mirror_sel(vert); q = seated(s, i) and pins(s) == pins(i); ok(f"Spiegeln bei {rot * 45}° {'senkrecht' if vert else 'waagerecht'}", q)
s, i = fresh(); v.sels = [("c", i)]; v.rotate(2); ok("IC allein gedreht: Fassung bleibt", st(s) == a and st(i)[2] == 2)
s, i = fresh(); v.sels = [("c", i)]; v.mirror_sel(); ok("IC allein gespiegelt: Fassung bleibt", st(s) == a and st(i)[3])
s, i = fresh(x=0, y=0); b = st(i); v.rotate(2); ok("Am Rand nicht möglich: beide unverändert", st(s) == st(i) == b)
s, i = fresh(); v.sels = [("c", s), ("c", i)]; v.rotate(2); ok("Beide markiert: nur einmal gedreht", st(s)[2] == st(i)[2] == 2 and seated(s, i))
s, i = fresh(); o = put("opamp_tl072_dip8", 28, 12); m.commit(); v.rotate(2); ok("Fremdes IC bleibt", st(o) == (28, 12, 0, False)); v.sels = [("c", s), ("c", o)]; v.rotate(2); ok("Mehrfachauswahl mit Fassung: IC dreht mit", seated(s, i) and st(o)[2] == 2)
ok("Auswahl unverändert", v.sels == [("c", s), ("c", o)]); os._exit(0)
