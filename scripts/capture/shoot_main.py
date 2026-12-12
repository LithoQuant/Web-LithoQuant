"""Current-build main window on Teapot 62-TpX-11: hero still + depth-zoom video frames."""
import os, sys
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
ROOT = "/home/kadek/Documents/software/LithoQuant"
sys.path.insert(0, ROOT); os.chdir(ROOT)
OUT = os.environ["OUT"]; PTX = os.environ["PTX"]
W, H = int(os.environ.get("WW", 1760)), int(os.environ.get("WH", 1000))
FRAMES = os.environ.get("FRAMES")
sys.argv = sys.argv[:1]
from PyQt5 import QtNetwork  # noqa
from PyQt5.QtWidgets import QApplication, QMessageBox, QDialog, QTreeWidgetItemIterator
app = QApplication.instance() or QApplication(sys.argv)
for k in ("information", "warning", "critical"):
    setattr(QMessageBox, k, staticmethod(lambda *a, **kw: QMessageBox.Ok))
QMessageBox.question = staticmethod(lambda *a, **k: QMessageBox.No)
QDialog.exec_ = lambda self: QDialog.Rejected
QMessageBox.exec_ = lambda self: QMessageBox.Ok
import faulthandler; faulthandler.dump_traceback_later(900, exit=True)
def pump(n=20):
    for _ in range(n): app.processEvents()
import main
import Core.project_units_ui as pui; pui.ASK_FOR_SYSTEM = False
mw = main.MainWindow(); mw.resize(W, H); mw.show(); pump(40)
from ProjectFile.EnhancedSaveLoad import EnhancedProjectLoad
print("load", EnhancedProjectLoad.load_complete_project(mw, PTX)[0])
pump(60)
try:
    mw._set_ribbon_collapsed(False)
except Exception as e:
    print("ribbon", e)
pump(20)
FT = 0.3048
tm = mw.track_manager
def window(top_ft, bot_ft):
    mw.plot_ctrl._set_depth_window(top_ft * FT, bot_ft * FT)
    try: tm.sync_formation_depth_range(top_ft * FT, bot_ft * FT)
    except Exception: pass
W_ = "62-TpX-11"
tree = mw.ListTree_Data
itr = QTreeWidgetItemIterator(tree); it = None
while itr.value():
    if itr.value().text(0) == "PHIE": it = itr.value(); break
    itr += 1
if it is not None:
    tree.setCurrentItem(it); tree.scrollToItem(it); pump(20)
try:
    mw.inspector.show_curve(W_, "Default", "PHIE (Dec)")
except Exception as e:
    print("insp", e)
tm.active_track_index = None
for t in tm.tracks:
    try: t['container'].set_active(False)
    except Exception: pass
window(2960, 3300); pump(60)
mw.grab().save(OUT + "/hero.png"); print("hero saved")
if FRAMES:
    import math
    os.makedirs(FRAMES, exist_ok=True)
    def ease(t): return 0.5 - 0.5 * math.cos(math.pi * t)
    seq = []
    seq += [(0, 6250)] * 18                                     # hold full well
    for i in range(1, 91):                                      # zoom into Sand A (log-space)
        e = ease(i / 90)
        top = 0 + (2960 - 0) * e
        span = math.exp(math.log(6250) + (math.log(340) - math.log(6250)) * e)
        seq.append((top, top + span))
    seq += [(2960, 3300)] * 24                                  # hold
    for i in range(1, 76):                                      # slow pan through the sand
        e = ease(i / 75)
        top = 2960 + 160 * e
        seq.append((top, top + 340))
    seq += [(3120, 3460)] * 18
    for n, (a, b) in enumerate(seq):
        window(a, b); pump(6)
        mw.grab().save(f"{FRAMES}/f{n:04d}.png")
    print("frames", len(seq))
