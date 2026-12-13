"""GWD / mud gas chromatography window on the gas well (renamed WELL-A)."""
import os, sys, pathlib, time, json
REPO = "/home/kadek/Documents/software/LithoQuant"
OUT = pathlib.Path(os.environ["SHOTS"]); OUT.mkdir(parents=True, exist_ok=True)
SRC = os.environ["GASFILE"]
sys.path.insert(0, REPO); os.chdir(REPO)
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import QApplication, QDialog, QMessageBox
app = QApplication(sys.argv[:1])
for k in ("information", "warning", "critical"):
    setattr(QMessageBox, k, staticmethod(lambda *a, **kw: QMessageBox.Ok))
QMessageBox.question = staticmethod(lambda *a, **kw: QMessageBox.Yes)
from Core.ui_theme import (PLOT_TOOLBAR_QSS, UI_FONT, UI_FONT_PT, apply_light_palette,
                           build_stylesheet, install_plot_toolbar_icon_theme, register_fonts)
apply_light_palette(app); install_plot_toolbar_icon_theme()
if register_fonts(): app.setFont(QFont(UI_FONT, UI_FONT_PT))
app.setStyleSheet(build_stylesheet() + PLOT_TOOLBAR_QSS)
import Core.project_units_ui as pui
pui.ASK_FOR_SYSTEM = False; pui.choose_system = lambda *a, **k: "SI"
from File.WellImportDialog import WellImportDialog
def _accept(self):
    try: self.depth_unit_combo.setCurrentText("FT")
    except Exception: pass
    self.accept_dialog(); return self.result()
WellImportDialog.exec_ = _accept
QDialog.exec_ = lambda self: QDialog.Rejected
import main
from Licensing.license_manager import LicenseManager
LicenseManager.has_module = lambda self, m: True
def pump(n=30):
    for _ in range(n): app.processEvents(); time.sleep(0.004)
mw = main.MainWindow(); mw.resize(1600, 950); mw.show(); pump()
mw.load_file(SRC); pump(60)
print("wells", list(mw.wells), flush=True)
name = list(mw.wells)[0]
w = mw.wells[name]
print("cols", list(w["well_df"].columns)[:60], w.get("depth_column"), flush=True)
mw.open_well_tab(name) if hasattr(mw, "open_well_tab") else None; pump(40)
mw.open_gwd_analysis(); pump(60)
dlg = mw._gwd_dialog
dlg.resize(1720, 1000); dlg.show(); pump(40)
cols = {c.split(" ")[0].upper(): c for c in dlg.engine._source_df.columns} if dlg.engine._source_df is not None else {}
print("src", dlg._src_combo.currentText(), list(cols)[:10], flush=True)
m = {"iC4": None, "iC5": None}
for logical, key in (("C1", "C1"), ("C2", "C2"), ("C3", "C3"), ("nC4", "C4"), ("nC5", "C5"),
                     ("C6", "C6"), ("C7", "C7"), ("C8", "C8"), ("N2", "N2"), ("Benzene", "BENZENE"),
                     ("GR", "GR"), ("Deep_Res", "ILD"), ("Shallow_Res", "MSFL"), ("NPHI", "NPHI"), ("RHOB", "RHOB")):
    if key in cols: m[logical] = cols[key]
dlg.engine.set_column_map(m); pump(60)
print("status", dlg._status.text(), flush=True)
# Two zones of interest on the richest gas, so the ZOI table, the Spider page and
# the composite log have something to show (15 m windows of highest median THC).
import numpy as np
eng = dlg.engine
dep = np.asarray(eng._source_df[eng.column_map.get("MD") or eng._depth_col], float)
thc = np.asarray(eng.derived.get("THC"), float)
win, picks = 15.0, []
order = np.argsort(np.nan_to_num(thc, nan=-1))[::-1]
for i in order:
    top = dep[i] - win / 2
    if all(abs(top - t) > 3 * win for t in picks) and np.isfinite(thc[i]):
        picks.append(top)
    if len(picks) == 2: break
for k, top in enumerate(sorted(picks)):
    eng.add_zoi(f"ZOI-{k + 1}", float(top), float(top + win))
pump(60); print("zois", [(z.name, z.top_depth, z.bottom_depth) for z in eng.zois], flush=True)
try:
    dlg._zoi_mgr._table.selectRow(0); pump(30)
except Exception as e:
    print("select", e)
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
def shoot(slug):
    pump(40)
    for cv in dlg.findChildren(FigureCanvasQTAgg):
        if cv.isVisible(): cv.draw()
    pump(20); dlg.grab().save(str(OUT / f"{slug}.png")); print("saved", slug, flush=True)
import re
for i, (label, _desc) in enumerate(dlg._page_info):
    dlg._nav.set_current(i); dlg._content_stack.setCurrentIndex(i); pump(60)
    try:
        shoot(f"{i + 1:02d}_" + re.sub(r"[^a-z0-9]+", "_", label.lower()).strip("_"))
    except Exception as e:
        print("failed", i, e, flush=True)
mw.grab().save(str(OUT / "main.png"))
print("done", flush=True)
