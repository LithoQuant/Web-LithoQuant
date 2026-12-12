"""Record a real AI agent session in the LithoQuant window (frames + chat
timeline). The agent side calls lqapi tools in a thread, as the MCP server
does; the window answers over the live link. Run under xvfb, 1366x960."""
import json, os, pathlib, sys, tempfile, threading, time
REPO = "/home/kadek/Documents/software/LithoQuant"
DATA = pathlib.Path("/home/kadek/Documents/ITS/LithoQuant_Marketing_2026-10/source/manual/data")
OUT = pathlib.Path(os.environ["SHOTS"]); OUT.mkdir(parents=True, exist_ok=True)
FR = OUT / "frames"; FR.mkdir(exist_ok=True)
WORK = pathlib.Path(tempfile.mkdtemp(prefix="agent_film_", dir=str(OUT)))
os.environ["LITHOQUANT_LIVE_LINK_DIR"] = str(WORK / "live_link")
sys.path.insert(0, REPO); os.chdir(REPO)
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import QApplication, QDialog, QFileDialog, QMessageBox
app = QApplication(sys.argv[:1])
for k in ("information", "warning", "critical"):
    setattr(QMessageBox, k, staticmethod(lambda *a, **kw: QMessageBox.Ok))
QFileDialog.getSaveFileName = staticmethod(lambda *a, **k: ("", ""))
from Core.ui_theme import (PLOT_TOOLBAR_QSS, UI_FONT, UI_FONT_PT, apply_light_palette,
                           build_stylesheet, install_plot_toolbar_icon_theme, register_fonts)
apply_light_palette(app); install_plot_toolbar_icon_theme()
if register_fonts():
    app.setFont(QFont(UI_FONT, UI_FONT_PT))
app.setStyleSheet(build_stylesheet() + PLOT_TOOLBAR_QSS)
from File.WellImportDialog import WellImportDialog
def _accept(self):
    self.depth_unit_combo.setCurrentText("M"); self.accept_dialog(); return self.result()
WellImportDialog.exec_ = _accept
QDialog.exec_ = lambda self: QDialog.Rejected
QMessageBox.question = staticmethod(lambda *a, **kw: QMessageBox.Yes)
import Core.project_units_ui as pui
pui.choose_system = lambda *a, **k: "SI"
from Core.Controllers import FileImportController as FIC
FIC.AUTO_STANDARD_LAYOUT = True
import main
from Licensing.license_manager import LicenseManager
LicenseManager.has_module = lambda self, m: True
import numpy as np
from matplotlib.backend_bases import MouseEvent

def pump(n=20):
    for _ in range(n):
        app.processEvents(); time.sleep(0.003)

chat, frames = [], []
state = {"typing": False}
screen = app.primaryScreen()
def snap(hold=1):
    pump(6)
    from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
    for w in app.topLevelWidgets():
        if w.isVisible():
            for cv in w.findChildren(FigureCanvasQTAgg):
                if cv.isVisible():
                    cv.draw()
    pump(4)
    p = FR / f"k{len(frames):04d}.png"
    screen.grabWindow(0).save(str(p))
    frames.append({"img": p.name, "chat": len(chat), "typing": state["typing"], "hold": hold})

def say(who, text, hold=40, rows=None, typing=24):
    if who == "agent" and typing:
        state["typing"] = True; snap(typing); state["typing"] = False
    chat.append({"who": who, "text": text, "rows": rows}); snap(hold)

def in_thread(fn, tick, *a, **k):
    out = {}
    def run():
        try: out["v"] = fn(*a, **k)
        except BaseException as e: out["e"] = e
    t = threading.Thread(target=run, daemon=True); t.start()
    end = time.monotonic() + 180
    while t.is_alive() and time.monotonic() < end:
        app.processEvents(); tick(); time.sleep(0.004)
    if "e" in out: raise out["e"]
    return out["v"]

def center(w):
    for _ in range(4):
        pump(5)
        g = mw.frameGeometry()
        f = w.frameGeometry()
        w.move(max(0, g.x() + (g.width() - f.width()) // 2), max(0, g.y() + (g.height() - f.height()) // 2))
    print('dialog geometry', w.frameGeometry(), w.minimumSize(), flush=True)

mw = main.MainWindow(); mw.move(0, 0); mw.resize(1600, 1000); mw.show(); pump(40); print("mw", mw.frameGeometry(), mw.minimumSize(), flush=True)
mw.load_file(str(DATA / "WELLGOOD-1.LAS")); pump(40)
mw.wells["WELLGOOD-1"]["well_info"]["formation_tops"] = [
    {"name": "UPP-SS", "top_depth": 1525.0, "base_depth": 1580.0},
    {"name": "MID-SS", "top_depth": 1580.0, "base_depth": 1649.0},
    {"name": "LOW-SS", "top_depth": 1649.0, "base_depth": 1676.0}]
mw.open_well_tab("WELLGOOD-1"); pump(40)
try:
    mw.add_triple_combo_to_current_tab()
except Exception as e:
    print("triple", e); mw.track_manager.add_triple_combo(quiet=True)
pump(40)
print("tracks", len(mw.track_manager.tracks), flush=True)
try:
    mw.track_manager.ensure_formation_track(); mw.track_manager.update_formation_display()
    mw.log_plot_widget.set_formation_tops(mw.wells["WELLGOOD-1"]["well_info"]["formation_tops"])
except Exception as e:
    print("tops display", e)
pump(20)
from ProjectFile.EnhancedSaveLoad import EnhancedProjectSave
ptx = WORK / "Demo.ptx"
ok, msg = EnhancedProjectSave.save_complete_project(mw, str(ptx)); assert ok, msg
mw.current_project_file = str(ptx)
mw.live_link_action.setChecked(True); assert mw._live_link.running
pump(20)
from lqapi import tools
from lqapi.session import Session
session = Session(roots=[str(WORK)])
handle = tools.open_project(session, str(ptx))["project"]
noop = lambda: None

snap(30)
say("user", "Work out Vshale from GR on WELLGOOD-1, zone by zone on the Formation Tops. "
            "I want to pick the shale lines myself.", 45)
say("agent", "Moving your LithoQuant window to the MID-SS zone, 1580 to 1649 m.", 10)
in_thread(tools.gui_goto_depth, noop, session, top=1572.0, base=1657.0, well="WELLGOOD-1")
snap(45)
p = tools.run_operation(session, handle, "WELLGOOD-1", "vsh.gr", zone_set="Formation Tops",
                        outside_zones=True)
per = {z["zone"]: {v["key"]: v["value"] for v in z["values"]} for z in p["items"][0]["per_zone"]}
print("proposed", per, flush=True)
rows = [["Zone", "Clean", "Shale"]] + [[z, f"{per[z]['gr_min']:.2f}", f"{per[z]['gr_max']:.2f}"]
                                       for z in ("UPP-SS", "MID-SS", "LOW-SS")]
say("agent", "LithoQuant proposes these GR lines from each zone's own P5 and P95. "
             "Nothing is stored yet. Keep them, or pick them yourself?", 70, rows=rows)
say("user", "The MID-SS shale line looks high to me. Let me pick it in the window.", 35)
say("agent", "Opening the GR histogram over your LithoQuant window. Drag a line, then press "
             "Send to agent.", 15)

from Core.agent_pick import AgentPickDialog
st = {"done": False, "new": None}
def pick_tick():
    req = mw._live_link.pending_request(); dlg = None if req is None else req.dialog
    if st["done"] or not isinstance(dlg, AgentPickDialog) or not dlg.isVisible():
        return
    st["done"] = True
    dlg.resize(1000, 860); center(dlg); pump(20)
    snap(30)
    dlg.select_zone("MID-SS"); pump(10); center(dlg); snap(30)
    tab = dlg.tab; tab.canvas.draw(); ax = tab.plot.ax
    def ev(name, v):
        px, py = ax.transData.transform((v, np.mean(ax.get_ylim())))
        return MouseEvent(name, tab.canvas, px, py, button=1)
    frm = float(dlg.adapter.get("gr_max")); to = round(per["MID-SS"]["gr_max"] - 9.0, 1)
    st["new"] = to
    tab._on_press(ev("button_press_event", frm))
    for i in range(1, 25):
        v = frm + (to - frm) * (0.5 - 0.5 * np.cos(np.pi * i / 24))
        tab._on_motion(ev("motion_notify_event", v)); snap(2)
    tab._on_release(ev("button_release_event", to)); snap(25)
    chat.append({"who": "event", "text": f"In LithoQuant: you move the MID-SS shale line to {to} "
                 "and press Send to agent."}); snap(40)
    dlg.send_button.click()
out = in_thread(tools.gui_pick, pick_tick, session, p["proposal"])
snap(10)
say("agent", "Got your pick. LithoQuant now shows the whole calculation with your line, and "
             "every value says where it came from. Please confirm it in the window.", 25)

from PyQt5.QtGui import QTextCursor
from PyQt5.QtWidgets import QTextEdit
st2 = {"done": False}
def confirm_tick():
    req = mw._live_link.pending_request(); box = None if req is None else req.dialog
    if st2["done"] or box is None or not box.isVisible() or isinstance(box, QDialog) \
            and not isinstance(box, QMessageBox):
        return
    st2["done"] = True
    pump(20); center(box); pump(10); snap(35)
    text = box.findChild(QTextEdit)
    if text is not None:
        doc = text.document(); start = doc.find("zone MID-SS (")
        cur = QTextCursor(doc); cur.setPosition(start.position()); text.setTextCursor(cur)
        bar = text.verticalScrollBar(); target = bar.value()
        cur2 = QTextCursor(doc); cur2.setPosition(0); text.setTextCursor(cur2); bar.setValue(0)
        text.setTextCursor(cur); target = text.cursorRect().top() + bar.value() - 6
        text.setTextCursor(cur2); bar.setValue(0); pump(4)
        for i in range(1, 19):
            bar.setValue(int(target * (0.5 - 0.5 * np.cos(np.pi * i / 18)))); snap(2)
    snap(45)
    chat.append({"who": "event", "text": "In LithoQuant: you choose Confirm these values."}); snap(30)
    next(b for b in box.buttons() if b.objectName() == "agent_request_run").click()
ran = in_thread(tools.confirm_run, confirm_tick, session, out["proposal"], confirm="window")
print("ran", json.dumps(ran.get("output", {}), default=str)[:600], flush=True)
snap(6)
say("agent", "Stored Vsh_Linear in set Vshale, and your MID-SS lines are saved with the well.", 30)
say("user", "Check the shale on the neutron-density crossplot too. I want to place the shale "
            "point myself.", 35)
ND = {"point_units": "rhob", "density_input": "rhob", "matrix": "Sandstone", "rho_f": 1.0}
_cols = tools._frame(session, handle, "WELLGOOD-1").curve_columns
_ref = lambda m: next(c for c in _cols if c.split(" ")[0].upper() == m)
sc = tools.sample_curves(session, handle, "WELLGOOD-1", [_ref("GR"), _ref("NPHI"), _ref("RHOB")], top=1500, base=1700)
arr = np.array([[np.nan if v is None else float(v) for v in r[1:4]] for r in sc["rows"]], float)
arr = arr[np.all(np.isfinite(arr), axis=1)]
shaly = arr[arr[:, 0] >= np.percentile(arr[:, 0], 90)]
nsh, dsh = round(float(np.median(shaly[:, 1])), 3), round(float(np.median(shaly[:, 2])), 3)
print("shale start", nsh, dsh, len(shaly), flush=True)
p2 = tools.run_operation(session, handle, "WELLGOOD-1", "vsh.nd",
                         params=dict(ND, nphi_sh=nsh, dens_sh=dsh))
say("agent", f"No clay model is saved for this well yet, so I read the logs: at the shaliest "
             f"levels (GR above its P90) the median is NPHI {nsh:.3f} and RHOB {dsh:.3f} g/cc. "
             "That is my starting shale point. Opening the neutron-density crossplot over "
             "your window.", 50)
st4 = {"done": False, "to": None}
def nd_tick():
    req = mw._live_link.pending_request(); dlg = None if req is None else req.dialog
    if st4["done"] or not isinstance(dlg, AgentPickDialog) or not dlg.isVisible():
        return
    st4["done"] = True
    dlg.resize(1000, 860); center(dlg); pump(20); snap(40)
    tab = dlg.tab; tab.canvas.draw(); ax = tab.plot.ax
    _k, line = tab.plot.handles["shale"]
    x0, y0 = float(np.ravel(line.get_data()[0])[0]), float(np.ravel(line.get_data()[1])[0])
    x1, x0lim = ax.get_xlim(); ylo, yhi = sorted(ax.get_ylim())
    to = (round(x0 - 0.03, 4), round(min(yhi - 0.02, y0 + 0.03), 3))
    st4["to"] = to
    def ev(name, x, y):
        px, py = ax.transData.transform((x, y))
        return MouseEvent(name, tab.canvas, px, py, button=1)
    tab._on_press(ev("button_press_event", x0, y0))
    for i in range(1, 25):
        f = 0.5 - 0.5 * np.cos(np.pi * i / 24)
        tab._on_motion(ev("motion_notify_event", x0 + (to[0] - x0) * f, y0 + (to[1] - y0) * f)); snap(2)
    tab._on_release(ev("button_release_event", *to)); snap(30)
    got = dlg.picked().get("whole") or {}
    print("nd picked", got, flush=True)
    chat.append({"who": "event", "text": "In LithoQuant: you drag the shale point to NPHI "
                 f"{got.get('nphi_sh', to[0])} and RHOB {got.get('dens_sh', to[1])}, then press "
                 "Send to agent."}); snap(40)
    dlg.send_button.click()
out2 = in_thread(tools.gui_pick, nd_tick, session, p2["proposal"])
snap(10)
say("agent", "Got your shale point. LithoQuant lists the whole calculation again; please "
             "confirm it in the window.", 25)
st5 = {"done": False}
def nd_confirm_tick():
    req = mw._live_link.pending_request(); box = None if req is None else req.dialog
    if st5["done"] or box is None or not box.isVisible() or isinstance(box, QDialog) \
            and not isinstance(box, QMessageBox):
        return
    st5["done"] = True
    pump(20); center(box); pump(10); snap(50)
    chat.append({"who": "event", "text": "In LithoQuant: you choose Confirm these values."}); snap(30)
    next(b for b in box.buttons() if b.objectName() == "agent_request_run").click()
ran2 = in_thread(tools.confirm_run, nd_confirm_tick, session, out2["proposal"], confirm="window")
print("ran2", json.dumps(ran2.get("output", {}), default=str)[:600], flush=True)
snap(6)
say("agent", "Stored the neutron-density Vshale, and your shale point is saved as the well's "
             "N-D clay model. Your project file is untouched: I'm writing a working copy beside "
             "it and asking the window to open it.", 30)
wc = tools.save_working_copy(session, handle)
print("working copy", wc, flush=True)
path = wc.get("path") or wc.get("working_copy") or next(v for v in wc.values() if isinstance(v, str) and v.endswith(".ptx"))
st3 = {"done": False}
def open_tick():
    req = mw._live_link.pending_request(); box = None if req is None else req.dialog
    if st3["done"] or box is None or not box.isVisible():
        return
    st3["done"] = True
    pump(20); center(box); pump(10); snap(50)
    names = [b.objectName() for b in box.buttons()]
    key = "agent_request_open" if "agent_request_open" in names else "agent_request_save_open"
    label = next(b.text() for b in box.buttons() if b.objectName() == key)
    chat.append({"who": "event", "text": f"In LithoQuant: you choose {label}."}); snap(25)
    next(b for b in box.buttons() if b.objectName() == key).click()
opened = in_thread(tools.gui_open_project, open_tick, session, path=path)
print("opened", opened, flush=True)
pump(60); mw.move(0, 0); mw.resize(1600, 1000); pump(40); snap(20)
curve = None
for name in mw.wells["WELLGOOD-1"]["well_df"].columns:
    if str(name).startswith("Vsh_Linear"):
        curve = str(name)
print("curve in window", curve, flush=True)
nd_name = (ran2.get("output") or {}).get("stored") or (ran2.get("output") or {}).get("name") or "Vsh_ND"
print("nd curve", nd_name, flush=True)
try:
    in_thread(tools.gui_show_curves, noop, session, ["Vsh_Linear", nd_name],
              track_name="Vshale (AI agent)", well="WELLGOOD-1")
except Exception as e:
    print("show_curves", e, flush=True)
    in_thread(tools.gui_show_curves, noop, session, ["Vsh_Linear"], track_name="Vshale (AI agent)", well="WELLGOOD-1")
pump(30)
in_thread(tools.gui_goto_depth, noop, session, top=1520.0, base=1680.0, well="WELLGOOD-1")
pump(30); snap(20)
say("agent", "Both Vshale curves are on a new track beside your logs: GR in one colour, "
             "neutron-density in the other.", 45)
say("user", "How do the two compare in each zone?", 30)
try:
    _cols = tools._frame(session, handle, "WELLGOOD-1").curve_columns
    print("vsh cols", [c for c in _cols if c.startswith("Vsh")], flush=True)
    _v = lambda m: next(c for c in _cols if c.split(" ")[0] == m)
    cs = tools.curve_stats(session, handle, "WELLGOOD-1", [_v("Vsh_Linear"), _v(nd_name.split(" ")[0])], zone_set="Formation Tops")
    print("stats", json.dumps(cs, default=str)[:1200], flush=True)
    mean = {}
    for r in cs["stats"]:
        z = str(r["scope"]).split(" ")[0]
        if z in ("UPP-SS", "MID-SS", "LOW-SS"):
            mean[(r["curve"].split(" ")[0], z)] = r["mean"]
    srows = [["Zone", "GR", "N-D"]]
    for z in ("UPP-SS", "MID-SS", "LOW-SS"):
        srows.append([z, f"{mean[('Vsh_Linear', z)]:.3f}", f"{mean[(nd_name.split(' ')[0], z)]:.3f}"])
    say("agent", "Mean Vshale from the two stored curves, zone by zone (v/v):", 75, rows=srows)
except Exception as e:
    import traceback; traceback.print_exc()
    print("stats failed", repr(e), flush=True)
say("user", "Good. Porosity next.", 28)
say("agent", "I'll ask LithoQuant for a density-neutron porosity proposal on the same zones, and "
             "show you every value before anything is stored.", 110)
json.dump({"frames": frames, "chat": chat}, open(OUT / "timeline.json", "w"), indent=1)
print("frames", len(frames), "seconds", sum(f["hold"] for f in frames) / 20, flush=True)
session.close_all(); mw.live_link_action.setChecked(False); pump()
os._exit(0)
